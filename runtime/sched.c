/*
 * sched.c - a scheduler for user-level threads
 */

#include <sched.h>
#include <string.h>
#include <immintrin.h>

#include <base/stddef.h>
#include <base/lock.h>
#include <base/list.h>
#include <base/hash.h>
#include <base/limits.h>
#include <base/tcache.h>
#include <base/slab.h>
#include <base/log.h>
#include <runtime/sync.h>
#include <runtime/thread.h>
#include <runtime/interruptible_wait.h>

#include "defs.h"

/* the current running thread, or NULL if there isn't one */
DEFINE_PERTHREAD(thread_t *, __self);
DEFINE_PERTHREAD_ALIAS(thread_t * const, __self, __const_self);

/* a pointer to the top of the per-kthread (TLS) runtime stack */
DEFINE_PERTHREAD(void *, runtime_stack);
DEFINE_PERTHREAD(uint64_t, runtime_fsbase);
/* Flag to prevent watchdog from running */
bool disable_watchdog;

/* real-time compute congestion signals (shared with the iokernel) */
struct runtime_info *runtime_info;

/* fast allocation of struct thread */
static struct slab thread_slab;
static struct tcache *thread_tcache;
static DEFINE_PERTHREAD(struct tcache_perthread, thread_pt);

/* used to track cycle usage in scheduler */
static DEFINE_PERTHREAD(uint64_t, last_tsc);

/**
 * In inc/runtime/thread.h, this function is declared inline (rather than static
 * inline) so that it is accessible to the Rust bindings. As a result, it must
 * also appear in a source file to avoid linker errors.
 */
thread_t *thread_self(void);

void thread_set_fsbase(thread_t *th, uint64_t fsbase)
{
	th->fsbase = fsbase;
	barrier();
	th->has_fsbase = true;
	if (thread_self() == th)
		set_fsbase(fsbase);
}

/**
 * cores_have_affinity - returns true if two cores have cache affinity
 * @cpua: the first core
 * @cpub: the second core
 */
static inline bool cores_have_affinity(unsigned int cpua, unsigned int cpub)
{
	return cpua == cpub ||
	       cpu_map[cpua].sibling_core == cpub;
}

/**
 * jmp_thread - runs a thread, popping its trap frame
 * @th: the thread to run
 *
 * This function restores the state of the thread and switches from the runtime
 * stack to the thread's stack. Runtime state is not saved.
 */
static void jmp_thread(thread_t *th)
{
	assert_preempt_disabled();
	assert(th->thread_ready == true);

	perthread_store(__self, th);
	th->thread_ready = false;
	if (unlikely(load_acquire(&th->thread_running))) {
		/* wait until the scheduler finishes switching stacks */
		while (load_acquire(&th->thread_running))
			cpu_relax();
	}

	if (!th->has_fsbase)
		th->fsbase = perthread_read(runtime_fsbase);

	set_fsbase(th->fsbase);

	th->thread_running = true;
	__jmp_thread(&th->tf);
}

/**
 * jmp_thread_direct - runs a thread, popping its trap frame
 * @oldth: the last thread to run
 * @newth: the next thread to run
 *
 * This function restores the state of the thread and switches from the runtime
 * stack to the thread's stack. Runtime state is not saved.
 */
static void jmp_thread_direct(thread_t *oldth, thread_t *newth)
{
	assert_preempt_disabled();
	assert(newth->thread_ready == true);

	perthread_store(__self, newth);
	newth->thread_ready = false;
	if (unlikely(load_acquire(&newth->thread_running))) {
		/* wait until the scheduler finishes switching stacks */
		while (load_acquire(&newth->thread_running))
			cpu_relax();
	}

	if (!newth->has_fsbase)
		newth->fsbase = perthread_read(runtime_fsbase);

	set_fsbase(newth->fsbase);

	newth->thread_running = true;
	__jmp_thread_direct(&oldth->tf, &newth->tf, &oldth->thread_running);
}

/**
 * jmp_runtime - saves the current trap frame and jumps to a function in the
 *               runtime
 * @fn: the runtime function to call
 *
 * WARNING: Only threads can call this function.
 *
 * This function saves state of the running thread and switches to the runtime
 * stack, making it safe to run the thread elsewhere.
 */
static void jmp_runtime(runtime_fn_t fn)
{
	assert_preempt_disabled();
	assert(thread_self() != NULL);

	set_fsbase(perthread_read(runtime_fsbase));

	__jmp_runtime(&thread_self()->tf, fn, perthread_read(runtime_stack));
}

/**
 * jmp_runtime_nosave - jumps to a function in the runtime without saving the
 *			caller's state
 * @fn: the runtime function to call
 */
static __noreturn void jmp_runtime_nosave(runtime_fn_t fn)
{
	assert_preempt_disabled();

	set_fsbase(perthread_read(runtime_fsbase));
	__jmp_runtime_nosave(fn, perthread_read(runtime_stack));
}

static void drain_overflow(struct kthread *l)
{
	thread_t *th;

	assert_spin_lock_held(&l->lock);
	assert(myk() == l || l->parked);

	while (l->rq_head - l->rq_tail < RUNTIME_RQ_SIZE) {
		th = list_pop(&l->rq_overflow, thread_t, link);
		if (!th)
			break;
		l->rq[l->rq_head++ % RUNTIME_RQ_SIZE] = th;
	}
}

/* count every pick in the hint-aware statistics (runtime_sched_stats) */
bool sched_stats_enabled;
/* process arrived packets before the runqueue (runtime_sched_softirq_first) */
bool sched_softirq_first;
/* +cap and +promote as configured, in microseconds (0 = off; sched_policy.h) */
unsigned int sched_cap_us[2];	/* NORMAL, LOW */
unsigned int sched_promote_us;

/*
 * Set the first time an application thread is given a non-NORMAL class, or
 * at startup by runtime_sched_policy. Until then sched_pop_next() is plain
 * FIFO. Never set without CONFIG_THREAD_HINTS.
 */
bool sched_policy_active __aligned(CACHE_LINE_SIZE);

#ifdef CONFIG_THREAD_HINTS
#include "sched_policy.h"

/* stores @th's sort key (sched_policy.h); a no-op without hint support */
static inline void sched_key_set(thread_t *th, uint64_t key)
{
	th->sched_key = key;
}

/* opens the gate; stores once, since every pop reads the flag */
static inline void sched_note_class(const thread_t *th)
{
	if (th->prio_class != THREAD_PRIO_NORMAL &&
	    unlikely(!ACCESS_ONCE(sched_policy_active)))
		ACCESS_ONCE(sched_policy_active) = true;
}

