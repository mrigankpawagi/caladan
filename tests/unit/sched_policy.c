/*
 * sched_policy.c - unit test of the key-based policies in
 * runtime/sched_policy.h: checks them against straightforward reference
 * comparators, on random runqueues.
 *
 * The references compare hint fields directly (class, then deadline, then
 * service time, then ring position), so this checks that packing the hints
 * into one 64-bit key, and each policy's choice of key bits, picks exactly
 * the thread the policy's one-line rule describes. It also checks:
 *   - with no hints, every policy picks the earliest ring slot (stock fifo)
 *   - a queued helper thread is picked by every policy except fifo
 *   - packing preserves order at the field limits (deadline and size near
 *     their maximum, "none" after every real value)
 *   - +cap and +promote: each policy's variant against a reference that
 *     works out the overdue set or the raised classes from the waits, on
 *     random runqueues and waits, and on hand-written cases; the overdue
 *     and promoted tests the statistics use; and which policy and option
 *     combinations are offered
 *
 * It runs on the host, without an IOKernel or the runtime library, and
 * supplies its own thread_t and kthread. From the repository root:
 *
 *   make check-sched-policy
 */

#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define RUNTIME_RQ_SIZE 32

enum {
	THREAD_PRIO_NORMAL = 0,
	THREAD_PRIO_HIGH,
	THREAD_PRIO_LOW,
	THREAD_PRIO_NR_USER,
	THREAD_PRIO_SOFTIRQ = THREAD_PRIO_NR_USER,
	THREAD_PRIO_NR,
};

typedef struct thread {
	uint64_t	sched_key;
	uint64_t	enqueue_tsc;
	/* the hints, kept unpacked for the reference comparators */
	uint8_t		prio_class;
	uint64_t	deadline_us;	/* 0 = none */
	uint64_t	service_us;	/* 0 = none */
} thread_t;

struct kthread {
	uint32_t	rq_head;
	uint32_t	rq_tail;
	thread_t	*rq[RUNTIME_RQ_SIZE];
};

/* the policies' clock: +cap and +promote read it once per pick */
static uint64_t test_now;
static inline uint64_t rdtsc(void) { return test_now; }

#include "../../runtime/sched_policy.h"

enum { OPT_NONE, OPT_CAP, OPT_PROMOTE };

static const struct sched_policy *find_policy(const char *name)
{
	size_t i;

	for (i = 0; i < sizeof(sched_policies) / sizeof(sched_policies[0]); i++)
		if (!strcmp(sched_policies[i].name, name))
			return &sched_policies[i];
	abort();
}

static sched_choose_fn_t policy(const char *name)
{
	return find_policy(name)->choose;
}

/* @name's choose function with option @opt (NULL if not offered) */
static sched_choose_fn_t policy_opt(const char *name, int opt)
{
	const struct sched_policy *p = find_policy(name);

	return opt == OPT_CAP ? p->choose_cap :
	       opt == OPT_PROMOTE ? p->choose_promote : p->choose;
}

/* reference: rank of a class (smaller runs sooner) */
static int ref_class(const thread_t *t)
{
	switch (t->prio_class) {
	case THREAD_PRIO_SOFTIRQ: return 0;
	case THREAD_PRIO_HIGH: return 1;
	case THREAD_PRIO_NORMAL: return 2;
	default: return 3;
	}
}

static uint64_t ref_dl(const thread_t *t)
{
	return t->deadline_us ? t->deadline_us : UINT64_MAX;
}

static uint64_t ref_svc(const thread_t *t)
{
	return t->service_us ? t->service_us : UINT64_MAX;
}

/* the option under test and its settings, in cycles (0 = none) */
static int ref_opt;
static uint64_t ref_cap[THREAD_PRIO_NR], ref_step;

/* reference: how long @t has waited (0 if readied "after" now) */
static uint64_t ref_wait(const thread_t *t)
{
	return t->enqueue_tsc < test_now ? test_now - t->enqueue_tsc : 0;
}

