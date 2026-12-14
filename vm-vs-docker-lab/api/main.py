import math
import time
from fastapi import FastAPI

app = FastAPI(title="VM vs Container Performance API", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok", "timestamp": time.time()}


@app.get("/compute")
def compute(n: int = 20000):
    """Lightweight CPU-bound prime counting endpoint for API benchmarking."""
    start = time.perf_counter()
    primes = 0
    for num in range(2, n + 1):
        limit = math.isqrt(num)
        if all(num % d != 0 for d in range(2, limit + 1)):
            primes += 1
    elapsed_ms = round((time.perf_counter() - start) * 1000, 3)
    return {"n": n, "primes": primes, "elapsed_ms": elapsed_ms}
