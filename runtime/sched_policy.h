/*
 * sched_policy.h - intra-process scheduling policies (thread hints)
 *
 * When its hints are set, each thread's hints are packed once into one
 * 64-bit sort key, most important field first:
 *
 *   bits 62..63  class: 0 helper thread, 1 HIGH, 2 NORMAL, 3 LOW
 *   bits 20..61  deadline, in microtime() microseconds (none = all ones)
 *   bits  0..19  expected service time in microseconds (none = all ones)
 *
 * so a smaller key means "run sooner". A policy runs the queued thread with
 * the smallest value of some part of the key; equal values go to the
 * earliest ring slot (the oldest, except after a steal merges two rings).
 * The policies form a ladder, each reading one more hint than the last:
 *
 *   fifo      nothing: the earliest ring slot (stock Caladan)
 *   prio      class                           (key >> 62)
 *   prio_edf  class, then deadline            (key >> 20)
 *   hinted    class, then deadline, then size (the whole key)
 *
 * plus one that skips the class, for comparison:
 *
 *   edf       deadline only                   ((key >> 20) & deadline mask)
 *
 * Every policy except fifo runs a queued runtime helper thread (packet,
 * timer and storage processing) first. One rung only breaks the ties the
 * rung below leaves, so a rung can never order two threads differently
 * from the rung below unless they tie there. Every policy but fifo runs the
 * same loop, with the same few instructions per queued thread: load the
 * key, test for a helper thread, derive the compared value (at most a shift
 * and a mask) and compare it.
 *
 * Under a policy that reads the class, a steady stream of HIGH threads can
 * keep NORMAL and LOW threads waiting without bound. Two options bound or
 * shorten that wait; at most one may be on. Both look at a thread's wait,
 * the time since it was last readied (enqueue_tsc), and neither ever moves
 * a helper thread or puts a thread ahead of one:
 *
 *   +cap      (runtime_sched_cap_us <high> <normal> <low>) a thread that
 *             has waited more than its class's cap (0 = no cap) is overdue.
 *             Overdue threads run before all others, the longest-waiting
 *             first, whatever their class; the others keep the policy's
 *             order. Runtime service threads (key class HIGH) use the HIGH
 *             cap. HIGH needs a cap of its own: in overload some NORMAL or
 *             LOW thread is always overdue, and without one HIGH and the
 *             service threads would never run. Under edf the caps still go
 *             by the thread's class.
 *   +promote  (runtime_sched_promote_us <X>) each X of waiting raises a
 *             thread one class (LOW to NORMAL to HIGH, never further): it
 *             is ordered by its key with the raised class (deadline and
 *             service time unchanged). Under prio_edf and hinted, a raised
 *             thread with a deadline or service time therefore runs before
 *             HIGH threads without them, runtime service threads included.
 *
 * Each is a separate choose function, chosen at startup, so with both off
 * the loop above is unchanged. They cost one rdtsc() per pick and, per
 * queued thread, a load of enqueue_tsc and a compare against a threshold
 * picked by class (+cap; the three thresholds now - cap are worked out once
 * per pick), or two compares and a clamp of the class (+promote; now - X
 * and now - 2X likewise, so there is no division). They are offered only
 * where they change the order: neither under fifo (already oldest first),
 * and +promote not under edf (which ignores the class).
 *
 * A policy is a choose function. Contract:
 *  - it is called with k->lock held and preemption disabled, only when the
 *    ring holds 2 or more ready threads
 *  - the ring holds n ready threads, 2 <= n <= RUNTIME_RQ_SIZE (32), in ring
 *    order: the i-th one (0 <= i < n) is sched_rq_at(k, i)
 *  - it returns the index i of the thread to run; the caller removes that
 *    thread and keeps the order of the others
 *  - it gets a read-only view of the kthread, must not block, allocate
 *    memory or take locks, and makes one pass over the ring
 *
 * This header is included by sched.c and by the host-only unit test
 * tests/unit/sched_policy.c (run it with "make check-sched-policy"), which
 * supplies its own thread_t and kthread.
 */

