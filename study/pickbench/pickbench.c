/*
 * pickbench - cycles per scheduling decision (DESIGN.md section 8.4).
 *
 * Compiles the policies in runtime/sched_policy.h unchanged, against mock
 * thread and kthread types laid out like the real ones for the fields the
 * policies read (sched_key and enqueue_tsc in the thread's first cache
 * line). A "pick" is what sched_pop_next() does beyond stock Caladan: call
 * the policy, then slide the threads queued before the chosen one back by a
 * slot.
 *
 * Cells: every configuration (each policy in sched_policies[], and with
 * +cap and +promote where the header offers them) x 1, 2 or 3 classes
 * (HIGH; HIGH and NORMAL; HIGH, NORMAL and LOW, drawn at random per thread)
 * x keys (the deadline and duration fields: all equal, 4 distinct values,
 * all distinct) x, for options, overdue (none: every thread just readied;
 * some: a quarter readied long ago, so +cap finds them overdue and
 * +promote raises them two steps) x runqueue depth 2, 4, 8, 16, 32 x case:
 *
 *   warm - ring and threads already in cache (a core touching its own
 *          runqueue)
 *   cold - every queued thread is flushed from the cache before the pick
 *          (an upper bound: threads stolen from or woken on another core)
 *
 * Each cell times PICKS picks one by one, over NSETS random runqueues
 * cycled through, and reports the median and p99 in cycles with the cost
 * of reading the clock subtracted. The options read the TSC once per pick
 * (rdtsc() below, the real instruction), which is part of their cost.
 *
 * The options are measured only when built with -DPICKBENCH_OPTIONS
 * against a sched_policy.h that has them (the sched-starvation change:
 * struct sched_policy gains choose_cap and choose_promote, NULL where an
 * option is not offered, so fifo+cap/+promote and edf+promote are never
 * run; cap and promote together are not a configuration). Everything that
 * depends on that change's interface is in set_option_constants() below.
 *
 *   make                       plain policies, against ../../runtime/sched_policy.h
 *   make options               plus +cap/+promote (the header must have them;
 *                              HEADER=/path/to/sched_policy.h to use another one)
 *   ./pickbench > pickbench.csv
 *
 * Output (CSV): config,classes,keys,overdue,depth,case,median_cycles,p99_cycles
 * with overdue "none"/"some" for options and "-" otherwise.
 */

#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <x86intrin.h>

#define RUNTIME_RQ_SIZE 32

enum {
	THREAD_PRIO_NORMAL = 0,
	THREAD_PRIO_HIGH,
	THREAD_PRIO_LOW,
	THREAD_PRIO_NR_USER,
	THREAD_PRIO_SOFTIRQ = THREAD_PRIO_NR_USER,
	THREAD_PRIO_NR,
};

/* the fields a policy reads sit in the first cache line, as in the runtime */
typedef struct thread {
	uint8_t		flags[4];
	uint8_t		prio_class;
	void		*stack;
	uint64_t	ready_tsc;
	uint64_t	total_cycles;
	uint64_t	enqueue_tsc;
	uint64_t	sched_key;
	char		rest[512];	/* trap frame etc.: threads are far apart */
} __attribute__((aligned(64))) thread_t;

struct kthread {
	uint32_t	rq_head;
	uint32_t	rq_tail;
	thread_t	*rq[RUNTIME_RQ_SIZE];
};

/* the clock +cap and +promote read once per pick */
static inline uint64_t rdtsc(void)
{
	return __rdtsc();
}

#ifndef PICKBENCH_POLICY_HEADER
#define PICKBENCH_POLICY_HEADER "../../runtime/sched_policy.h"
#endif
#include PICKBENCH_POLICY_HEADER

#ifdef PICKBENCH_OPTIONS
#ifndef SCHED_CHOOSE_MIN_CAP
#error "PICKBENCH_OPTIONS needs a sched_policy.h with +cap/+promote"
#endif
#define HAVE_OPTIONS 1
#else
#define HAVE_OPTIONS 0
#endif

#define NSETS	256	/* distinct random runqueues, cycled through */
#define PICKS	10000	/* timed picks per cell */
#define CYCLES_PER_US	2400	/* only scales the option constants below */

