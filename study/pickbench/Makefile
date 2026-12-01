# pickbench: cycles per pick (DESIGN.md section 8.4). Run it on the server
# node with the clock pinned:
#   make && ./pickbench > pickbench.csv            plain policies
#   make options && ./pickbench > pickbench.csv    plus +cap/+promote (needs a
#       sched_policy.h with them; HEADER=/path/to/sched_policy.h for another)
CFLAGS ?= -O2 -march=native -Wall
HEADER ?= ../../runtime/sched_policy.h

pickbench: pickbench.c $(HEADER)
	$(CC) $(CFLAGS) -DPICKBENCH_POLICY_HEADER='"$(abspath $(HEADER))"' -o $@ pickbench.c

options: pickbench.c $(HEADER)
	$(CC) $(CFLAGS) -DPICKBENCH_OPTIONS -DPICKBENCH_POLICY_HEADER='"$(abspath $(HEADER))"' \
		-o pickbench pickbench.c

clean:
	rm -f pickbench

.PHONY: clean options