/* the active policy, and its choose function (with +cap or +promote if on) */
static const struct sched_policy *sched_policy = &sched_policies[1]; /* prio */
static sched_choose_fn_t sched_choose = choose_prio;

/**
 * sched_policy_select - selects the scheduling policy by name
 * @name: a policy name from sched_policies[]
 *
 * Returns 0 if successful, or -EINVAL if there is no such policy.
 */
int sched_policy_select(const char *name)
{
	int i;

	for (i = 0; i < ARRAY_SIZE(sched_policies); i++) {
		if (!strcmp(name, sched_policies[i].name)) {
			sched_policy = &sched_policies[i];
			sched_choose = sched_policy->choose;
			sched_policy_active = true;	/* explicit choice */
			return 0;
		}
	}
	return -EINVAL;
}

const char *sched_policy_name(void)
{
	return sched_policy->name;
}

/* the active policy's index in sched_policies[] (reported in stats) */
int sched_policy_index(void)
{
	return sched_policy - sched_policies;
}

/**
 * sched_starvation_setup - turns on +cap or +promote, once the config is read
 *
 * Returns 0 if successful, or -EINVAL if both are set, or one is set under
 * a policy where it would change nothing (fifo; +promote under edf).
 */
int sched_starvation_setup(void)
{
	bool cap = sched_cap_us[0] || sched_cap_us[1];

	if (cap && sched_promote_us) {
		log_err("runtime_sched_cap_us and runtime_sched_promote_us "
			"cannot be combined");
		return -EINVAL;
	}

	if (cap) {
		if (!sched_policy->choose_cap) {
			log_err("runtime_sched_cap_us has no effect under "
				"runtime_sched_policy %s", sched_policy->name);
			return -EINVAL;
		}
		sched_cap_tsc[sched_key_class[THREAD_PRIO_NORMAL]] =
			(uint64_t)sched_cap_us[0] * cycles_per_us;
		sched_cap_tsc[sched_key_class[THREAD_PRIO_LOW]] =
			(uint64_t)sched_cap_us[1] * cycles_per_us;
		sched_choose = sched_policy->choose_cap;
		log_info("cfg: wait caps (+cap): NORMAL %u us, LOW %u us "
			 "(0 = none)", sched_cap_us[0], sched_cap_us[1]);
	} else if (sched_promote_us) {
		if (!sched_policy->choose_promote) {
			log_err("runtime_sched_promote_us has no effect under "
				"runtime_sched_policy %s", sched_policy->name);
			return -EINVAL;
		}
		sched_promote_tsc = (uint64_t)sched_promote_us * cycles_per_us;
		sched_choose = sched_policy->choose_promote;
		log_info("cfg: promotion (+promote): one class per %u us waited",
			 sched_promote_us);
	}

	return 0;
}

/* per-class counters are indexed by prio_class */
BUILD_ASSERT(THREAD_PRIO_NORMAL == 0 && THREAD_PRIO_HIGH == 1 &&
	     THREAD_PRIO_LOW == 2 && THREAD_PRIO_SOFTIRQ == 3);
BUILD_ASSERT(STAT_PICK_SOFTIRQ == STAT_PICK_NORMAL + THREAD_PRIO_SOFTIRQ);
BUILD_ASSERT(STAT_WAIT_CYCLES_SOFTIRQ ==
	     STAT_WAIT_CYCLES_NORMAL + THREAD_PRIO_SOFTIRQ);

/*
 * Records what a pick looked like, for hint-aware measurement (only with
 * runtime_sched_stats 1, since this bookkeeping is itself overhead): the
 * class of the chosen thread and how long it waited since it was readied,
 * the runqueue depth, whether a thread of a higher class was left waiting
 * (a pick prio would have made differently), whether a thread with a
 * deadline was picked after it, and whether the thread was overdue (+cap)
 * or promoted (+promote), judged when counted, just after the pick. The
 * deadline counters count picks, not requests: a thread that blocks or is
 * preempted is counted again.
 */
static void sched_count_pick(struct kthread *k, uint32_t n, uint32_t best,
			     thread_t *th)
{
	uint64_t now = rdtsc(), key_cls = th->sched_key >> SCHED_KEY_CLASS_SHIFT;
	uint8_t cls = sched_key_class[th->prio_class];
	/* runtime service threads (HIGH) count with the helper threads */
	uint8_t bucket = th->runtime_thread ? THREAD_PRIO_SOFTIRQ : th->prio_class;
	uint32_t i;

	k->stats[STAT_PICK_NORMAL + bucket]++;
	k->stats[STAT_WAIT_CYCLES_NORMAL + bucket] +=
		now - MIN(th->enqueue_tsc, now);
	k->stats[STAT_PICK_SCANNED] += n;

	for (i = 0; i < n; i++) {
		if (i != best &&
		    sched_key_class[sched_rq_at(k, i)->prio_class] < cls) {
			k->stats[STAT_PICK_INVERSIONS]++;
			break;
		}
	}

	if (th->deadline_tsc) {
		k->stats[STAT_PICK_DEADLINE]++;
		if (now > th->deadline_tsc)
			k->stats[STAT_DEADLINE_MISS_AT_PICK]++;
	}

	/* sched_cap_tsc and sched_promote_tsc are all 0 unless turned on */
	if (sched_cap_tsc[key_cls] &&
	    th->enqueue_tsc < sched_tsc_ago(now, sched_cap_tsc[key_cls]))
		k->stats[STAT_PICK_OVERDUE]++;
	if (sched_promote_tsc && key_cls &&
	    sched_promote_key(th->sched_key, th->enqueue_tsc,
			      sched_tsc_ago(now, sched_promote_tsc),
			      sched_tsc_ago(now, 2 * sched_promote_tsc)) <
	    th->sched_key)
		k->stats[STAT_PICK_PROMOTED]++;
}

/**
 * sched_pop_next - removes and returns the next thread to run
 * @k: the kthread (lock held, runqueue non-empty)
 *
 * Plain FIFO until sched_policy_active is set; then the thread the active
 * policy chooses. Entries ahead of it shift up one slot to keep FIFO order.
 */
