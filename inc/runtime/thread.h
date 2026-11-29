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
 * A thread may carry any subset of these. Setting a zero-initialized struct
 * resets a thread to NORMAL with no deadline or service time. (A thread
 * that never set hints is not always NORMAL: it inherits its creator's
 * class; see below.)
 *
 * What the scheduler does with them (CONFIG_THREAD_HINTS=y):
 *  - Nothing changes until some thread is given a class other than NORMAL
 *    (or a policy is chosen with runtime_sched_policy). Until then every
 *    runqueue is plain FIFO, as without hints; the stats report this as
 *    sched_active 0. After that,
 *    the runtime's own threads run ahead of NORMAL application threads (see
 *    the next point); this includes loopback delivery, so a flood of
 *    loopback packets creates work that runs ahead of NORMAL threads.
 *  - Each kthread then picks from its own runqueue by class: runtime helper
 *    threads, then HIGH (and the runtime's service threads), then NORMAL,
 *    then LOW; FIFO within a class. Runtime threads cannot be given hints
 *    (thread_set_hints() returns -EPERM).
 *  - It is not global and not preemptive. A running thread is never
 *    interrupted for a higher class; work stealing takes threads in queue
 *    order regardless of class; a thread waiting in another kthread's queue,
 *    or in a runqueue's overflow list (beyond 32 entries), is not seen.
 *  - A LOW thread can wait indefinitely while higher classes keep arriving.
 *    It still counts as queued work, so the IOKernel sees its queue as
 *    congested and may add cores.
 *  - There is no priority inheritance: a HIGH thread blocked on a lock held
 *    by a LOW thread waits for it. A HIGH thread that spins on thread_yield()
 *    waiting for a lower-class thread on the same kthread can livelock.
 *  - deadline_us and service_us are stored (thread_get_hints) but do not yet
 *    affect the order.
 *  - A new thread inherits its creator's class, unless the creator is a
 *    runtime thread; deadlines and service times are not inherited.
 */

/* priority classes; NORMAL is 0 so that a zeroed hint struct is the default */
enum {
	THREAD_PRIO_NORMAL = 0,	/* default: FIFO by wake time, as before */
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
	bool	hinted:1;	/* true if prio_class != NORMAL or a deadline is set */
	bool	rx_kthread_set:1; /* rx_kthread was set when it was spawned */
	bool	runtime:1;	/* runtime helper or service thread */
	bool	thread_running;
	atomic8_t	interrupt_state;
	uint8_t		prio_class;	/* THREAD_PRIO_* (incl. SOFTIRQ) */
	struct stack	*stack;
	uint16_t	last_cpu;
	uint16_t	cur_kthread;
	uint64_t	ready_tsc;	/* may be backdated (see thread_ready_head) */
	uint64_t	enqueue_tsc;	/* when last readied (wait accounting) */
	uint64_t	sched_key;	/* hints packed for the policy (sched_policy.h) */
	uint16_t	enqueue_kthread; /* kthread that last readied it */
	uint16_t	rx_kthread;	/* whose RX queue its request came from */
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
extern void thread_self_sched_info(uint64_t *enqueue_tsc,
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
