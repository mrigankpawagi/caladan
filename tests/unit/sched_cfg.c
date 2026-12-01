/*
 * sched_cfg.c - unit test of the config options runtime_sched_cap_us and
 * runtime_sched_promote_us in runtime/cfg.c: runs the real cfg_load() on
 * small config files and checks what each line is parsed to, or that it is
 * rejected. Built twice by "make check-sched-policy": with
 * CONFIG_THREAD_HINTS (the options take non-zero waits) and without (only
 * zeros are accepted).
 *
 * It includes cfg.c and stubs the few runtime symbols cfg.c refers to, so
 * it runs on the host without an IOKernel or the runtime library. Which
 * policies accept which option is checked by tests/unit/sched_policy.c.
 */

#include "../../runtime/cfg.c"

/* stubs for what cfg.c refers to */
unsigned int maxks, spinks, guaranteedks, eth_mtu;
bool cfg_prio_is_lc, disable_watchdog, cfg_transparent_hugepages_enabled;
uint64_t cfg_ht_punish_us, cfg_qdelay_us, cfg_quantum_us;
int cpu_count = 8, numa_count = 1, max_loglevel = LOG_DEBUG;
struct net_cfg netcfg;
bool sched_policy_active, sched_stats_enabled, sched_softirq_first;
unsigned int sched_cap_us[3], sched_promote_us;
static int setup_calls;

void logk(int level, const char *fmt, ...) {}
int directpath_parse_arg(const char *name, const char *val) { return 0; }
int sched_policy_select(const char *name) { return 0; }
const char *sched_policy_name(void) { return "prio"; }
int sched_starvation_setup(void) { setup_calls++; return 0; }

#ifdef CONFIG_THREAD_HINTS
#define HINTS 1
#else
#define HINTS 0
#endif

/* loads the required options plus @line; returns cfg_load()'s result */
static int load(const char *line)
{
	char path[] = "/tmp/sched_cfg_XXXXXX";
	int fd = mkstemp(path), ret;
	FILE *f;

	if (fd < 0 || !(f = fdopen(fd, "w")))
		abort();
	fprintf(f, "host_addr 10.0.0.2\nhost_netmask 255.255.255.0\n"
		   "host_gateway 10.0.0.1\nruntime_kthreads 2\n%s", line);
	fclose(f);
	memset(sched_cap_us, 0, sizeof(sched_cap_us));
	sched_promote_us = 0;
	setup_calls = 0;
	ret = cfg_load(path);
	unlink(path);
	return ret;
}

static const struct {
	const char	*line;
	bool		ok;		/* accepted */
	unsigned int	cap[3], promote;	/* the values, if accepted */
} cases[] = {
	{ "runtime_sched_cap_us 50 100 300\n", HINTS, { 50, 100, 300 }, 0 },
	{ "runtime_sched_cap_us 0 100 0\n", HINTS, { 0, 100, 0 }, 0 },
	{ "runtime_sched_cap_us 50 100 300", HINTS, { 50, 100, 300 }, 0 },
	{ "runtime_sched_cap_us 50 100 300 \n", HINTS, { 50, 100, 300 }, 0 },
	{ "runtime_sched_cap_us 0 0 0\n", true, { 0, 0, 0 }, 0 },
	{ "runtime_sched_cap_us 1000000 0 0\n", HINTS, { 1000000, 0, 0 }, 0 },
	{ "runtime_sched_cap_us 100 400\n", false },	/* the old two-value form */
	{ "runtime_sched_cap_us 100\n", false },
	{ "runtime_sched_cap_us 1 2 3 4\n", false },
	{ "runtime_sched_cap_us 1 -2 3\n", false },
	{ "runtime_sched_cap_us 1 x 3\n", false },
	{ "runtime_sched_cap_us 1000001 0 0\n", false },
	{ "runtime_sched_promote_us 50\n", HINTS, { 0 }, 50 },
	{ "runtime_sched_promote_us 0\n", true, { 0 }, 0 },
	{ "runtime_sched_promote_us 50 60\n", false },
	{ "runtime_sched_promote_us -3\n", false },
	{ "runtime_sched_promote_us 5x\n", false },
	{ "runtime_sched_promote_us 1000001\n", false },
};

int main(void)
{
	int fails = 0, ret;
	size_t i;

	for (i = 0; i < sizeof(cases) / sizeof(cases[0]); i++) {
		ret = load(cases[i].line);
		if ((ret == 0) != cases[i].ok) {
			fails += printf("\"%.*s\": %s, want %s\n",
					(int)strcspn(cases[i].line, "\n"),
					cases[i].line, ret ? "rejected" : "accepted",
					cases[i].ok ? "accepted" : "rejected") > 0;
			continue;
		}
		if (ret)
			continue;
		if (memcmp(sched_cap_us, cases[i].cap, sizeof(sched_cap_us)) ||
		    sched_promote_us != cases[i].promote || setup_calls != 1)
			fails += printf("\"%.*s\": parsed to %u %u %u / %u\n",
					(int)strcspn(cases[i].line, "\n"),
					cases[i].line, sched_cap_us[0],
					sched_cap_us[1], sched_cap_us[2],
					sched_promote_us) > 0;
	}
	printf("%s (%d failures, %s)\n", fails ? "FAIL" : "PASS", fails,
	       HINTS ? "CONFIG_THREAD_HINTS" : "no hints");
	return fails != 0;
}
