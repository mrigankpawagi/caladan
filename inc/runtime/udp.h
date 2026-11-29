/*
 * udp.h - UDP sockets
 */

#pragma once

#include <base/types.h>
#include <net/ethernet.h>
#include <net/ip.h>
#include <net/udp.h>
#include <runtime/net.h>
#include <runtime/poll.h>
#include <runtime/thread.h>
#include <sys/uio.h>

/* the maximum possible payload size (for the largest possible MTU) */
#define UDP_MAX_PAYLOAD \
	(ETH_MAX_MTU - sizeof(struct ip_hdr) - sizeof(struct udp_hdr))

extern unsigned int udp_payload_size;

/**
 * udp_get_payload_size - returns the MTU-limited payload size
 */
static inline unsigned int udp_get_payload_size(void)
{
	return udp_payload_size;
}


/*
 * UDP Socket API
 */

struct udpconn;
typedef struct udpconn udpconn_t;


extern int __udp_dial(struct netaddr laddr, struct netaddr raddr,
		    udpconn_t **c_out, bind_token_t *token);
extern int __udp_listen(struct netaddr laddr, udpconn_t **c_out, bind_token_t *token);

static inline int udp_dial(struct netaddr laddr, struct netaddr raddr,
	udpconn_t **c_out)
{
	return __udp_dial(laddr, raddr, c_out, NULL);
}

static inline int udp_listen(struct netaddr laddr, udpconn_t **c_out)
{
	return __udp_listen(laddr, c_out, NULL);
}

extern struct netaddr udp_local_addr(udpconn_t *c);
extern struct netaddr udp_remote_addr(udpconn_t *c);
extern int udp_set_buffers(udpconn_t *c, int read_mbufs, int write_mbufs);

extern ssize_t udp_read_from2(udpconn_t *c, void *buf, size_t len,
			     struct netaddr *raddr, bool peek, bool nonblocking);
extern ssize_t udp_write_to2(udpconn_t *c, const void *buf, size_t len,
			    const struct netaddr *raddr, bool nonblocking);
extern ssize_t udp_writev_to2(udpconn_t *c, const struct iovec *iov, int iovcnt,
                     const struct netaddr *raddr, bool nonblocking,
                     const struct aux_tx_pkt_data *aux);
extern ssize_t udp_readv_from2(udpconn_t *c, const struct iovec *iov, int iovcnt,
                      struct netaddr *raddr, bool peek, bool nonblocking,
                      struct aux_rx_pkt_data *aux);

static inline ssize_t udp_read_from(udpconn_t *c, void *buf, size_t len,
			     struct netaddr *raddr)
{
	return udp_read_from2(c, buf, len, raddr, false, false);
}

static inline ssize_t udp_write_to(udpconn_t *c, const void *buf, size_t len,
			    const struct netaddr *raddr)
{
	return udp_write_to2(c, buf, len, raddr, false);
}

extern ssize_t udp_read(udpconn_t *c, void *buf, size_t len);
extern ssize_t udp_write(udpconn_t *c, const void *buf, size_t len);
extern void udp_shutdown(udpconn_t *c);
extern void udp_close(udpconn_t *c);

extern void udp_set_nonblocking(udpconn_t *c, bool nonblocking);
extern void udp_poll_install_cb(udpconn_t *c, poll_notif_fn_t setfn,
			                    poll_notif_fn_t clearfn, unsigned long data);

/*
 * UDP Parallel API
 */

struct udpspawner;
typedef struct udpspawner udpspawner_t;

struct udp_spawn_data {
	const void	*buf;
	size_t		len;
	struct netaddr	laddr;
	struct netaddr	raddr;
	void		*release_data;
};

typedef void (*udpspawn_fn_t)(struct udp_spawn_data *d);

/*
 * A classifier inspects a datagram (payload and addresses, in @d) and fills
 * in scheduling hints for the thread that will handle it. Leaving @h zeroed
 * means "no hints"; if the hints are invalid, the handler runs with none.
 * @arg is the pointer given to udp_create_spawner_classified().
 *
 * Context: it runs in a runtime packet-processing thread (or, for loopback
 * traffic, a runtime delivery thread), before the handler thread is queued,
 * with preemption enabled but inside an RCU read-side section. Calls for
 * different datagrams can run at the same time on different kthreads. It
 * must be short and must not block, yield, sleep, or take a mutex; it may
 * only read @d.
 *
 * Lifetime: a classifier call may still be running after
 * udp_destroy_spawner() returns, so @arg must stay valid until an RCU grace
 * period has passed (call synchronize_rcu() before freeing it).
 */
typedef void (*udpspawn_classify_fn_t)(void *arg,
				       const struct udp_spawn_data *d,
				       struct thread_hints *h);

extern int udp_create_spawner(struct netaddr laddr, udpspawn_fn_t fn,
			      udpspawner_t **s_out);
extern int udp_create_spawner_classified(struct netaddr laddr,
					 udpspawn_fn_t fn,
					 udpspawn_classify_fn_t classify,
					 void *classify_arg,
					 udpspawner_t **s_out);
extern void udp_destroy_spawner(udpspawner_t *s);
extern ssize_t udp_send(const void *buf, size_t len,
			struct netaddr laddr, struct netaddr raddr);
extern ssize_t udp_sendv(const struct iovec *iov, int iovcnt,
			 struct netaddr laddr, struct netaddr raddr);
extern void udp_spawn_data_release(void *release_data);

/**
 * udp_respond - sends a response datagram to a spawner datagram
 * @buf: a buffer containing the datagram
 * @len: the length of the datagram
 * @d: the UDP spawner data
 *
 * Returns @len if successful, otherwise fail.
 */
static inline ssize_t udp_respond(const void *buf, size_t len,
				  struct udp_spawn_data *d)
{
	return udp_send(buf, len, d->laddr, d->raddr);
}

static inline ssize_t udp_respondv(const struct iovec *iov, int iovcnt,
				   struct udp_spawn_data *d)
{
	return udp_sendv(iov, iovcnt, d->laddr, d->raddr);
}