static thread_t threads[NSETS][RUNTIME_RQ_SIZE];
static struct kthread ks[NSETS];
static thread_t *orig[NSETS][RUNTIME_RQ_SIZE];	/* rings before a pick */
static uint64_t samples[PICKS];

static inline uint64_t tsc_begin(void)
{
	_mm_lfence();
	return __rdtsc();
}

static inline uint64_t tsc_end(void)
{
	unsigned int aux;
	uint64_t t = __rdtscp(&aux);

	_mm_lfence();
	return t;
}

static int cmp_u64(const void *a, const void *b)
{
	uint64_t x = *(const uint64_t *)a, y = *(const uint64_t *)b;

	return x < y ? -1 : x > y;
}

enum { KEYS_EQUAL, KEYS_FOUR, KEYS_ALL, KEYS_NR };
static const char *keys_name[KEYS_NR] = { "equal", "4distinct", "alldistinct" };

/*
 * A deadline and duration (us) for a thread, by key variety; @v is the
 * thread's place in a random permutation of its set (all distinct).
 */
static void key_fields(int keys, uint32_t v, uint64_t *dl, uint64_t *svc)
{
	switch (keys) {
	case KEYS_EQUAL:
		*dl = 1000000;
		*svc = 10;
		break;
	case KEYS_FOUR:
		v = (uint32_t)rand() % 4;
		*dl = 1000000 + 100 * v;
		*svc = 5 + 15 * v;
		break;
	default:
		*dl = 1000000 + 100 * (uint64_t)v;
		*svc = 1 + (uint64_t)v;
		break;
	}
}

/*
 * Fills NSETS rings of @n threads: classes drawn from the first @nclasses of
 * HIGH, NORMAL, LOW; keys by @keys; with @overdue, a quarter of the threads
 * readied long ago (overdue under +cap, raised two steps under +promote),
 * the rest readied now.
 */
static void fill(uint32_t n, int nclasses, int keys, bool overdue)
{
	static const uint8_t classes[] = {
		THREAD_PRIO_HIGH, THREAD_PRIO_NORMAL, THREAD_PRIO_LOW };
	uint64_t now = rdtsc();
	int s;
	uint32_t i;

	for (s = 0; s < NSETS; s++) {
		uint32_t perm[RUNTIME_RQ_SIZE];

		for (i = 0; i < n; i++)
			perm[i] = i;
		for (i = n - 1; i > 0; i--) {
			uint32_t j = (uint32_t)rand() % (i + 1), t = perm[i];

			perm[i] = perm[j];
			perm[j] = t;
		}
		ks[s].rq_tail = (uint32_t)rand() % RUNTIME_RQ_SIZE;
		ks[s].rq_head = ks[s].rq_tail + n;
		for (i = 0; i < n; i++) {
			thread_t *th = &threads[s][i];
			uint64_t dl, svc;

			th->prio_class = classes[rand() % nclasses];
			key_fields(keys, perm[i], &dl, &svc);
			th->sched_key = sched_key_make(th->prio_class, dl, svc);
			/* "now" lies ahead of every pick's clock threshold */
			th->enqueue_tsc = (overdue && rand() % 4 == 0) ? 1 : now + (1ULL << 40);
			ks[s].rq[(ks[s].rq_tail + i) % RUNTIME_RQ_SIZE] = th;
		}
		memcpy(orig[s], ks[s].rq, sizeof(orig[s]));
	}
}

/* one pick: the policy call plus closing the gap, as in sched_pop_next() */
static inline uint32_t pick(sched_choose_fn_t choose, struct kthread *k,
			    uint32_t n)
{
	uint32_t tail = k->rq_tail, best = choose(k, n), i;
	thread_t *th = k->rq[(tail + best) % RUNTIME_RQ_SIZE];

	for (i = best; i > 0; i--)
		k->rq[(tail + i) % RUNTIME_RQ_SIZE] =
			k->rq[(tail + i - 1) % RUNTIME_RQ_SIZE];
	return best + (th == NULL);
}

static void flush(struct kthread *k, uint32_t n)
{
	uint32_t i;

	for (i = 0; i < n; i++)
		_mm_clflush(sched_rq_at(k, i));
	_mm_mfence();
}