#pragma once

#define SCHED_KEY_CLASS_SHIFT	62
#define SCHED_KEY_CLASS_MASK	(3UL << SCHED_KEY_CLASS_SHIFT)
#define SCHED_KEY_DL_SHIFT	20
#define SCHED_KEY_DL_BITS	42
#define SCHED_KEY_SVC_BITS	20
#define SCHED_KEY_DL_NONE	((1UL << SCHED_KEY_DL_BITS) - 1)
#define SCHED_KEY_SVC_NONE	((1UL << SCHED_KEY_SVC_BITS) - 1)

/* key position of each class: helper threads first, then HIGH, NORMAL, LOW */
static const uint8_t sched_key_class[THREAD_PRIO_NR] = {
	[THREAD_PRIO_SOFTIRQ] = 0,
	[THREAD_PRIO_HIGH] = 1,
	[THREAD_PRIO_NORMAL] = 2,
	[THREAD_PRIO_LOW] = 3,
};

/**
 * sched_key_make - packs a thread's hints into its sort key
 * @prio_class: THREAD_PRIO_*
 * @deadline_us: absolute deadline in microtime() microseconds (0 = none)
 * @service_us: expected service time in microseconds (0 = unknown)
 *
 * Deadlines wrap after 2^42 us (51 days of uptime); larger service times
 * saturate at about one second.
 */
static inline uint64_t sched_key_make(uint8_t prio_class, uint64_t deadline_us,
				      uint64_t service_us)
{
	uint64_t dl = deadline_us ? (deadline_us & SCHED_KEY_DL_NONE) : SCHED_KEY_DL_NONE;
	uint64_t svc = service_us ? service_us : SCHED_KEY_SVC_NONE;

	if (dl == SCHED_KEY_DL_NONE && deadline_us)
		dl--;		/* keep a real deadline distinct from "none" */
	if (svc >= SCHED_KEY_SVC_NONE && service_us)
		svc = SCHED_KEY_SVC_NONE - 1;
	return ((uint64_t)sched_key_class[prio_class] << SCHED_KEY_CLASS_SHIFT) |
	       (dl << SCHED_KEY_DL_SHIFT) | svc;
}

typedef uint32_t (*sched_choose_fn_t)(const struct kthread *k, uint32_t n);

/* the i-th ready thread in @k's ring */
static inline thread_t *sched_rq_at(const struct kthread *k, uint32_t i)
{
	return k->rq[(k->rq_tail + i) % RUNTIME_RQ_SIZE];
}

/*
 * The one scan every policy uses: the thread with the smallest value of
 * @f, earliest ring slot first among equals; a helper thread (class field
 * 0) is taken at once. @f is an expression in `key`, the sort key of the
 * thread being looked at, which the macro declares.
 */
#define SCHED_CHOOSE_MIN(k, n, f)					\
({									\
	uint32_t __i, __best = 0;					\
	uint64_t __min = UINT64_MAX;					\
									\
	for (__i = 0; __i < (n); __i++) {				\
		uint64_t key = sched_rq_at((k), __i)->sched_key;	\
		uint64_t __v = (f);					\
									\
		if ((key >> SCHED_KEY_CLASS_SHIFT) == 0) {		\
			__best = __i;					\
			break;						\
		}							\
		if (__v < __min) {					\
			__min = __v;					\
			__best = __i;					\
		}							\
	}								\
	__best;								\
})

/*
 * +cap and +promote settings in TSC cycles, set once at startup (0 = off):
 * the cap of each key class (index 0, the helper class, is never set) and
 * the promotion step X.
 */
static uint64_t sched_cap_tsc[4];
static uint64_t sched_promote_tsc;

/* the TSC value @ago cycles before @now (0 if that is before time 0) */
static inline uint64_t sched_tsc_ago(uint64_t now, uint64_t ago)
{
	return now > ago ? now - ago : 0;
}

/*
 * For +cap: a thread whose class has cap @cap is overdue at @now if it was
 * readied before the returned value. No cap gives 0, which no thread is
 * readied before.
 */
