import asyncio
import statistics
import time
from nexus_trigger_async import NexusTriggerAsync   # adjust the import if needed

async def benchmark_async_trigger(port="/dev/ttyUSB0", n=2000):# COM3 in Windows
    """
    Benchmark async trigger sending by measuring the time spent
    inside trig.send(...) for n iterations.

    Runs on Windows/Linux/macOS.
    """
    print(f"\n⚡ Starting async benchmark: {n} triggers on {port}")

    timings = []

    async with NexusTriggerAsync(port) as trig:
        # Warm-up write (avoids measuring initial driver/setup overhead)
        await trig.send(1)

        for i in range(n):
            code = (i % 255) + 1  # cycle through 1..255

            t0 = time.perf_counter()
            await trig.send(code)
            t1 = time.perf_counter()

            timings.append(t1 - t0)

    # ---- Statistics ----
    avg = statistics.mean(timings)
    stdev = statistics.stdev(timings)
    minimum = min(timings)
    maximum = max(timings)

    print("\n=== Async Trigger Benchmark Results ===")
    print(f"Samples:               {n}")
    print(f"Average latency:       {avg * 1e6:12.2f} μs")
    print(f"Std deviation:         {stdev * 1e6:12.2f} μs")
    print(f"Minimum latency:       {minimum * 1e6:12.2f} μs")
    print(f"Maximum latency:       {maximum * 1e6:12.2f} μs")
    print(f"Estimated max rate:    {1 / avg:12.2f} triggers/sec")
    print("========================================\n")

    return {
        "average": avg,
        "stdev": stdev,
        "min": minimum,
        "max": maximum,
        "rate": 1 / avg,
    }

if __name__ == "__main__":
    # Default benchmark: COM3, 2000 triggers
    asyncio.run(benchmark_async_trigger("/dev/ttyUSB0", 2000))