static thread_t *sched_pop_next(struct kthread *k)
{
	uint32_t tail = k->rq_tail, i, best;
	uint32_t n = load_acquire(&k->rq_head) - tail;
	thread_t *th;

	assert_spin_lock_held(&k->lock);
	assert(n > 0 && n <= RUNTIME_RQ_SIZE);

	if (n == 1 || !ACCESS_ONCE(sched_policy_active)) {
		best = 0;
	} else if (likely(!sched_stats_enabled)) {
		best = sched_choose(k, n);
	} else {
		uint64_t t0 = rdtsc();

		best = sched_choose(k, n);
		k->stats[STAT_PICK_CALLS]++;
		k->stats[STAT_PICK_CYCLES] += rdtsc() - t0;
	}
	assert(best < n);
	th = k->rq[(tail + best) % RUNTIME_RQ_SIZE];
	if (unlikely(sched_stats_enabled))
		sched_count_pick(k, n, best, th);

	/* close the gap: move each thread queued before @th up one slot */
	for (i = best; i > 0; i--)
		k->rq[(tail + i) % RUNTIME_RQ_SIZE] =
			k->rq[(tail + i - 1) % RUNTIME_RQ_SIZE];

	k->rq_tail = tail + 1;
	return th;
}
#else
static inline void sched_note_class(const thread_t *th) {}

/* a macro, so the key expression (sched_key_make()) is not compiled */
#define sched_key_set(th, key) do { } while (0)

static inline thread_t *sched_pop_next(struct kthread *k)
{
	return k->rq[k->rq_tail++ % RUNTIME_RQ_SIZE];
}

/* without hint support only the stock FIFO order exists */
int sched_policy_select(const char *name)
{
	return strcmp(name, "fifo") ? -EINVAL : 0;
}

const char *sched_policy_name(void)
{
	return "fifo";
}

int sched_policy_index(void)
{
	return 0;
}

/* the config parser rejects +cap and +promote without hint support */
int sched_starvation_setup(void)
{
	return 0;
}
#endif

static bool work_available(struct kthread *k, uint64_t now_tsc)
{
	return ACCESS_ONCE(k->rq_tail) != ACCESS_ONCE(k->rq_head) ||
	       softirq_pending(k, now_tsc);
}

static void update_oldest_tsc(struct kthread *k)
{
	thread_t *th;

	assert_spin_lock_held(&k->lock);

	/* find the oldest thread in the runqueue */
	if (load_acquire(&k->rq_head) != k->rq_tail) {
		th = k->rq[k->rq_tail % RUNTIME_RQ_SIZE];
		ACCESS_ONCE(k->q_ptrs->oldest_tsc) = th->ready_tsc;
	}
}

/* drain up to nr threads from k's runqueue into list l */
static uint32_t drain_threads(struct kthread *k, struct list_head *l, uint32_t nr, bool update_tail)
{
	uint32_t i, rq_head, rq_tail;
	thread_t *th;

	rq_head = load_acquire(&k->rq_head);
	rq_tail = k->rq_tail;

	for (i = 0; i < nr; i++) {
		if (likely(wraps_lt(rq_tail, rq_head))) {
			th = k->rq[rq_tail++ % RUNTIME_RQ_SIZE];
		} else {
			th = list_pop(&k->rq_overflow, thread_t, link);
			if (!th)
				break;
		}
		if (update_tail) {
			STAT(THREADS_STOLEN)++;
			if (thread_is_hinted(th))
				STAT(HINTED_STOLEN)++;
		}
		list_add_tail(l, &th->link);
	}

	if (update_tail) {
		k->rq_tail = rq_tail;
		ACCESS_ONCE(k->q_ptrs->rq_tail) += i;
	}

	return i;
}

static void merge_runqueues(struct kthread *l, uint32_t lsize, struct kthread *r, uint32_t rsize)
{
	struct list_head l_ths, r_ths;
	thread_t *th, *cur_l, *cur_r;
	uint32_t i;

	assert_preempt_disabled();
	assert_spin_lock_held(&l->lock);
	assert_spin_lock_held(&r->lock);
	assert(myk() == l);

	list_head_init(&r_ths);
	rsize = drain_threads(r, &r_ths, rsize, true /* update_tail */);
	update_oldest_tsc(r);
	spin_unlock(&r->lock);

	list_head_init(&l_ths);
	lsize = drain_threads(l, &l_ths, lsize, false /* update_tail */);

	/* reset rq_head/tail */
	l->rq_head = l->rq_tail = 0;

	cur_r = list_pop(&r_ths, thread_t, link);
	cur_l = list_pop(&l_ths, thread_t, link);

	/* merge together two queues of threads sorted by ready_tsc */
	for (i = 0; i < lsize + rsize; i++) {
		if (cur_r && (!cur_l || cur_r->ready_tsc < cur_l->ready_tsc)) {
			th = cur_r;
			cur_r = list_pop(&r_ths, thread_t, link);
		} else {
			th = cur_l;
			cur_l = list_pop(&l_ths, thread_t, link);
		}

		assert(th);
		if (unlikely(l->rq_head - l->rq_tail >= RUNTIME_RQ_SIZE))
			list_add_tail(&l->rq_overflow, &th->link);
		else
			l->rq[l->rq_head++ % RUNTIME_RQ_SIZE] = th;
	}

	ACCESS_ONCE(l->q_ptrs->rq_head) += rsize;
	update_oldest_tsc(l);
}

static bool steal_work(struct kthread *l, struct kthread *r)
{
	uint64_t now_tsc = rdtsc();
	uint32_t lsize, rsize, num_to_steal = 0;

	assert_spin_lock_held(&l->lock);
	assert(myk() == l);

	if (!work_available(r, now_tsc) || !spin_try_lock(&r->lock))
		return rx_poll_locked(r);

	/* first try to steal directly from the runqueue */
	lsize = l->q_ptrs->rq_head - l->q_ptrs->rq_tail;
	rsize = ACCESS_ONCE(r->q_ptrs->rq_head) - r->q_ptrs->rq_tail;
	if (lsize < rsize)
		num_to_steal = MIN(div_up(rsize - lsize, 2), RUNTIME_RQ_SIZE);
	if (num_to_steal) {
		merge_runqueues(l, lsize, r, num_to_steal);
		return true;
	}

	/* otherwise try to steal softirqs */
	if (softirq_run_locked(r)) {
		STAT(SOFTIRQS_STOLEN)++;
		spin_unlock(&r->lock);
		return true;
	}

	spin_unlock(&r->lock);
	return false;
}

static __noinline bool do_watchdog(struct kthread *l)
{
	bool work;

	assert_spin_lock_held(&l->lock);

	work = softirq_run_locked(l);
	if (work)
		STAT(SOFTIRQS_LOCAL)++;
	return work;
}

