/*
 * thread.h - support for user-level threads
 */

#pragma once

#include <base/compiler.h>
#include <base/list.h>
#include <base/thread.h>
#include <base/trapframe.h>
#include <base/types.h>
#include <runtime/preempt.h>
#include <iokernel/control.h>

struct thread;
typedef void (*thread_fn_t)(void *arg);
typedef struct thread thread_t;

/*
 * Scheduling hints (optional, per thread)
 *
 * A zeroed struct means NORMAL with no deadline or service time. A new
 * thread inherits its creator's class (not deadline/service), except that
 * threads created by runtime threads start NORMAL.
 *
 * With CONFIG_THREAD_HINTS=y, once any thread is given a non-NORMAL class or
 * runtime_sched_policy is set, each kthread orders its own runqueue by the
 * active policy. The default, prio, runs runtime helper threads, then HIGH
 * and runtime service threads, then NORMAL, then LOW; FIFO within a class.
 * Until then runqueues are plain FIFO (stats report sched_active 0, then 1).
 *
 * Time division and starvation: a class-based policy gives a kthread's time
 * to the highest class with queued threads, so enough HIGH work can delay
 * NORMAL and LOW threads without bound. Two options limit this; at most one
 * may be set, and neither can be used with the fifo policy. Both measure a
 * thread's wait from when it was last readied (time spent as an unprocessed
 * packet does not count), and neither affects runtime helper threads,
 * which still run first.
 *  - runtime_sched_cap_us <high> <normal> <low> ("+cap"): a thread that
 *    has waited more than its class's cap (0 = no cap) is overdue and runs
 *    before every thread that is not, whatever its class; overdue threads
 *    run longest-waiting first. Runtime service threads use the HIGH cap.
 *    Give HIGH a cap too: in overload some NORMAL or LOW thread is always
 *    overdue, so without one HIGH and service threads would never run. A
 *    cap is a threshold, not a guarantee: overdue threads still wait for
 *    the running thread and for each other. One way to set it: the class's
 *    latency target minus its expected service time.
 *  - runtime_sched_promote_us <X> ("+promote"): each X of waiting moves a
 *    thread up one class, LOW to NORMAL to HIGH, and the policy orders it
 *    by the raised class (deadline and service time unchanged), so under
 *    prio_edf and hinted a raised thread with a deadline or service time
 *    runs before HIGH threads without them, service threads included. Not
 *    available under edf, which ignores the class. One way to set it: half
 *    the cap above, so a LOW thread reaches HIGH after one cap.
 * Within a class, prio runs threads in ring order (mostly the order they
 * were readied; work stealing and thread_ready_head() change it), not by
 * wait.
 * runtime_sched_stats 1 counts picks of overdue and promoted threads.
 *
 * Limitations:
 *  - Per kthread and non-preemptive: a running thread is not interrupted,
 *    work stealing ignores class, and threads in other kthreads' queues or
 *    in the overflow list are not considered.
 *  - Without +promote or a +cap for their class, LOW (and NORMAL) threads
 *    can starve (they still count as queued work for core allocation).
 *  - No priority inheritance; a HIGH thread yielding while it waits on a
 *    lower-class thread on the same kthread can livelock.
 *  - deadline_us affects order only under the prio_edf, hinted and edf
 *    policies, and service_us only under hinted (see
 *    runtime/sched_policy.h).
 */

/* priority classes; NORMAL is 0 so that a zeroed hint struct is the default */
enum {
	THREAD_PRIO_NORMAL = 0,	/* default: FIFO by wake time */
	THREAD_PRIO_HIGH,	/* runs before NORMAL and LOW */
	THREAD_PRIO_LOW,	/* runs after HIGH and NORMAL on the same kthread */
	THREAD_PRIO_NR_USER,	/* number of classes an application may set */
	THREAD_PRIO_SOFTIRQ = THREAD_PRIO_NR_USER, /* internal: runtime helper threads */
	THREAD_PRIO_NR,
};

