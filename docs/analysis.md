# Reading the results

For N completed requests in elapsed time T, throughput X=N/T. Relative speedup S(p)=X(p)/X(1), where p is worker count, and efficiency E(p)=S(p)/p. These ratios use median trial throughput for each workload.

Amdahl's law provides a useful conceptual reference: for a fixed serial fraction f, idealised speedup is 1/(f+(1-f)/p). The benchmark does not estimate f or fit this law. Communication overhead, scheduling and waiting can violate its simplifying assumptions.

Compare throughput against p95 and p99 latency rather than selecting the highest throughput in isolation. With a fixed outstanding window, higher throughput often reduces queue residence, but contention may increase execution time. Compare mean worker service time with client latency to investigate the distinction, without treating their difference as an exact queueing measurement.

With 120 requests per trial, p99 is determined by very few observations. Increase the sample size for tail analysis. Three repeats provide a basic robustness check, not a confidence interval. The [observed results](results.md) record one execution on a specified machine; they should not be generalised to other environments.
