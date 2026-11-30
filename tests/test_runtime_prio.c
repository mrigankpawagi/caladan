/*
 * test_runtime_prio.c - tests the run order of priority classes (hints)
 *
 * Runs on a single kthread (it rewrites the config it is given to
 * runtime_kthreads 1), so no work stealing can change the order. Without
 * CONFIG_THREAD_HINTS it only checks that the hints API is accepted.
 */

#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>

#include <base/stddef.h>
#include <base/log.h>
#include <base/time.h>
#include <runtime/runtime.h>
#include <runtime/sync.h>
#include <runtime/thread.h>
#include <runtime/timer.h>

#define MAX_TAGS	64

static int order[MAX_TAGS];
static int norder;
static int failures;
static waitgroup_t wg;
static char cfg_path[] = "/tmp/test_runtime_prio.XXXXXX";

#define CHECK(cond, ...)						\
	do {								\
		if (!(cond)) {						\
			log_err("FAIL: " __VA_ARGS__);			\
			failures++;					\
		}							\
	} while (0)

static void record(void *arg)
{
	BUG_ON(norder >= MAX_TAGS);
	order[norder++] = (int)(long)arg;
	waitgroup_done(&wg);
}

#ifdef CONFIG_THREAD_HINTS
static void spawn_tag(int tag, uint8_t cls)
{
	struct thread_hints h = { .prio_class = cls };

	BUG_ON(thread_spawn_with_hints(record, (void *)(long)tag, &h));
}

/* (a) classes run HIGH, NORMAL, LOW; FIFO within a class */
static void test_order(void)
{
	static const int want[] = {3, 6, 2, 5, 1, 4};
	unsigned int i;

	norder = 0;
	waitgroup_init(&wg);
	waitgroup_add(&wg, ARRAY_SIZE(want));
	preempt_disable();	/* queue all six before any of them runs */
	spawn_tag(1, THREAD_PRIO_LOW);
	spawn_tag(2, THREAD_PRIO_NORMAL);
	spawn_tag(3, THREAD_PRIO_HIGH);
	spawn_tag(4, THREAD_PRIO_LOW);
	spawn_tag(5, THREAD_PRIO_NORMAL);
	spawn_tag(6, THREAD_PRIO_HIGH);
	preempt_enable();
	waitgroup_wait(&wg);

	for (i = 0; i < ARRAY_SIZE(want); i++)
		CHECK(order[i] == want[i], "order: position %u ran %d, want %d",
		      i + 1, order[i], want[i]);
	log_info("order: %d %d %d %d %d %d", order[0], order[1], order[2],
		 order[3], order[4], order[5]);
}

/*
 * (b) a HIGH thread queued behind 40 LOW threads (RUNTIME_RQ_SIZE (32) in the
 * ring, 8 plus the HIGH one in the overflow list) runs as soon as it enters
 * the ring: after nine LOW threads have run, i.e. 10th.
 */
static void test_overflow(void)
{
	int i, n, hpos = -1;

	norder = 0;
	waitgroup_init(&wg);
	waitgroup_add(&wg, 41);
	preempt_disable();
	for (i = 1; i <= 40; i++)
		spawn_tag(i, THREAD_PRIO_LOW);
	spawn_tag(100, THREAD_PRIO_HIGH);
	preempt_enable();
	waitgroup_wait(&wg);

	for (i = 0, n = 0; i < norder; i++) {
		if (order[i] == 100) {
			hpos = i + 1;
			continue;
		}
		CHECK(order[i] == ++n, "overflow: LOW threads out of order");
	}
	CHECK(hpos == 10, "overflow: HIGH ran at position %d, want 10", hpos);
	log_info("overflow: HIGH ran at position %d of 41", hpos);
}

/*
 * (c) a HIGH thread spinning on thread_yield() keeps a NORMAL thread from
 * running, but not the timer, which runs in a helper thread and wakes
 * another HIGH thread.
 */
static volatile bool normal_ran, timer_done, spin_timeout;

static void normal_fn(void *arg)
{
	normal_ran = true;
	waitgroup_done(&wg);
}