struct thread_hints {
	uint8_t		prio_class;	/* THREAD_PRIO_NORMAL/HIGH/LOW */
	uint64_t	deadline_us;	/* absolute, microtime() clock; 0 = none */
	uint64_t	service_us;	/* expected run time; 0 = unknown */
};

/*
 * Internal thread structure, only intended for building low level primitives.
 */
struct thread {
	bool	main_thread:1;
	bool	has_fsbase:1;
	bool	thread_ready:1;
	/* application hints: a non-NORMAL class or a deadline (set by thread_set_hints) */
	bool	hinted:1;
#ifdef CONFIG_SCHED_TRACE
	bool	rx_kthread_set:1; /* rx_kthread was set when it was spawned */
#endif
	bool	runtime_thread:1; /* runtime helper or service thread */
	bool	thread_running;
	atomic8_t	interrupt_state;
	uint8_t		prio_class;	/* THREAD_PRIO_* (incl. SOFTIRQ) */
	struct stack	*stack;
	uint16_t	last_cpu;
	uint16_t	cur_kthread;
	uint64_t	ready_tsc;	/* may be backdated (see thread_ready_head) */
	uint64_t	enqueue_tsc;	/* when last readied (wait accounting) */
	uint64_t	sched_key;	/* hints packed for the policy (sched_policy.h) */
#ifdef CONFIG_SCHED_TRACE
	uint16_t	enqueue_kthread; /* kthread that last readied it */
	uint16_t	rx_kthread;	/* whose RX queue its request came from */
#endif
	uint64_t	total_cycles;
	uint64_t	deadline_tsc;	/* absolute rdtsc() value; 0 = none */
	uint64_t	service_tsc;	/* expected run time in cycles; 0 = unknown */
	struct thread_tf	tf;
	struct list_node	link;
	struct list_node	interruptible_link;
	size_t			waitq_micros;
	uint64_t	tlsvar;
	uint64_t	fsbase;
};

extern uint64_t thread_get_total_cycles(thread_t *th);

/*
 * Low-level routines, these are helpful for bindings and synchronization
 * primitives.
 */

extern void thread_park_and_unlock_np(spinlock_t *l);
extern void thread_park_and_preempt_enable(void);
extern void thread_ready(thread_t *thread);
extern void thread_ready_head(thread_t *thread);
extern thread_t *thread_create(thread_fn_t fn, void *arg);
extern thread_t *thread_create_with_buf(thread_fn_t fn, void **buf, size_t len);
extern void thread_set_fsbase(thread_t *th, uint64_t fsbase);
extern void thread_free(thread_t *th);
extern int thread_set_hints(thread_t *th, const struct thread_hints *h);
extern void thread_get_hints(const thread_t *th, struct thread_hints *out);
extern int thread_self_sched_info(uint64_t *enqueue_tsc,
				  unsigned int *rx_kthread,
				  unsigned int *enqueue_kthread,
				  unsigned int *run_kthread);

DECLARE_PERTHREAD(thread_t *, __self);
DECLARE_PERTHREAD_ALIAS(thread_t * const, __self, __const_self);
DECLARE_PERTHREAD(uint64_t, runtime_fsbase);

static inline unsigned int get_current_affinity(void)
{
	return this_thread_id();
}

/**
 * thread_self - gets the currently running thread
 */
static inline thread_t *thread_self(void)
{
	return perthread_read_const_p(__const_self);
}

static inline uint64_t get_uthread_specific(void)
{
    return thread_self()->tlsvar;
}

static inline void set_uthread_specific(uint64_t val)
{
    thread_self()->tlsvar = val;
}


/*
 * High-level routines, use this API most of the time.
 */

extern void thread_yield(void);
extern int thread_spawn(thread_fn_t fn, void *arg);
extern int thread_spawn_with_hints(thread_fn_t fn, void *arg,
				   const struct thread_hints *h);
extern void thread_exit(void) __noreturn;

/**
 * thread_set_self_hints - sets scheduling hints for the running thread
 * @h: the hints to apply (takes effect the next time this thread is readied)
 */
static inline int thread_set_self_hints(const struct thread_hints *h)
{
	return thread_set_hints(thread_self(), h);
}