/* reference +cap: waited more than its class's cap (helpers have none) */
static bool ref_overdue(const thread_t *t)
{
	return ref_opt == OPT_CAP && ref_cap[t->prio_class] &&
	       ref_wait(t) > ref_cap[t->prio_class];
}

/* reference +promote: the class rank, raised once per step waited, not past HIGH */
static int ref_eff_class(const thread_t *t)
{
	int c = ref_class(t);
	uint64_t w = ref_wait(t);

	if (ref_opt != OPT_PROMOTE || c == 0)
		return c;
	if (w > ref_step)
		c--;
	if (w > 2 * ref_step)
		c--;
	return c < 1 ? 1 : c;
}

/* reference comparators: <0 if a runs before b (ties: earlier slot wins) */
static int cmp_u(uint64_t a, uint64_t b) { return a < b ? -1 : a > b; }

static int ref_cmp(const char *pol, const thread_t *a, const thread_t *b)
{
	int c;

	/* every policy but fifo takes a helper thread first */
	if ((ref_class(a) == 0) != (ref_class(b) == 0))
		return ref_class(a) == 0 ? -1 : 1;
	/* +cap: overdue threads next, the earliest readied first */
	if (ref_overdue(a) != ref_overdue(b))
		return ref_overdue(a) ? -1 : 1;
	if (ref_overdue(a))
		return cmp_u(a->enqueue_tsc, b->enqueue_tsc);
	if (!strcmp(pol, "edf"))
		return cmp_u(ref_dl(a), ref_dl(b));
	if ((c = ref_eff_class(a) - ref_eff_class(b)))
		return c;
	if (!strcmp(pol, "prio"))
		return 0;
	if ((c = cmp_u(ref_dl(a), ref_dl(b))))
		return c;
	if (!strcmp(pol, "prio_edf"))
		return 0;
	return cmp_u(ref_svc(a), ref_svc(b));	/* hinted */
}

static uint32_t ref_choose(const char *pol, const struct kthread *k, uint32_t n)
{
	uint32_t i, best = 0;

	if (!strcmp(pol, "fifo"))
		return 0;
	for (i = 1; i < n; i++)
		if (ref_cmp(pol, sched_rq_at(k, i), sched_rq_at(k, best)) < 0)
			best = i;
	/* a helper thread is taken at its first occurrence */
	for (i = 0; i < n; i++)
		if (ref_class(sched_rq_at(k, i)) == 0)
			return i;
	return best;
}

static void fill(struct kthread *k, thread_t *ths, uint32_t n, bool hints,
		 bool helper)
{
	static const uint8_t classes[] = {
		THREAD_PRIO_NORMAL, THREAD_PRIO_HIGH, THREAD_PRIO_LOW };
	uint32_t i;

	k->rq_tail = (uint32_t)rand() % RUNTIME_RQ_SIZE;
	k->rq_head = k->rq_tail + n;
	for (i = 0; i < n; i++) {
		thread_t *th = &ths[i];

		memset(th, 0, sizeof(*th));
		th->prio_class = THREAD_PRIO_NORMAL;
		if (hints) {
			/* small ranges so ties are common at every level */
			th->prio_class = classes[rand() % 3];
			th->deadline_us = rand() % 3 ? 1000 + rand() % 4 : 0;
			th->service_us = rand() % 3 ? 5 + rand() % 3 : 0;
		}
		th->sched_key = sched_key_make(th->prio_class, th->deadline_us,
					       th->service_us);
		k->rq[(k->rq_tail + i) % RUNTIME_RQ_SIZE] = th;
	}
	if (helper) {
		thread_t *th = &ths[rand() % n];

		th->prio_class = THREAD_PRIO_SOFTIRQ;
		th->deadline_us = th->service_us = 0;
		th->sched_key = 0;
	}
}