static uint64_t clock_cost(void)
{
	int r;

	for (r = 0; r < PICKS; r++) {
		uint64_t t0 = tsc_begin();

		samples[r] = tsc_end() - t0;
	}
	qsort(samples, PICKS, sizeof(samples[0]), cmp_u64);
	return samples[PICKS / 2];
}

static volatile uint32_t sink;

#if HAVE_OPTIONS
/*
 * The adapter to the +cap/+promote interface (sched-starvation, 4df2483):
 * the option constants, in TSC cycles, indexed by key class (1 HIGH,
 * 2 NORMAL, 3 LOW), as in the class workload: caps 500 us, X = 250 us.
 * 4df2483 caps NORMAL and LOW only; if HIGH gets a cap too
 * (runtime_sched_cap_us <high> <normal> <low>), set sched_cap_tsc[1] here.
 * Only threads readied long ago (fill(..., overdue)) cross these.
 */
static void set_option_constants(void)
{
	sched_cap_tsc[2] = sched_cap_tsc[3] = 500ULL * CYCLES_PER_US;
	sched_promote_tsc = 250ULL * CYCLES_PER_US;
}
#endif

static void run_cell(const char *config, sched_choose_fn_t choose, int nclasses,
		     int keys, const char *overdue, uint32_t n, uint64_t clk)
{
	int cold, r;

	for (cold = 0; cold <= 1; cold++) {
		for (r = 0; r < PICKS; r++) {
			struct kthread *k = &ks[r % NSETS];
			uint64_t t0;

			if (cold)
				flush(k, n);
			t0 = tsc_begin();
			sink += pick(choose, k, n);
			samples[r] = tsc_end() - t0;
			samples[r] -= samples[r] > clk ? clk : samples[r];
			/* untimed: restore the ring for its next use */
			memcpy(k->rq, orig[r % NSETS], sizeof(k->rq));
		}
		qsort(samples, PICKS, sizeof(samples[0]), cmp_u64);
		printf("%s,%d,%s,%s,%u,%s,%lu,%lu\n", config, nclasses, keys_name[keys],
		       overdue, n, cold ? "cold" : "warm",
		       (unsigned long)samples[PICKS / 2],
		       (unsigned long)samples[PICKS * 99 / 100]);
	}
}

int main(void)
{
	static const uint32_t depths[] = { 2, 4, 8, 16, 32 };
	const size_t npol = sizeof(sched_policies) / sizeof(sched_policies[0]);
	char name[64];
	uint64_t clk;
	size_t p, d;
	int nclasses, keys, od;

	srand(42);
#if HAVE_OPTIONS
	set_option_constants();
#endif
	clk = clock_cost();
	printf("config,classes,keys,overdue,depth,case,median_cycles,p99_cycles\n");
	for (d = 0; d < sizeof(depths) / sizeof(depths[0]); d++) {
		uint32_t n = depths[d];

		for (nclasses = 1; nclasses <= 3; nclasses++) {
			for (keys = 0; keys < KEYS_NR; keys++) {
				fill(n, nclasses, keys, false);
				for (p = 0; p < npol; p++)
					run_cell(sched_policies[p].name, sched_policies[p].choose,
						 nclasses, keys, "-", n, clk);
#if HAVE_OPTIONS
				for (od = 0; od <= 1; od++) {
					fill(n, nclasses, keys, od);
					for (p = 0; p < npol; p++) {
						const struct sched_policy *sp = &sched_policies[p];

						if (sp->choose_cap) {
							snprintf(name, sizeof(name), "%s+cap", sp->name);
							run_cell(name, sp->choose_cap, nclasses, keys,
								 od ? "some" : "none", n, clk);
						}
						if (sp->choose_promote) {
							snprintf(name, sizeof(name), "%s+promote", sp->name);
							run_cell(name, sp->choose_promote, nclasses, keys,
								 od ? "some" : "none", n, clk);
						}
					}
				}
#else
				(void)od;
				(void)name;
#endif
			}
		}
	}
	fprintf(stderr, "clock cost subtracted: %lu cycles; options %s (sink %u)\n",
		(unsigned long)clk, HAVE_OPTIONS ? "measured" : "not built (make options)",
		sink);
	return 0;
}
