import time
import statistics
from nexus_trigger import NexusTrigger  # your class

def benchmark_trigger(port="/dev/ttyUSB0", n=1000):
    """
    Benchmark the NexusTrigger class by sending `n` triggers
    and measuring the latency of serial write calls.
    """

    print(f"Starting benchmark: {n} triggers on {port}")

    with NexusTrigger("/dev/ttyUSB0") as trigger: # COM3 in Windows

        timings = []

        # Warm-up write (avoids including initial overhead)
        trigger.send(1)

        for i in range(n):
            code = (i % 255) + 1  # cycle through 1..255

            t0 = time.perf_counter()
            trigger.send(code)
            t1 = time.perf_counter()

            timings.append(t1 - t0)

    trigger.close()

    # Statistics
    avg = statistics.mean(timings)
    stdev = statistics.stdev(timings)
    minimum = min(timings)
    maximum = max(timings)

    print("\n=== Trigger Benchmark Results ===")
    print(f"Samples: {n}")
    print(f"Average latency:     {avg * 1e6:10.2f} μs")
    print(f"Std deviation:       {stdev * 1e6:10.2f} μs")
    print(f"Minimum latency:     {minimum * 1e6:10.2f} μs")
    print(f"Maximum latency:     {maximum * 1e6:10.2f} μs")
    print(f"Max trigger rate:    {1 / avg:10.2f} triggers/sec")
    print("================================\n")

if __name__ == "__main__":
    benchmark_trigger(port="/dev/ttyUSB0", n=2000)