static int check_limits(void)
{
	const uint64_t dmax = SCHED_KEY_DL_NONE - 1, smax = SCHED_KEY_SVC_NONE - 1;
	struct { uint64_t d1, s1, d2, s2; } c[] = {
		{ dmax - 1, 1, dmax, 1 },	/* deadlines near the limit */
		{ dmax, 1, 0, 1 },		/* any deadline before none */
		{ 5, smax - 1, 5, smax },	/* sizes near the limit */
		{ 5, smax, 5, 0 },		/* any size before none */
		{ 5, 1, 5, 1u << 30 },		/* oversized sizes saturate */
	};
	int fails = 0;
	size_t i;

	for (i = 0; i < sizeof(c) / sizeof(c[0]); i++) {
		uint64_t a = sched_key_make(THREAD_PRIO_HIGH, c[i].d1, c[i].s1);
		uint64_t b = sched_key_make(THREAD_PRIO_HIGH, c[i].d2, c[i].s2);

		if (!(a < b) && !(i == 4 && a <= b))
			fails += printf("key limits case %zu: %#lx !< %#lx\n", i,
					(unsigned long)a, (unsigned long)b) > 0;
	}
	if (!(sched_key_make(THREAD_PRIO_HIGH, 0, 0) <
	      sched_key_make(THREAD_PRIO_NORMAL, 1, 1)))
		fails += printf("class does not dominate deadline\n") > 0;
	return fails;
}

/* sets the option settings for both the policies and the reference */
static void set_opt(int opt, uint64_t cap_high, uint64_t cap_normal,
		    uint64_t cap_low, uint64_t step)
{
	ref_opt = opt;
	memset(ref_cap, 0, sizeof(ref_cap));
	ref_cap[THREAD_PRIO_HIGH] = cap_high;
	ref_cap[THREAD_PRIO_NORMAL] = cap_normal;
	ref_cap[THREAD_PRIO_LOW] = cap_low;
	ref_step = step;
	memset(sched_cap_tsc, 0, sizeof(sched_cap_tsc));
	sched_cap_tsc[sched_key_class[THREAD_PRIO_HIGH]] = cap_high;
	sched_cap_tsc[sched_key_class[THREAD_PRIO_NORMAL]] = cap_normal;
	sched_cap_tsc[sched_key_class[THREAD_PRIO_LOW]] = cap_low;
	sched_promote_tsc = step;
}

/* the predicates sched_count_pick() uses, against the reference */
static int check_predicates(const struct kthread *k, uint32_t n)
{
	int fails = 0;
	uint32_t i;

	for (i = 0; i < n; i++) {
		const thread_t *t = sched_rq_at(k, i);

		if (sched_overdue(t->sched_key, t->enqueue_tsc, test_now) !=
		    ref_overdue(t))
			fails += printf("sched_overdue disagrees (class %d)\n",
					t->prio_class) > 0;
		if (sched_promoted(t->sched_key, t->enqueue_tsc, test_now) !=
		    (ref_eff_class(t) < ref_class(t)))
			fails += printf("sched_promoted disagrees (class %d)\n",
					t->prio_class) > 0;
	}
	return fails;
}

/* which policy and option combinations are offered */
static int check_offered(void)
{
	static const struct { const char *pol; bool cap, promote; } ok[] = {
		{ "prio", 1, 1 }, { "prio_edf", 1, 1 }, { "hinted", 1, 1 },
		{ "edf", 1, 0 }, { "fifo", 0, 0 },
	};
	int fails = 0;
	size_t i;

	for (i = 0; i < sizeof(ok) / sizeof(ok[0]); i++) {
		const struct sched_policy *p = find_policy(ok[i].pol);

		if (sched_choose_with(p, false, false) != p->choose)
			fails += printf("%s: no option, not its choose\n", p->name) > 0;
		if (!!sched_choose_with(p, true, false) != ok[i].cap)
			fails += printf("%s: +cap offered wrongly\n", p->name) > 0;
		if (!!sched_choose_with(p, false, true) != ok[i].promote)
			fails += printf("%s: +promote offered wrongly\n", p->name) > 0;
		if (sched_choose_with(p, true, true))
			fails += printf("%s: +cap with +promote offered\n", p->name) > 0;
	}
	return fails;
}