/* the main scheduler routine, decides what to run next */
static __noinline void schedule(void)
{
	struct kthread *r = NULL, *l = myk();
	uint64_t prog_cycles, start_tsc;
	thread_t *th;
	unsigned int start_idx;
	unsigned int iters = 0;
	int i, sibling;

	assert_spin_lock_held(&l->lock);
	assert(l->parked == false);

	/* detect misuse of preempt disable */
	BUG_ON((perthread_read(preempt_cnt) & ~PREEMPT_NOT_PENDING) != 1);

	/* update entry stat counters */
	STAT(RESCHEDULES)++;
	start_tsc = rdtsc();
	prog_cycles = start_tsc - perthread_read_stable(last_tsc);
	STAT(PROGRAM_CYCLES) += prog_cycles;

	th = perthread_read_stable(__self);

	/* unmark busy for the stack of the last uthread */
	if (likely(th != NULL)) {
		store_release(&th->thread_running, false);
		th->total_cycles += prog_cycles;
		store_release(&th->cur_kthread, NCPU);
		perthread_store(__self, NULL);
		th = NULL;
	}

	/* increment the RCU generation number (even is in scheduler) */
	store_release(&l->rcu_gen, l->rcu_gen + 1);
	ACCESS_ONCE(l->q_ptrs->rcu_gen) = l->rcu_gen;
	assert((l->rcu_gen & 0x1) == 0x0);

	/* check for pending preemption */
	if (unlikely(preempt_cede_needed(l))) {
		l->parked = true;
		spin_unlock(&l->lock);
		kthread_park_now();
		start_tsc = rdtsc();
		iters = 0;
		spin_lock(&l->lock);
		l->parked = false;
	}

	/* if it's been too long, run the softirq handler */
	if (!disable_watchdog &&
	    unlikely(start_tsc - l->last_softirq_tsc >=
	             cycles_per_us * RUNTIME_WATCHDOG_US)) {
		l->last_softirq_tsc = start_tsc;
		if (do_watchdog(l))
			goto done;
	}

	/* move overflow tasks into the runqueue */
	if (unlikely(!list_empty(&l->rq_overflow)))
		drain_overflow(l);

	/*
	 * With runtime_sched_softirq_first, turn arrived packets into threads
	 * before picking, so the policy sees new requests and their hints.
	 * Otherwise packets wait until the runqueue is empty, the 50 us
	 * watchdog fires, a thread yields, or an idle core steals the work. Only
	 * while the ring has room: threads beyond it go to the overflow list,
	 * which no policy sees.
	 */
	if (sched_softirq_first &&
	    l->rq_head - l->rq_tail < RUNTIME_RQ_SIZE &&
	    softirq_run_locked(l)) {
		STAT(SOFTIRQS_LOCAL)++;
		goto done;
	}

	/* first try the local runqueue */
	if (l->rq_head != l->rq_tail)
		goto done;

again:

	if (unlikely(!mbufq_empty(&l->txpktq_overflow)))
		net_tx_drain_overflow();

	/* then check for local softirqs */
	if (softirq_run_locked(l)) {
		STAT(SOFTIRQS_LOCAL)++;
		goto done;
	}

	/* then try to steal from a sibling kthread */
	sibling = cpu_map[l->curr_cpu].sibling_core;
	r = cpu_map[sibling].recent_kthread;
	if (r && r != l && steal_work(l, r))
		goto done;

	/* try to steal from every kthread */
	start_idx = hash_crc32c_one((uintptr_t)l, perthread_get_stable(last_tsc));
	for (i = 0; i < maxks; i++) {
		int idx = (start_idx + i) % maxks;
		if (&ks[idx] != l && steal_work(l, &ks[idx]))
			goto done;
	}

	/* recheck for local softirqs one last time */
	if (softirq_run_locked(l)) {
		STAT(SOFTIRQS_LOCAL)++;
		goto done;
	}

	/* keep trying to find work until the polling timeout expires */
	perthread_get_stable(last_tsc) = rdtsc();
	if (!preempt_cede_needed(l) &&
	    (++iters < RUNTIME_SCHED_POLL_ITERS ||
	     perthread_get_stable(last_tsc) - start_tsc < cycles_per_us * RUNTIME_SCHED_MIN_POLL_US ||
	     storage_pending_completions(l) ||
	     !mbufq_empty(&l->txpktq_overflow))) {
		goto again;
	}

	l->parked = true;

	/* did not find anything to run, park this kthread */
	STAT(SCHED_CYCLES) += perthread_get_stable(last_tsc) - start_tsc;
	/* we may have got a preempt signal before voluntarily yielding */
	kthread_park();
	start_tsc = rdtsc();
	iters = 0;

	l->parked = false;
	goto again;

done:
	/* pop off a thread and run it */
	assert(l->rq_head != l->rq_tail);
	th = sched_pop_next(l);
	ACCESS_ONCE(l->q_ptrs->rq_tail)++;

	/* move overflow tasks into the runqueue */
	if (unlikely(!list_empty(&l->rq_overflow)))
		drain_overflow(l);

	update_oldest_tsc(l);

	store_release(&th->cur_kthread, kthread_idx(l));

	spin_unlock(&l->lock);

	/* update exit stat counters */
	perthread_get_stable(last_tsc) = rdtsc();
	STAT(SCHED_CYCLES) += perthread_get_stable(last_tsc) - start_tsc;
	if (cores_have_affinity(th->last_cpu, l->curr_cpu))
		STAT(LOCAL_RUNS)++;
	else
		STAT(REMOTE_RUNS)++;

	/* update exported thread run start time */
	ACCESS_ONCE(l->q_ptrs->run_start_tsc) = perthread_get_stable(last_tsc);

	/* increment the RCU generation number (odd is in thread) */
	store_release(&l->rcu_gen, l->rcu_gen + 1);
	ACCESS_ONCE(l->q_ptrs->rcu_gen) = l->rcu_gen;
	assert((l->rcu_gen & 0x1) == 0x1);

	/* and jump into the next thread */
	jmp_thread(th);
}

