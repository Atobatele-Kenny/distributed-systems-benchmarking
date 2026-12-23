# Experimental methodology

The client uses a spawned process pool on every platform. Each trial creates a new pool, submits a warm-up batch and waits for it to finish. Timing begins before the first measured submission and ends after the last completion is observed. Pool shutdown is excluded. The fixed request count and outstanding window are shared across worker counts.

The CPU workload uses PBKDF2-HMAC-SHA256 with a fixed iteration count. The waiting workload uses sleep; it models occupied worker slots during a wait, not actual external I/O. Payloads are serialised across the process boundary.

Latency is client-observed completion time minus submission time. The client observes batches of completed futures, so measurements include observation delay. Service time is measured inside the worker. Percentiles use the nearest-rank definition. Summary percentiles are medians of per-trial percentiles, not pooled request percentiles.

This is a closed-loop benchmark: slow completions reduce the rate of new submissions. It cannot characterise an independently arriving open-loop workload or establish overload behaviour at a fixed external arrival rate. A larger outstanding window changes queueing and should be treated as a separate experiment.

Trials run sequentially in fixed order, with three repetitions by default. Thermal effects, background load, CPU quotas and frequency scaling are uncontrolled. The recorded logical CPU count does not establish available physical cores or CPU entitlement. For stronger inference, randomise trial order, increase repetitions and request counts, and record resource utilisation and machine configuration.