/* random waits around the settings, so thresholds and ties are common */
static void fill_waits(struct kthread *k, uint32_t n)
{
	uint32_t i;

	for (i = 0; i < n; i++) {
		thread_t *th = sched_rq_at(k, i);

		th->enqueue_tsc = rand() % 8 ? test_now - rand() % 400 :
					       test_now + rand() % 3;
	}
}

/* hand-written cases: one runqueue, the slot each policy should pick */
struct opt_case {
	const char	*what;
	int		opt;
	uint64_t	cap_high, cap_normal, cap_low, step;
	uint32_t	n;
	struct { uint8_t cls; uint64_t dl, wait; } th[6];
	int		want[5];	/* by policy, in pols[] order; -1 = not offered */
};

#define H THREAD_PRIO_HIGH
#define N THREAD_PRIO_NORMAL
#define L THREAD_PRIO_LOW
#define S THREAD_PRIO_SOFTIRQ

static const char *const pols[] = { "fifo", "prio", "prio_edf", "hinted", "edf" };

static const struct opt_case opt_cases[] = {
	/* +cap (caps 50 HIGH, 100 NORMAL, 300 LOW unless stated) */
	{ "overdue NORMAL beats HIGH", OPT_CAP, 50, 100, 300, 0, 2,
	  { { H, 10, 0 }, { N, 0, 101 } }, { -1, 1, 1, 1, 1 } },
	{ "NORMAL at its cap is not overdue", OPT_CAP, 50, 100, 300, 0, 2,
	  { { H, 0, 0 }, { N, 0, 100 } }, { -1, 0, 0, 0, 0 } },
	{ "LOW under its cap waits", OPT_CAP, 50, 100, 300, 0, 2,
	  { { H, 0, 0 }, { L, 0, 250 } }, { -1, 0, 0, 0, 0 } },
	{ "overdue: longest wait first", OPT_CAP, 50, 100, 300, 0, 3,
	  { { L, 0, 301 }, { N, 0, 150 }, { N, 5, 400 } }, { -1, 2, 2, 2, 2 } },
	{ "HIGH without a cap is never overdue", OPT_CAP, 0, 100, 300, 0, 2,
	  { { N, 0, 50 }, { H, 0, 100000 } }, { -1, 1, 1, 1, 0 } },
	{ "overload: an overdue HIGH runs by age", OPT_CAP, 50, 100, 300, 0, 6,
	  { { N, 0, 150 }, { N, 1, 160 }, { L, 0, 310 }, { N, 0, 170 },
	    { H, 0, 400 }, { N, 0, 190 } }, { -1, 4, 4, 4, 4 } },
	{ "overload: older threads before a newly overdue HIGH", OPT_CAP, 50, 100, 300, 0, 6,
	  { { N, 0, 150 }, { N, 1, 160 }, { L, 0, 310 }, { N, 0, 170 },
	    { H, 0, 60 }, { N, 0, 190 } }, { -1, 2, 2, 2, 2 } },
	{ "service thread (HIGH key, no hints) uses the HIGH cap", OPT_CAP,
	  50, 100, 300, 0, 3, { { N, 0, 120 }, { L, 5, 350 }, { H, 0, 360 } },
	  { -1, 2, 2, 2, 2 } },
	{ "no LOW cap", OPT_CAP, 50, 100, 0, 0, 2,
	  { { N, 0, 0 }, { L, 0, 100000 } }, { -1, 0, 0, 0, 0 } },
	{ "helper still first", OPT_CAP, 50, 100, 300, 0, 3,
	  { { N, 0, 500 }, { H, 0, 500 }, { S, 0, 0 } }, { -1, 2, 2, 2, 2 } },
	{ "readied after now: not overdue", OPT_CAP, 50, 100, 300, 0, 2,
	  { { H, 0, 0 }, { N, 0, (uint64_t)-5 } }, { -1, 0, 0, 0, 0 } },
	/* +promote (X = 100) */
	{ "LOW promoted twice after 2X ties HIGH", OPT_PROMOTE, 0, 0, 0, 100, 2,
	  { { L, 0, 201 }, { H, 0, 0 } }, { -1, 0, 0, 0, -1 } },
	{ "LOW promoted twice: deadline decides", OPT_PROMOTE, 0, 0, 0, 100, 2,
	  { { H, 20, 0 }, { L, 10, 201 } }, { -1, 0, 1, 1, -1 } },
	{ "LOW promoted once: still below HIGH", OPT_PROMOTE, 0, 0, 0, 100, 2,
	  { { H, 20, 0 }, { L, 10, 150 } }, { -1, 0, 0, 0, -1 } },
	{ "LOW promoted once beats NORMAL by deadline", OPT_PROMOTE, 0, 0, 0, 100, 2,
	  { { N, 20, 0 }, { L, 10, 150 } }, { -1, 0, 1, 1, -1 } },
	{ "LOW at X is not promoted", OPT_PROMOTE, 0, 0, 0, 100, 2,
	  { { N, 20, 0 }, { L, 10, 100 } }, { -1, 0, 0, 0, -1 } },
	{ "NORMAL never above HIGH", OPT_PROMOTE, 0, 0, 0, 100, 2,
	  { { H, 10, 0 }, { N, 20, 100000 } }, { -1, 0, 0, 0, -1 } },
	{ "never into the helper class", OPT_PROMOTE, 0, 0, 0, 100, 3,
	  { { L, 0, 100000 }, { H, 0, 100000 }, { S, 0, 0 } }, { -1, 2, 2, 2, -1 } },
	{ "service time after promotion", OPT_PROMOTE, 0, 0, 0, 100, 2,
	  { { H, 0, 0 }, { N, 0, 101 } }, { -1, 0, 0, 1, -1 } },
};