static __always_inline void enter_schedule(thread_t *curth)
{
	struct kthread *k = myk();
	thread_t *th;
	uint64_t now_tsc, prog_cycles;

	assert_preempt_disabled();

	/* prepare current thread for sleeping */
	curth->last_cpu = k->curr_cpu;

	spin_lock(&k->lock);
	now_tsc = rdtsc();

	/* slow path: switch from the uthread stack to the runtime stack */
	if (k->rq_head == k->rq_tail ||
	    preempt_cede_needed(k) ||
	    (sched_softirq_first && softirq_pending(k, now_tsc)) ||
	    (!disable_watchdog &&
	     unlikely(now_tsc - k->last_softirq_tsc >
		      cycles_per_us * RUNTIME_WATCHDOG_US))) {
		jmp_runtime(schedule);
		return;
	}

	/* fast path: switch directly to the next uthread */
	prog_cycles = now_tsc - perthread_get_stable(last_tsc);
	STAT(PROGRAM_CYCLES) += prog_cycles;
	curth->total_cycles += prog_cycles;
	perthread_get_stable(last_tsc) = now_tsc;

	/* pop the next runnable thread from the queue */
	th = sched_pop_next(k);
	ACCESS_ONCE(k->q_ptrs->rq_tail)++;

	/* move overflow tasks into the runqueue */
	if (unlikely(!list_empty(&k->rq_overflow)))
		drain_overflow(k);

	update_oldest_tsc(k);
	store_release(&curth->cur_kthread, NCPU);
	th->cur_kthread = kthread_idx(k);
	spin_unlock(&k->lock);

	/* update exported thread run start time */
	ACCESS_ONCE(k->q_ptrs->run_start_tsc) = perthread_get_stable(last_tsc);

	/* increment the RCU generation number (odd is in thread) */
	store_release(&k->rcu_gen, k->rcu_gen + 2);
	ACCESS_ONCE(k->q_ptrs->rcu_gen) = k->rcu_gen;
	assert((k->rcu_gen & 0x1) == 0x1);

	/* check for misuse of preemption disabling */
	BUG_ON((perthread_read(preempt_cnt) & ~PREEMPT_NOT_PENDING) != 1);

	/* check if we're switching into the same thread as before */
	if (unlikely(th == curth)) {
		th->thread_ready = false;
		preempt_enable();
		return;
	}

	/* switch stacks and enter the next thread */
	STAT(RESCHEDULES)++;
	if (cores_have_affinity(th->last_cpu, k->curr_cpu))
		STAT(LOCAL_RUNS)++;
	else
		STAT(REMOTE_RUNS)++;
	jmp_thread_direct(curth, th);
}

/**
 * thread_park_and_unlock_np - puts a thread to sleep, unlocks the lock @l,
 *                             and schedules the next thread
 * @l: the lock to be released
 */
void thread_park_and_unlock_np(spinlock_t *l)
{
	thread_t *curth = thread_self();

	assert_preempt_disabled();
	assert_spin_lock_held(l);
	spin_unlock(l);
	enter_schedule(curth);
}

/**
 * thread_park_and_preempt_enable - puts a thread to sleep, enables preemption,
 *                                  and schedules the next thread
 */
void thread_park_and_preempt_enable(void)
{
	thread_t *curth = thread_self();

	assert_preempt_disabled();
	enter_schedule(curth);
}

/* counts a thread readied into the overflow list */
static inline void stat_rq_overflow(const thread_t *th)
{
	STAT(RQ_OVERFLOW)++;
	if (thread_is_hinted(th))
		STAT(HINTED_OVERFLOW)++;
}

static void thread_ready_prepare(struct kthread *k, thread_t *th)
{
	/* check for misuse where a ready thread is marked ready again */
	BUG_ON(th->thread_ready);

	/* prepare thread to be runnable */
	th->thread_ready = true;
	th->ready_tsc = th->enqueue_tsc = rdtsc();
#ifdef CONFIG_SCHED_TRACE
	th->enqueue_kthread = k - ks;
	if (!th->rx_kthread_set)
		th->rx_kthread = th->enqueue_kthread;
#endif
	if (cores_have_affinity(th->last_cpu, k->curr_cpu))
		STAT(LOCAL_WAKES)++;
	else
		STAT(REMOTE_WAKES)++;
}

/**
 * thread_ready_locked - makes a uthread runnable (at tail, kthread lock held)
 * @th: the thread to mark runnable
 *
 * This function can only be called when @th is parked.
 * This function must be called with preemption disabled and the kthread lock
 * held.
 */
void thread_ready_locked(thread_t *th)
{
	struct kthread *k = myk();

	assert_preempt_disabled();
	assert_spin_lock_held(&k->lock);

	/* ensure new thread lands after older threads */
	if (unlikely(!list_empty(&k->rq_overflow)))
		drain_overflow(k);

	thread_ready_prepare(k, th);
	if (unlikely(k->rq_head - k->rq_tail >= RUNTIME_RQ_SIZE)) {
		assert(k->rq_head - k->rq_tail == RUNTIME_RQ_SIZE);
		list_add_tail(&k->rq_overflow, &th->link);
		ACCESS_ONCE(k->q_ptrs->rq_head)++;
		stat_rq_overflow(th);
		return;
	}

	k->rq[k->rq_head++ % RUNTIME_RQ_SIZE] = th;
	if (k->rq_head - k->rq_tail == 1)
		ACCESS_ONCE(k->q_ptrs->oldest_tsc) = th->ready_tsc;
	ACCESS_ONCE(k->q_ptrs->rq_head)++;
}

/**
 * thread_ready_head_locked - makes a uthread runnable (at head, kthread lock held)
 * @th: the thread to mark runnable
 *
 * This function can only be called when @th is parked.
 * This function must be called with preemption disabled and the kthread lock
 * held.
 */
void thread_ready_head_locked(thread_t *th)
{
	struct kthread *k = myk();
	thread_t *oldestth;

	assert_preempt_disabled();
	assert_spin_lock_held(&k->lock);

	thread_ready_prepare(k, th);

	if (k->rq_head != k->rq_tail)
		th->ready_tsc = k->rq[k->rq_tail % RUNTIME_RQ_SIZE]->ready_tsc;
	oldestth = k->rq[--k->rq_tail % RUNTIME_RQ_SIZE];
	k->rq[k->rq_tail % RUNTIME_RQ_SIZE] = th;
	if (unlikely(k->rq_head - k->rq_tail > RUNTIME_RQ_SIZE)) {
		list_add(&k->rq_overflow, &oldestth->link);
		k->rq_head--;
		stat_rq_overflow(oldestth);
	}
	ACCESS_ONCE(k->q_ptrs->oldest_tsc) = th->ready_tsc;
	ACCESS_ONCE(k->q_ptrs->rq_head)++;
}