static void spinner_fn(void *arg)
{
	uint64_t start = microtime();

	while (!timer_done) {
		if (microtime() - start > 2 * ONE_SECOND) {
			spin_timeout = true;
			break;
		}
		thread_yield();
	}
	waitgroup_done(&wg);
}

static void sleeper_fn(void *arg)
{
	timer_sleep(2000);
	CHECK(!normal_ran, "starve: NORMAL ran while HIGH threads spun");
	timer_done = true;
	waitgroup_done(&wg);
}

static void test_starve(void)
{
	struct thread_hints high = { .prio_class = THREAD_PRIO_HIGH };
	/* explicit: main is LOW and would pass that on */
	struct thread_hints normal = { .prio_class = THREAD_PRIO_NORMAL };

	waitgroup_init(&wg);
	waitgroup_add(&wg, 3);
	preempt_disable();
	BUG_ON(thread_spawn_with_hints(normal_fn, NULL, &normal));
	BUG_ON(thread_spawn_with_hints(spinner_fn, NULL, &high));
	BUG_ON(thread_spawn_with_hints(sleeper_fn, NULL, &high));
	preempt_enable();
	waitgroup_wait(&wg);

	CHECK(!spin_timeout, "starve: timer never woke the HIGH sleeper");
	CHECK(normal_ran, "starve: NORMAL never ran");
	log_info("starve: ok");
}

#endif /* CONFIG_THREAD_HINTS */

/* invalid class rejected; get_hints reads back the class */
static void test_api(void)
{
	struct thread_hints bad = { .prio_class = THREAD_PRIO_NR_USER };
	struct thread_hints got;

	CHECK(thread_spawn_with_hints(record, NULL, &bad) == -EINVAL,
	      "api: out-of-range class accepted");
	thread_get_hints(thread_self(), &got);
	CHECK(got.prio_class == THREAD_PRIO_LOW, "api: main thread class %d",
	      got.prio_class);
}

static void main_handler(void *arg)
{
	struct thread_hints low = { .prio_class = THREAD_PRIO_LOW };

	unlink(cfg_path);	/* already read by runtime_init() */

	/* the main thread runs last whenever it is woken */
	BUG_ON(thread_set_self_hints(&low));

	test_api();
#ifdef CONFIG_THREAD_HINTS
	test_order();
	test_overflow();
	test_starve();
#endif

	if (failures) {
		log_err("test_runtime_prio: %d failure(s)", failures);
		exit(1);
	}
	log_info("test_runtime_prio: all checks passed");
}

/* copy @in to a temporary file with runtime_kthreads forced to 1 */
static char *single_kthread_config(const char *in)
{
	static const char *const drop[] = {
		"runtime_kthreads",
		"runtime_spinning_kthreads",
		"runtime_guaranteed_kthreads",
	};
	char line[512];
	size_t i;
	FILE *fin, *fout;
	int fd;

	fin = fopen(in, "r");
	if (!fin)
		return NULL;
	fd = mkstemp(cfg_path);
	if (fd < 0) {
		fclose(fin);
		return NULL;
	}
	fout = fdopen(fd, "w");
	if (!fout) {
		close(fd);
		unlink(cfg_path);
		fclose(fin);
		return NULL;
	}
	while (fgets(line, sizeof(line), fin)) {
		for (i = 0; i < ARRAY_SIZE(drop); i++)
			if (!strncmp(line, drop[i], strlen(drop[i])))
				break;
		if (i == ARRAY_SIZE(drop))
			fputs(line, fout);
	}
	/* leading newline in case the last line had none */
	fputs("\nruntime_kthreads 1\nruntime_guaranteed_kthreads 0\n", fout);
	fclose(fin);
	fclose(fout);
	return cfg_path;
}

int main(int argc, char *argv[])
{
	char *cfg;
	int ret;

	if (argc < 2) {
		printf("arg must be config file\n");
		return -EINVAL;
	}

	cfg = single_kthread_config(argv[1]);
	if (!cfg) {
		printf("failed to write config\n");
		return -EIO;
	}

	ret = runtime_init(cfg, main_handler, NULL);
	if (ret) {
		unlink(cfg);
		printf("failed to start runtime\n");
		return ret;
	}

	return 0;
}