static int check_opt_cases(void)
{
	thread_t ths[6];
	struct kthread k;
	int fails = 0;
	size_t c, p;
	uint32_t i;

	for (c = 0; c < sizeof(opt_cases) / sizeof(opt_cases[0]); c++) {
		const struct opt_case *oc = &opt_cases[c];

		set_opt(oc->opt, oc->cap_high, oc->cap_normal, oc->cap_low,
			oc->step);
		k.rq_tail = RUNTIME_RQ_SIZE - 1;	/* wrap around the ring */
		k.rq_head = k.rq_tail + oc->n;
		for (i = 0; i < oc->n; i++) {
			thread_t *th = &ths[i];

			memset(th, 0, sizeof(*th));
			th->prio_class = oc->th[i].cls;
			th->deadline_us = oc->th[i].dl;
			/* "service time after promotion": HIGH is the longer one */
			th->service_us = oc->th[i].cls == H ? 9 : 5;
			th->sched_key = th->prio_class == S ? 0 :
				sched_key_make(th->prio_class, th->deadline_us,
					       th->service_us);
			th->enqueue_tsc = test_now - oc->th[i].wait;
			k.rq[(k.rq_tail + i) % RUNTIME_RQ_SIZE] = th;
		}
		for (p = 0; p < 5; p++) {
			sched_choose_fn_t fn = policy_opt(pols[p], oc->opt);
			int got = fn ? (int)fn(&k, oc->n) : -1;

			if (got != oc->want[p])
				fails += printf("case \"%s\", %s: picked %d, want %d\n",
						oc->what, pols[p], got,
						oc->want[p]) > 0;
			if (fn && got != (int)ref_choose(pols[p], &k, oc->n))
				fails += printf("case \"%s\", %s: reference disagrees\n",
						oc->what, pols[p]) > 0;
		}
		fails += check_predicates(&k, oc->n);
	}
	set_opt(OPT_NONE, 0, 0, 0, 0);
	return fails;
}