/**
 * thread_ready - makes a uthread runnable (at the tail of the queue)
 * @th: the thread to mark runnable
 *
 * This function can only be called when @th is parked.
 */
void thread_ready(thread_t *th)
{
	struct kthread *k;
	uint32_t rq_tail;

	k = getk();
	thread_ready_prepare(k, th);
	rq_tail = load_acquire(&k->rq_tail);
	if (unlikely(k->rq_head - rq_tail >= RUNTIME_RQ_SIZE ||
	             !list_empty_volatile(&k->rq_overflow))) {
		assert(k->rq_head - rq_tail <= RUNTIME_RQ_SIZE);
		spin_lock(&k->lock);
		list_add_tail(&k->rq_overflow, &th->link);
		drain_overflow(k);
		spin_unlock(&k->lock);
		ACCESS_ONCE(k->q_ptrs->rq_head)++;
		stat_rq_overflow(th);
		putk();
		return;
	}

	k->rq[k->rq_head % RUNTIME_RQ_SIZE] = th;
	store_release(&k->rq_head, k->rq_head + 1);
	if (k->rq_head - load_acquire(&k->rq_tail) == 1)
		ACCESS_ONCE(k->q_ptrs->oldest_tsc) = th->ready_tsc;
	ACCESS_ONCE(k->q_ptrs->rq_head)++;
	putk();
}

/**
 * thread_ready_head - makes a uthread runnable (at the head of the queue)
 * @th: the thread to mark runnable
 *
 * This function can only be called when @th is parked.
 */
void thread_ready_head(thread_t *th)
{
	struct kthread *k;
	thread_t *oldestth;

	k = getk();
	thread_ready_prepare(k, th);
	spin_lock(&k->lock);
	if (k->rq_head != k->rq_tail)
		th->ready_tsc = k->rq[k->rq_tail % RUNTIME_RQ_SIZE]->ready_tsc;
	oldestth = k->rq[--k->rq_tail % RUNTIME_RQ_SIZE];
	k->rq[k->rq_tail % RUNTIME_RQ_SIZE] = th;
	if (unlikely(k->rq_head - k->rq_tail > RUNTIME_RQ_SIZE)) {
		list_add(&k->rq_overflow, &oldestth->link);
		k->rq_head--;
		stat_rq_overflow(oldestth);
	}
	spin_unlock(&k->lock);
	ACCESS_ONCE(k->q_ptrs->oldest_tsc) = th->ready_tsc;
	ACCESS_ONCE(k->q_ptrs->rq_head)++;
	putk();
}

// Hacky way to calculate total cycle time.
uint64_t thread_get_total_cycles(thread_t *th) {

	unsigned int k = load_acquire(&th->cur_kthread);
	uint64_t k_run_start, cycles = ACCESS_ONCE(th->total_cycles);
	// th is not running on any kthread or we just missed it starting to run.
	// Either way the last total_cycles should be accurate.
	if (k == NCPU)
		return cycles;

	bool correct_k = false;
	spin_lock_np(&ks[k].lock);
	correct_k = th->cur_kthread == k;
	cycles = ACCESS_ONCE(th->total_cycles);
	k_run_start = ks[k].q_ptrs->run_start_tsc;
	spin_unlock_np(&ks[k].lock);

	if (correct_k)
		return cycles + rdtsc() - k_run_start;
	return cycles;
}

void thread_finish_yield(void)
{
	thread_t *curth = thread_self();
	struct kthread *k = myk();

	assert_preempt_disabled();

	spin_lock(&k->lock);

	/* check for softirqs */
	softirq_run_locked(k);

	curth->thread_ready = false;
	curth->last_cpu = k->curr_cpu;
	thread_ready_locked(curth);

	schedule();
}

void thread_finish_cede(void)
{
	struct kthread *k = myk();
	thread_t *myth = thread_self();
	uint64_t prog_cycles, tsc = rdtsc();

	/* update stats and scheduler state */
	myth->thread_running = false;
	myth->last_cpu = k->curr_cpu;
	perthread_store(__self, NULL);
	prog_cycles = tsc - perthread_get_stable(last_tsc);
	STAT(PROGRAM_CYCLES) += prog_cycles;
	myth->total_cycles += prog_cycles;

	/* mark ceded thread ready at head of runqueue */
	thread_ready_head(myth);

	/* increment the RCU generation number (even - pretend in sched) */
	store_release(&k->rcu_gen, k->rcu_gen + 1);
	ACCESS_ONCE(k->q_ptrs->rcu_gen) = k->rcu_gen;
	assert((k->rcu_gen & 0x1) == 0x0);

	/* cede this kthread to the iokernel */
	ACCESS_ONCE(k->parked) = true; /* deliberately racy */
	kthread_park_now();
	perthread_get_stable(last_tsc) = rdtsc();

	/* increment the RCU generation number (odd - back in thread) */
	store_release(&k->rcu_gen, k->rcu_gen + 1);
	ACCESS_ONCE(k->q_ptrs->rcu_gen) = k->rcu_gen;
	assert((k->rcu_gen & 0x1) == 0x1);

	/* re-enter the scheduler */
	spin_lock(&k->lock);
	k->parked = false;
	schedule();
}

/**
 * thread_cede - yields the running thread and gives the core back to iokernel
 */
void thread_cede(void)
{
	/* this will switch from the thread stack to the runtime stack */
	assert_preempt_disabled();
	jmp_runtime(thread_finish_cede);
}

/**
 * thread_yield - yields the currently running thread
 *
 * Yielding will give other threads and softirqs a chance to run.
 */
void thread_yield(void)
{
	thread_t *curth = thread_self();

	/* check for softirqs */
	softirq_run();

	preempt_disable();
	curth->thread_ready = false;
	thread_ready(curth);
	enter_schedule(curth);
}

