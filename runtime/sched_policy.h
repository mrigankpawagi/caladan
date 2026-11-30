/*
 * sched_policy.h - intra-process scheduling policies (thread hints)
 *
 * A policy decides which ready thread in this kthread's runqueue runs next.
 * All policies are compiled in, listed in sched_policies[], and one is
 * selected at startup with "runtime_sched_policy <name>" (default: prio).
 * Without that option the runqueue stays plain FIFO until an application
 * gives a thread a class other than NORMAL.
 *
 * A policy is a choose function. Contract:
 *  - it is called with k->lock held and preemption disabled, only when the
 *    ring holds 2 or more ready threads
 *  - the ring holds n ready threads, 2 <= n <= RUNTIME_RQ_SIZE, in queue
 *    order (the order they were readied, except threads readied at the head):
 *    the i-th one (0 <= i < n) is sched_rq_at(k, i)
 *  - it returns the index i of the thread to run; sched_pop_next() removes
 *    that thread and keeps the order of the others
 *  - it gets a read-only view of the kthread, must not block, allocate
 *    memory or take locks, and must run in O(n) time
 *  - it may read any thread field (prio_class, ready_tsc, deadline_tsc,
 *    service_tsc, ...) and call rdtsc()
 *  - runtime helper threads (prio_class THREAD_PRIO_SOFTIRQ) carry packet,
 *    timer, and storage processing; a policy should run them first
 *
 * Included by sched.c (with CONFIG_THREAD_HINTS only).
 */

#pragma once

typedef uint32_t (*sched_choose_fn_t)(const struct kthread *k, uint32_t n);

/* the i-th oldest ready thread in @k's ring */
static inline thread_t *sched_rq_at(const struct kthread *k, uint32_t i)
{
	return k->rq[(k->rq_tail + i) % RUNTIME_RQ_SIZE];
}

/*
 * "fifo": run the oldest ready thread, ignoring hints. Picks what stock
 * Caladan picks; its only extra cost is this call when 2 or more threads
 * are queued.
 */
static uint32_t choose_fifo(const struct kthread *k, uint32_t n)
{
	return 0;
}

/* run order by priority class: higher rank runs first */
static const uint8_t prio_rank[THREAD_PRIO_NR] = {
	[THREAD_PRIO_LOW] = 0,
	[THREAD_PRIO_NORMAL] = 1,
	[THREAD_PRIO_HIGH] = 2,
	[THREAD_PRIO_SOFTIRQ] = 3,
};

/*
 * "prio": strict priority by class (helper threads, then HIGH and the
 * runtime's service threads, then NORMAL, then LOW), in queue order within a
 * class. Once active, even a program that sets no hints sees the runtime's
 * own threads run first. The stock-equivalent baseline is fifo (or a build
 * with CONFIG_THREAD_HINTS=n).
 */
static uint32_t choose_prio(const struct kthread *k, uint32_t n)
{
	uint32_t i, best = 0;
	uint8_t rank = prio_rank[sched_rq_at(k, 0)->prio_class];

	for (i = 1; i < n && rank < prio_rank[THREAD_PRIO_SOFTIRQ]; i++) {
		uint8_t r = prio_rank[sched_rq_at(k, i)->prio_class];

		if (r > rank) {
			rank = r;
			best = i;
		}
	}
	return best;
}

struct sched_policy {
	const char		*name;
	sched_choose_fn_t	choose;
};

/*
 * The stats snapshot reports the active policy as its index in this table
 * ("sched_policy"), so entries must only ever be appended.
 */
static const struct sched_policy sched_policies[] = {
	{ "fifo",	choose_fifo },
	{ "prio",	choose_prio },
};
