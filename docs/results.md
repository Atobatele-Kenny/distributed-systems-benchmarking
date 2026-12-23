# Observed benchmark results

I ran the default experiment on an ARM64 Mac reporting eight logical CPUs, macOS 14.2.1 and Python 3.12.16. Each configuration used 120 requests, a fixed outstanding window of 16 and three repetitions. The CPU workload used 20,000 PBKDF2 iterations; the waiting workload used a 10 ms sleep. Payload size was 1,024 bytes.

The table records the observed median trial throughput and median trial latency percentiles, rounded for presentation.

| Workload | Workers | Requests/s | Speedup | Efficiency | p95 (ms) | p99 (ms) |
|---|---:|---:|---:|---:|---:|---:|
| CPU | 1 | 260.46 | 1.00 | 100.0% | 61.52 | 61.62 |
| CPU | 2 | 520.14 | 2.00 | 99.9% | 30.76 | 31.05 |
| CPU | 4 | 736.83 | 2.83 | 70.7% | 24.50 | 25.45 |
| CPU | 8 | 979.68 | 3.76 | 47.0% | 22.76 | 28.28 |
| Waiting | 1 | 80.69 | 1.00 | 100.0% | 201.40 | 201.82 |
| Waiting | 2 | 161.14 | 2.00 | 99.8% | 101.28 | 101.55 |
| Waiting | 4 | 318.86 | 3.95 | 98.8% | 50.96 | 51.55 |
| Waiting | 8 | 632.39 | 7.84 | 98.0% | 26.14 | 26.56 |

What interests me here is the divergence between the workloads beyond two workers. Doubling CPU workers from four to eight increases throughput by approximately 33%, while efficiency falls from 70.7% to 47.0%. The waiting workload retains near-linear scaling because independent waiting periods can overlap. This is consistent with the workload design, but the experiment does not isolate the cause of the CPU scaling limitation. CPU utilisation, core topology, frequency and scheduling were not profiled.

There is also a distinction between throughput and tail latency. CPU p95 improves from 24.50 to 22.76 ms between four and eight workers, while p99 rises from 25.45 to 28.28 ms. I would not infer a statistically reliable tail regression from such a small sample, but it illustrates why throughput alone is insufficient for selecting a concurrency level.

These measurements are specific to the recorded environment and closed-loop request pattern. They are not cloud performance estimates or evidence of multi-host scalability. The waiting workload is synthetic, not measured external I/O. The machine model and raw trial observations are not included in this published summary; rerunning the benchmark generates the full trial-level JSON for the new run.

See [methodology](methodology.md) for timing boundaries and experimental limitations.
