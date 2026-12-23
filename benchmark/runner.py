"""Closed-loop request benchmark across local process boundaries."""
import argparse
import concurrent.futures as cf
import hashlib
import json
import math
import multiprocessing as mp
import os
import platform
import statistics
import time
from pathlib import Path

def work(kind, rounds, delay, payload):
    start = time.perf_counter()
    if kind == "cpu":
        hashlib.pbkdf2_hmac("sha256", payload, b"benchmark", rounds)
    elif kind == "wait":
        time.sleep(delay)
    else:
        raise ValueError("Unknown workload")
    return time.perf_counter() - start

def percentile(values, p):
    if not values or not 0 < p <= 100:
        raise ValueError("Invalid percentile")
    return sorted(values)[math.ceil(len(values)*p/100)-1]

def trial(kind, workers, requests, inflight, rounds=20000, delay=0.01, payload_bytes=1024):
    if min(workers, requests, inflight, rounds, payload_bytes) < 1 or delay < 0:
        raise ValueError("Invalid benchmark parameters")
    payload = b"x" * payload_bytes
    latencies, services = [], []
    with cf.ProcessPoolExecutor(max_workers=workers, mp_context=mp.get_context("spawn")) as pool:
        # Warm up outside the measurement window.
        warm = [pool.submit(work, kind, rounds, delay, payload) for _ in range(workers*2)]
        for f in warm:
            f.result()
        pending = {}
        submitted = 0
        start = time.perf_counter()
        def submit():
            nonlocal submitted
            stamp = time.perf_counter()
            f = pool.submit(work, kind, rounds, delay, payload)
            pending[f] = stamp
            submitted += 1
        for _ in range(min(inflight, requests)):
            submit()
        while pending:
            done, _ = cf.wait(pending, return_when=cf.FIRST_COMPLETED)
            observed = time.perf_counter()
            for f in done:
                services.append(f.result())
                latencies.append(observed - pending.pop(f))
            for _ in range(min(len(done), requests-submitted)):
                submit()
        elapsed = time.perf_counter() - start
    return dict(workload=kind, workers=workers, requests=requests, inflight=inflight,
                rounds=rounds, delay=delay, payload_bytes=payload_bytes,
                elapsed_s=elapsed, throughput=requests/elapsed,
                p50_ms=1000*percentile(latencies,50),
                p95_ms=1000*percentile(latencies,95),
                p99_ms=1000*percentile(latencies,99),
                mean_service_ms=1000*statistics.mean(services))

def experiment(workers, requests, inflight, repeats, rounds, delay, payload_bytes):
    if repeats < 1 or 1 not in workers or len(set(workers)) != len(workers):
        raise ValueError("Require positive repeats and unique worker counts including one")
    rows = []
    for kind in ("cpu", "wait"):
        for n in workers:
            for repeat in range(repeats):
                rows.append(dict(repeat=repeat, **trial(kind,n,requests,inflight,rounds,delay,payload_bytes)))
    summary = []
    for kind in ("cpu","wait"):
        baseline = statistics.median(r["throughput"] for r in rows if r["workload"]==kind and r["workers"]==1)
        for n in workers:
            group = [r for r in rows if r["workload"]==kind and r["workers"]==n]
            rate = statistics.median(r["throughput"] for r in group)
            summary.append(dict(workload=kind, workers=n, throughput=rate,
                                speedup=rate/baseline, efficiency=rate/baseline/n,
                                median_trial_p95_ms=statistics.median(r["p95_ms"] for r in group),
                                median_trial_p99_ms=statistics.median(r["p99_ms"] for r in group)))
    return dict(environment=dict(platform=platform.platform(), machine=platform.machine(),
                                 python=platform.python_version(), logical_cpus=os.cpu_count()),
                trials=rows, summary=summary)

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--workers", nargs="+", type=int, default=[1,2,4,8])
    p.add_argument("--requests", type=int, default=120)
    p.add_argument("--inflight", type=int, default=16)
    p.add_argument("--repeats", type=int, default=3)
    p.add_argument("--rounds", type=int, default=20000)
    p.add_argument("--delay", type=float, default=0.01)
    p.add_argument("--payload-bytes", type=int, default=1024)
    p.add_argument("--output", default="results/benchmark.json")
    a = p.parse_args()
    result = experiment(a.workers,a.requests,a.inflight,a.repeats,a.rounds,a.delay,a.payload_bytes)
    path = Path(a.output)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result,indent=2))
    print(json.dumps(result["summary"],indent=2))

if __name__ == "__main__":
    main()