static __always_inline thread_t *__thread_create(void)
{
	struct thread *th;
	thread_t *self;
	struct stack *s;

	preempt_disable();
	th = tcache_alloc(perthread_ptr(thread_pt));
	if (unlikely(!th)) {
		preempt_enable();
		return NULL;
	}

	s = stack_alloc();
	if (unlikely(!s)) {
		tcache_free(perthread_ptr(thread_pt), th);
		preempt_enable();
		return NULL;
	}
	th->last_cpu = myk()->curr_cpu;

	/*
	 * The class is inherited from the creating application thread; threads
	 * created by runtime threads start NORMAL. Deadlines and service times
	 * are not inherited.
	 */
	self = thread_self();
	th->prio_class = (self && !self->runtime_thread) ?
			 self->prio_class : THREAD_PRIO_NORMAL;
	sched_key_set(th, sched_key_make(th->prio_class, 0, 0));
#ifdef CONFIG_SCHED_TRACE
	th->rx_kthread_set = false;
#endif
	preempt_enable();

	th->stack = s;
	th->main_thread = false;
	th->has_fsbase = false;
	th->thread_ready = false;
	th->thread_running = false;
	th->waitq_micros = 0;
	th->tlsvar = 0;
	th->cur_kthread = NCPU;
	// Can be used to detect newly created thread.
	th->ready_tsc = 0;
	th->total_cycles = 0;
	th->deadline_tsc = 0;
	th->service_tsc = 0;
	th->hinted = th->prio_class != THREAD_PRIO_NORMAL;
	th->runtime_thread = false;
	atomic8_write(&th->interrupt_state, 0);

	return th;
}

/**
 * thread_set_hints - attaches scheduling hints to a thread
 * @th: the thread to modify
 * @h: the hints; a zeroed struct clears all hints
 *
 * Must only be called on the running thread (thread_self()) or on a thread
 * that has been created but not yet readied. Hints take effect the next time
 * the thread is made runnable.
 *
 * Returns 0 if successful, -EINVAL if the class is invalid or a time is too
 * large to convert to cycles, or -EPERM if @th is a runtime thread.
 */
int thread_set_hints(thread_t *th, const struct thread_hints *h)
{
	/* the zero checks skip two divisions in the common no-time case */
	if (h->prio_class >= THREAD_PRIO_NR_USER ||
	    (h->deadline_us &&
	     h->deadline_us > (UINT64_MAX - start_tsc) / cycles_per_us) ||
	    (h->service_us && h->service_us > UINT64_MAX / cycles_per_us))
		return -EINVAL;
	if (unlikely(th->runtime_thread))
		return -EPERM;

	/* the thread must not be sitting in a runqueue right now */
	assert(!th->thread_ready);
	assert(th == thread_self() || th->ready_tsc == 0);

	th->prio_class = h->prio_class;
	th->deadline_tsc = h->deadline_us ?
		start_tsc + h->deadline_us * cycles_per_us : 0;
	th->service_tsc = h->service_us * cycles_per_us;
	th->hinted = (th->prio_class != THREAD_PRIO_NORMAL ||
		      th->deadline_tsc != 0);
	sched_key_set(th, sched_key_make(h->prio_class, h->deadline_us,
					 h->service_us));
	sched_note_class(th);	/* only a class opens the gate */
	return 0;
}

/**
 * thread_self_sched_info - when and where the running thread was last readied
 * @enqueue_tsc: set to the rdtsc() value when it was last made runnable
 * @rx_kthread: set to the kthread whose RX queue its request arrived on (for
 *              threads spawned per packet; otherwise its enqueue kthread)
 * @enqueue_kthread: set to the kthread that made it runnable
 * @run_kthread: set to the kthread running it now
 *
 * Lets a request handler report how long it waited in the runqueue, and
 * whether its packet or its thread was stolen by another kthread. Needs a
 * build with CONFIG_SCHED_TRACE=y; otherwise sets every output to zero.
 *
 * Returns 0, or -ENOTSUP without CONFIG_SCHED_TRACE.
 */
int thread_self_sched_info(uint64_t *enqueue_tsc, unsigned int *rx_kthread,
			   unsigned int *enqueue_kthread, unsigned int *run_kthread)
{
#ifdef CONFIG_SCHED_TRACE
	thread_t *th = thread_self();

	*enqueue_tsc = th->enqueue_tsc;
	*rx_kthread = th->rx_kthread;
	*enqueue_kthread = th->enqueue_kthread;
	preempt_disable();
	*run_kthread = myk() - ks;
	preempt_enable();
	return 0;
#else
	*enqueue_tsc = 0;
	*rx_kthread = *enqueue_kthread = *run_kthread = 0;
	return -ENOTSUP;
#endif
}

/**
 * thread_get_hints - reads back a thread's scheduling hints
 * @th: the thread to inspect
 * @out: filled with the hints (deadline converted back to microtime() units)
 */
void thread_get_hints(const thread_t *th, struct thread_hints *out)
{
	out->prio_class = th->prio_class < THREAD_PRIO_NR_USER ?
			  th->prio_class : THREAD_PRIO_NORMAL;
	out->deadline_us = th->deadline_tsc ?
		(th->deadline_tsc - start_tsc) / cycles_per_us : 0;
	out->service_us = th->service_tsc / cycles_per_us;
}

/**
 * thread_mark_runtime - marks a runtime service thread (internal use only)
 * @th: the thread to mark (just created, not yet readied)
 *
 * Service threads run as HIGH, so HIGH application threads cannot starve
 * them; threads they create start NORMAL. This does not set
 * sched_policy_active.
 */
void thread_mark_runtime(thread_t *th)
{
	th->prio_class = THREAD_PRIO_HIGH;
	th->hinted = false;
	th->runtime_thread = true;
	sched_key_set(th, sched_key_make(THREAD_PRIO_HIGH, 0, 0));
}

/**
 * thread_mark_softirq - marks a runtime helper thread (internal use only)
 * @th: the thread to mark (just created, not yet readied)
 *
 * Helper threads (packet, timer, storage and directpath polling) run ahead of
 * every application thread once the policy is active.
 */
void thread_mark_softirq(thread_t *th)
{
	thread_mark_runtime(th);
	th->prio_class = THREAD_PRIO_SOFTIRQ;
	sched_key_set(th, 0);	/* helper threads sort first */
}

/**
 * thread_create - creates a new thread
 * @fn: a function pointer to the starting method of the thread
 * @arg: an argument passed to @fn
 *
 * Returns 0 if successful, otherwise -ENOMEM if out of memory.
 */
thread_t *thread_create(thread_fn_t fn, void *arg)
{
	thread_t *th = __thread_create();
	if (unlikely(!th))
		return NULL;

	th->tf.rsp = stack_init_to_rsp(th->stack, thread_exit);
	th->tf.rdi = (uint64_t)arg;
	th->tf.rbp = (uint64_t)0; /* just in case base pointers are enabled */
	th->tf.rip = (uint64_t)fn;
	return th;
}