static inline uint64_t sched_cap_since(uint64_t now, uint64_t cap)
{
	return cap ? sched_tsc_ago(now, cap) : 0;
}

/*
 * For +promote: @key (not a helper thread's) with its class raised one step
 * if the thread was readied (@enq) before @t1 = now - X, and another if
 * before @t2 = now - 2X, but never above HIGH.
 */
static inline uint64_t sched_promote_key(uint64_t key, uint64_t enq,
					 uint64_t t1, uint64_t t2)
{
	uint64_t cls = key >> SCHED_KEY_CLASS_SHIFT;
	uint64_t up = (enq < t1) + (enq < t2);

	cls = cls > up ? cls - up : 1;
	return (key & ~SCHED_KEY_CLASS_MASK) | (cls << SCHED_KEY_CLASS_SHIFT);
}

/* +cap: whether a thread with sort key @key, readied at @enq, is overdue */
static inline bool sched_overdue(uint64_t key, uint64_t enq, uint64_t now)
{
	return enq < sched_cap_since(now,
				     sched_cap_tsc[key >> SCHED_KEY_CLASS_SHIFT]);
}

/* +promote: whether such a thread now runs in a higher class than its own */
static inline bool sched_promoted(uint64_t key, uint64_t enq, uint64_t now)
{
	return sched_promote_tsc && (key >> SCHED_KEY_CLASS_SHIFT) != 0 &&
	       sched_promote_key(key, enq, sched_tsc_ago(now, sched_promote_tsc),
				 sched_tsc_ago(now, 2 * sched_promote_tsc)) < key;
}

/*
 * SCHED_CHOOSE_MIN with +cap: the overdue thread readied first (earliest
 * ring slot among equals) if there is one, otherwise as SCHED_CHOOSE_MIN.
 */
#define SCHED_CHOOSE_MIN_CAP(k, n, f)					\
({									\
	uint32_t __i, __best = 0, __od_best = UINT32_MAX;		\
	uint64_t __min = UINT64_MAX, __oldest = UINT64_MAX, __now = rdtsc(); \
	uint64_t __od1 = sched_cap_since(__now, sched_cap_tsc[1]);	\
	uint64_t __od2 = sched_cap_since(__now, sched_cap_tsc[2]);	\
	uint64_t __od3 = sched_cap_since(__now, sched_cap_tsc[3]);	\
									\
	for (__i = 0; __i < (n); __i++) {				\
		const thread_t *__th = sched_rq_at((k), __i);		\
		uint64_t key = __th->sched_key;				\
		uint64_t __v = (f), __cls = key >> SCHED_KEY_CLASS_SHIFT; \
									\
		if (__cls == 0) {					\
			__od_best = __i;				\
			break;						\
		}							\
		if (__th->enqueue_tsc < (__cls == 1 ? __od1 :		\
					 __cls == 2 ? __od2 : __od3)) {	\
			if (__th->enqueue_tsc < __oldest) {		\
				__oldest = __th->enqueue_tsc;		\
				__od_best = __i;			\
			}						\
		} else if (__v < __min) {				\
			__min = __v;					\
			__best = __i;					\
		}							\
	}								\
	__od_best != UINT32_MAX ? __od_best : __best;			\
})

/*
 * SCHED_CHOOSE_MIN with +promote: @f sees each thread's key with its class
 * raised by its wait.
 */
#define SCHED_CHOOSE_MIN_PROMOTE(k, n, f)				\
({									\
	uint32_t __i, __best = 0;					\
	uint64_t __min = UINT64_MAX, __now = rdtsc();			\
	uint64_t __t1 = sched_tsc_ago(__now, sched_promote_tsc);	\
	uint64_t __t2 = sched_tsc_ago(__now, 2 * sched_promote_tsc);	\
									\
	for (__i = 0; __i < (n); __i++) {				\
		const thread_t *__th = sched_rq_at((k), __i);		\
		uint64_t key = __th->sched_key;				\
		uint64_t __v;						\
									\
		if ((key >> SCHED_KEY_CLASS_SHIFT) == 0) {		\
			__best = __i;					\
			break;						\
		}							\
		key = sched_promote_key(key, __th->enqueue_tsc, __t1, __t2); \
		__v = (f);						\
		if (__v < __min) {					\
			__min = __v;					\
			__best = __i;					\
		}							\
	}								\
	__best;								\
})