/* thresholds before time 0 saturate instead of wrapping */
static int check_early_clock(void)
{
	thread_t a = { 0 }, b = { 0 };
	struct kthread k = { .rq_tail = 0, .rq_head = 2, .rq = { &a, &b } };
	int fails = 0;

	test_now = 150;
	a.prio_class = THREAD_PRIO_HIGH;
	a.deadline_us = 20;
	a.sched_key = sched_key_make(a.prio_class, a.deadline_us, 0);
	a.enqueue_tsc = 150;
	b.prio_class = THREAD_PRIO_LOW;
	b.deadline_us = 10;
	b.sched_key = sched_key_make(b.prio_class, b.deadline_us, 0);
	b.enqueue_tsc = 0;	/* waited 150 */

	set_opt(OPT_CAP, 0, 100, 200, 0);	/* LOW's cap reaches before time 0 */
	if (choose_prio_cap(&k, 2) != 0)
		fails += printf("+cap: a cap before time 0 made LOW overdue\n") > 0;
	set_opt(OPT_PROMOTE, 0, 0, 0, 100);	/* once, not twice: still below HIGH */
	if (choose_prio_edf_promote(&k, 2) != 0)
		fails += printf("+promote: 2X before time 0 promoted twice\n") > 0;
	set_opt(OPT_NONE, 0, 0, 0, 0);
	return fails;
}

int main(void)
{
	thread_t ths[RUNTIME_RQ_SIZE];
	struct kthread k;
	int t, fails;
	size_t p;

	fails = check_limits() + check_offered() + check_early_clock();
	test_now = 1000000;
	fails += check_opt_cases();

	srand(1);
	for (t = 0; t < 300000 && fails < 10; t++) {
		uint32_t n = 2 + rand() % (RUNTIME_RQ_SIZE - 1);

		fill(&k, ths, n, false, false);
		for (p = 0; p < 5; p++)
			if (policy(pols[p])(&k, n) != 0)
				fails += printf("%s: no hints, not slot 0\n", pols[p]) > 0;

		fill(&k, ths, n, true, rand() % 4 == 0);
		for (p = 0; p < 5; p++) {
			uint32_t got = policy(pols[p])(&k, n);
			uint32_t want = ref_choose(pols[p], &k, n);

			if (got != want)
				fails += printf("%s: picked slot %u, reference %u\n",
						pols[p], got, want) > 0;
		}

		/* the same runqueue with random waits, under each option */
		fill_waits(&k, n);
		for (p = 0; p < 5; p++) {
			int opt;

			for (opt = OPT_CAP; opt <= OPT_PROMOTE; opt++) {
				sched_choose_fn_t fn = policy_opt(pols[p], opt);
				uint32_t got, want;

				if (!fn)
					continue;
				if (opt == OPT_CAP)
					set_opt(opt, rand() % 4 ? 50 : 0,
						rand() % 4 ? 100 : 0,
						rand() % 4 ? 250 : 0, 0);
				else
					set_opt(opt, 0, 0, 0, 60 + rand() % 80);
				got = fn(&k, n);
				want = ref_choose(pols[p], &k, n);
				if (got != want)
					fails += printf("%s %s: picked slot %u, reference %u\n",
							pols[p], opt == OPT_CAP ?
							"+cap" : "+promote",
							got, want) > 0;
				fails += check_predicates(&k, n);
			}
		}
		set_opt(OPT_NONE, 0, 0, 0, 0);
	}
	printf("%s (%d failures)\n", fails ? "FAIL" : "PASS", fails);
	return fails != 0;
}
