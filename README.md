# Distributed Systems Benchmarking

I wanted to follow my resource allocation simulation with an experiment in which service capacity is measured rather than assumed. The question is whether increasing the number of workers actually improves the rate at which a system completes requests, and what happens to response time as work accumulates.

This repository is a deliberately small local process-based testbed. A client submits requests to independent worker processes through Python's process pool. The process boundary introduces serialisation, inter-process communication and scheduling overhead, although it does not reproduce the network behaviour of a multi-host distributed system.

## What I am measuring

There are two workloads. The first performs a fixed PBKDF2 computation for each request. The second sleeps for a configurable interval, representing a worker waiting for an external operation. The latter is a synthetic waiting workload, not a disk or network I/O benchmark.

The client maintains a bounded number of outstanding requests. When a request completes, another can be submitted until the experiment reaches its request count. I have kept that concurrency window constant across worker counts so that the comparison changes worker capacity rather than the number of requests the client is allowed to submit.

Response time is measured from submission until the client observes completion. It therefore includes time spent waiting for a worker, process communication, execution and client observation overhead. Worker execution time is recorded separately. Process pool creation and a preliminary warm-up batch sit outside the measured interval, although the warm-up does not guarantee that every worker has completed a task.

Throughput is completed requests divided by elapsed time. Speedup is measured relative to the one-worker baseline for the same workload, and parallel efficiency is speedup divided by worker count. The experiment retains individual trial metrics and reports medians across repetitions.

## Running it

```bash
python3 -m unittest discover -s tests -v
python3 -m benchmark.runner --workers 1 2 4 8 --requests 120 --inflight 16 --repeats 3
```

The output is written to `results/benchmark.json`, including the machine architecture, logical CPU count, Python version and all trial parameters. No third-party packages are required.

To investigate communication overhead, repeat the experiment with a larger `--payload-bytes` value while keeping the other settings unchanged. For the CPU workload, changing the payload also changes the input to PBKDF2, so the comparison does not isolate serialisation perfectly.

## Interpreting the measurements

I would not expect speedup to remain proportional to worker count indefinitely. The available cores, process scheduling, serialisation and the client's ability to dispatch work all constrain the result. The waiting workload may behave differently because workers spend much of their time inactive.

The [methodology](docs/methodology.md) explains the timing boundaries and the limitations of the closed-loop workload. The [analysis notes](docs/analysis.md) describe how to interpret throughput and latency together.

The [observed results](docs/results.md) show how CPU and waiting workloads diverge as worker count increases, and why throughput and tail latency should be considered together.

This is a local concurrency and IPC experiment, not a cloud provider benchmark. It does not model network partitions, distributed consensus, replication or cross-host latency. Those require a different experimental setup.