/**
 * thread_create_with_buf - creates a new thread with space for a buffer on the
 * stack
 * @fn: a function pointer to the starting method of the thread
 * @buf: a pointer to the stack allocated buffer (passed as arg too)
 * @buf_len: the size of the stack allocated buffer
 *
 * Returns 0 if successful, otherwise -ENOMEM if out of memory.
 */
thread_t *thread_create_with_buf(thread_fn_t fn, void **buf, size_t buf_len)
{
	void *ptr;
	thread_t *th = __thread_create();
	if (unlikely(!th))
		return NULL;

	th->tf.rsp = stack_init_to_rsp_with_buf(th->stack, &ptr, buf_len,
						thread_exit);
	th->tf.rdi = (uint64_t)ptr;
	th->tf.rbp = (uint64_t)0; /* just in case base pointers are enabled */
	th->tf.rip = (uint64_t)fn;
	*buf = ptr;
	return th;
}

/**
 * thread_spawn - creates and launches a new thread
 * @fn: a function pointer to the starting method of the thread
 * @arg: an argument passed to @fn
 *
 * Returns 0 if successful, otherwise -ENOMEM if out of memory.
 */
int thread_spawn(thread_fn_t fn, void *arg)
{
	thread_t *th = thread_create(fn, arg);
	if (unlikely(!th))
		return -ENOMEM;
	thread_ready(th);
	return 0;
}

/**
 * thread_spawn_with_hints - creates and launches a new thread with hints
 * @fn: a function pointer to the starting method of the thread
 * @arg: an argument passed to @fn
 * @h: scheduling hints to attach before the thread first runs
 *
 * Returns 0 if successful, otherwise -ENOMEM if out of memory or -EINVAL if
 * the hints are invalid.
 */
int thread_spawn_with_hints(thread_fn_t fn, void *arg,
			    const struct thread_hints *h)
{
	thread_t *th = thread_create(fn, arg);
	int ret;

	if (unlikely(!th))
		return -ENOMEM;
	ret = thread_set_hints(th, h);
	if (unlikely(ret)) {
		thread_free(th);
		return ret;
	}
	thread_ready(th);
	return 0;
}

/**
 * thread_spawn_runtime - creates and launches a runtime service thread
 * @fn: a function pointer to the starting method of the thread
 * @arg: an argument passed to @fn
 *
 * Returns 0 if successful, otherwise -ENOMEM if out of memory.
 */
int thread_spawn_runtime(thread_fn_t fn, void *arg)
{
	thread_t *th = thread_create(fn, arg);

	if (unlikely(!th))
		return -ENOMEM;
	thread_mark_runtime(th);
	thread_ready(th);
	return 0;
}

/**
 * thread_spawn_main - creates and launches the main thread
 * @fn: a function pointer to the starting method of the thread
 * @arg: an argument passed to @fn
 *
 * WARNING: Only can be called once.
 *
 * Returns 0 if successful, otherwise -ENOMEM if out of memory.
 */
int thread_spawn_main(thread_fn_t fn, void *arg)
{
	static bool called = false;
	thread_t *th;

	BUG_ON(called);
	called = true;

	th = thread_create(fn, arg);
	if (!th)
		return -ENOMEM;
	th->main_thread = true;
	thread_ready(th);
	return 0;
}

void thread_free(thread_t *th)
{
	stack_free(th->stack);
	tcache_free(perthread_ptr(thread_pt), th);
}

static void thread_finish_exit(void)
{
	struct thread *th = thread_self();

	perthread_store(__self, NULL);

	/* if the main thread dies, kill the whole program */
	if (unlikely(th->main_thread))
		init_shutdown(EXIT_SUCCESS);

	thread_free(th);

	spin_lock(&myk()->lock);
	schedule();
}

/**
 * thread_exit - terminates a thread
 */
void thread_exit(void)
{
	/* can't free the stack we're currently using, so switch */
	preempt_disable();
	jmp_runtime_nosave(thread_finish_exit);
}

/**
 * immediately park each kthread when it first starts up, only schedule it once
 * the iokernel has granted it a core
 */
static void schedule_start(void)
{
	struct kthread *k = myk();

	/*
	 * force kthread parking (iokernel assumes all kthreads are parked
	 * initially). Update RCU generation so it stays even after entering
	 * schedule().
	 */
	if (k->q_ptrs->oldest_tsc == 0)
		ACCESS_ONCE(k->q_ptrs->oldest_tsc) = UINT64_MAX;
	ACCESS_ONCE(k->parked) = true;
	kthread_wait_to_attach();
	perthread_store(last_tsc, rdtsc());
	store_release(&k->rcu_gen, 1);
	ACCESS_ONCE(k->q_ptrs->rcu_gen) = 1;

	spin_lock(&k->lock);
	k->parked = false;
	schedule();
}

/**
 * sched_start - used only to enter the runtime the first time
 */
void sched_start(void)
{
	preempt_disable();
	jmp_runtime_nosave(schedule_start);
}

static void runtime_top_of_stack(void)
{
	panic("a thread returned to the top of the stack");
}

/**
 * sched_init_thread - initializes per-thread state for the scheduler
 *
 * Returns 0 if successful, or -ENOMEM if out of memory.
 */
int sched_init_thread(void)
{
	struct stack *s;

	tcache_init_perthread(thread_tcache, perthread_ptr(thread_pt));

	s = stack_alloc();
	if (!s)
		return -ENOMEM;

	perthread_store(runtime_stack, (void *)runtime_stack_init_to_rsp(s, runtime_top_of_stack));
	perthread_store(runtime_fsbase, _readfsbase_u64());

	return 0;
}

/**
 * sched_init - initializes the scheduler subsystem
 *
 * Returns 0 if successful, or -ENOMEM if out of memory.
 */
int sched_init(void)
{
	int ret, i, j, siblings;

	/*
	 * set up allocation routines for threads
	 */
	ret = slab_create(&thread_slab, "runtime_threads",
			  sizeof(struct thread), 0);
	if (ret)
		return ret;

	thread_tcache = slab_create_tcache(&thread_slab,
					   TCACHE_DEFAULT_MAG_SIZE);
	if (!thread_tcache) {
		slab_destroy(&thread_slab);
		return -ENOMEM;
	}

	for (i = 0; i < cpu_count; i++) {
		siblings = 0;
		bitmap_for_each_set(cpu_info_tbl[i].thread_siblings_mask,
				    cpu_count, j) {
			if (i == j)
				continue;
			BUG_ON(siblings++);
			cpu_map[i].sibling_core = j;
		}
	}

	return 0;
}