/* "fifo": the earliest ring slot, ignoring hints (stock Caladan) */
static uint32_t choose_fifo(const struct kthread *k, uint32_t n)
{
	return 0;
}

/* "prio": the highest class (Cobham's priority queue) */
static uint32_t choose_prio(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN(k, n, key >> SCHED_KEY_CLASS_SHIFT);
}

/* "prio_edf": the highest class, then the earliest deadline within it */
static uint32_t choose_prio_edf(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN(k, n, key >> SCHED_KEY_DL_SHIFT);
}

/*
 * "hinted": the highest class, then the earliest deadline, then the
 * smallest expected service time. Size decides only between threads of
 * one class with equal (or no) deadlines.
 */
static uint32_t choose_hinted(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN(k, n, key);
}

/*
 * "edf": the earliest deadline, ignoring class (a thread without a deadline
 * runs after every thread with one, whatever its class).
 */
static uint32_t choose_edf(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN(k, n, (key >> SCHED_KEY_DL_SHIFT) & SCHED_KEY_DL_NONE);
}

/* the same policies with +cap */
static uint32_t choose_prio_cap(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN_CAP(k, n, key >> SCHED_KEY_CLASS_SHIFT);
}

static uint32_t choose_prio_edf_cap(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN_CAP(k, n, key >> SCHED_KEY_DL_SHIFT);
}

static uint32_t choose_hinted_cap(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN_CAP(k, n, key);
}

static uint32_t choose_edf_cap(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN_CAP(k, n, (key >> SCHED_KEY_DL_SHIFT) & SCHED_KEY_DL_NONE);
}

/* ... and with +promote (edf ignores the class, so it has none) */
static uint32_t choose_prio_promote(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN_PROMOTE(k, n, key >> SCHED_KEY_CLASS_SHIFT);
}

static uint32_t choose_prio_edf_promote(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN_PROMOTE(k, n, key >> SCHED_KEY_DL_SHIFT);
}

static uint32_t choose_hinted_promote(const struct kthread *k, uint32_t n)
{
	return SCHED_CHOOSE_MIN_PROMOTE(k, n, key);
}

/*
 * One is selected with "runtime_sched_policy <name>" (default: prio; without
 * that option the runqueue stays plain FIFO until an application gives a
 * thread a class other than NORMAL). The stats snapshot reports the active
 * policy as its index in this table ("sched_policy"), so entries must only
 * ever be appended.
 */
struct sched_policy {
	const char		*name;
	sched_choose_fn_t	choose;
	sched_choose_fn_t	choose_cap;	/* with +cap (NULL: not offered) */
	sched_choose_fn_t	choose_promote;	/* with +promote (likewise) */
};

static const struct sched_policy sched_policies[] = {
	{ "fifo",	choose_fifo,	 NULL,		      NULL },
	{ "prio",	choose_prio,	 choose_prio_cap,     choose_prio_promote },
	{ "prio_edf",	choose_prio_edf, choose_prio_edf_cap, choose_prio_edf_promote },
	{ "hinted",	choose_hinted,	 choose_hinted_cap,   choose_hinted_promote },
	{ "edf",	choose_edf,	 choose_edf_cap,      NULL },
};

/*
 * The choose function for @p with +cap and/or +promote, or NULL if that is
 * not offered: both at once, either under fifo, or +promote under edf.
 */
static inline sched_choose_fn_t sched_choose_with(const struct sched_policy *p,
						  bool cap, bool promote)
{
	if (cap && promote)
		return NULL;
	if (cap)
		return p->choose_cap;
	if (promote)
		return p->choose_promote;
	return p->choose;
}
