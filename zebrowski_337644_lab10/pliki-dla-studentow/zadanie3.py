from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path
from secrets import token_bytes
from statistics import median
from time import perf_counter

from Crypto.Cipher import AES


KEY = bytes.fromhex(
    "603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4"
)
NONCE = bytes.fromhex("f0f1f2f3f4f5f6f7")
CHUNK_SIZE = 64 * 1024
BENCHMARK_SIZE = 8 * 1024 * 1024
BENCHMARK_CHUNK_SIZE = 256 * 1024
REPEATS = 3


def encrypt_chunk(job: tuple[int, bytes]) -> bytes:
    offset, chunk = job
    cipher = AES.new(
        KEY,
        AES.MODE_CTR,
        nonce=NONCE,
        initial_value=offset // AES.block_size,
    )
    return cipher.encrypt(chunk)


def encrypt_sequential(data: bytes) -> bytes:
    cipher = AES.new(KEY, AES.MODE_CTR, nonce=NONCE, initial_value=0)
    return cipher.encrypt(data)


def encrypt_in_pool(pool, data: bytes, chunk_size: int) -> bytes:
    jobs = []
    for offset in range(0, len(data), chunk_size):
        jobs.append((offset, data[offset : offset + chunk_size]))
    return b"".join(pool.map(encrypt_chunk, jobs))


def benchmark_pool(data: bytes, workers: int, expected: bytes) -> tuple[float, float]:
    processing_times = []
    total_times = []
    warmup_data = bytes(BENCHMARK_CHUNK_SIZE)
    warmup_jobs = [(0, warmup_data) for _ in range(workers)]

    for _ in range(REPEATS):
        total_start = perf_counter()
        with Pool(workers) as pool:
            warmup_results = pool.map(encrypt_chunk, warmup_jobs, chunksize=1)
            if len(warmup_results) != workers:
                raise RuntimeError("Nie wszystkie zadania rozgrzewajace sie zakonczyly.")

            processing_start = perf_counter()
            result = encrypt_in_pool(pool, data, BENCHMARK_CHUNK_SIZE)
            processing_times.append(perf_counter() - processing_start)

        total_times.append(perf_counter() - total_start)
        if result != expected:
            raise AssertionError(f"Wynik puli {workers} nie zgadza sie z sekwencyjnym.")

    return median(processing_times), median(total_times)


def main() -> None:
    data = Path(__file__).with_name("dane.bin").read_bytes()
    if len(data) % AES.block_size:
        raise ValueError("dane.bin musi miec pelne bloki AES")

    with Pool(4) as pool:
        parallel = encrypt_in_pool(pool, data, CHUNK_SIZE)
    sequential = encrypt_sequential(data)

    unique_blocks = set()
    for offset in range(0, len(parallel), AES.block_size):
        unique_blocks.add(parallel[offset : offset + AES.block_size])

    print("Zadanie 3, podpunkt 1")
    print(f"Porownanie z sekwencyjnym: {parallel == sequential}")
    print(f"SHA-256: {sha256(parallel).hexdigest()}")
    print(f"Roznych blokow 16 B: {len(unique_blocks)}")
    print(f"Wszystkich blokow 16 B: {len(parallel) // AES.block_size}")

    benchmark_data = token_bytes(BENCHMARK_SIZE)
    expected = encrypt_sequential(benchmark_data)

    sequential_times = []
    for _ in range(REPEATS):
        start = perf_counter()
        result = encrypt_sequential(benchmark_data)
        sequential_times.append(perf_counter() - start)
        if result != expected:
            raise AssertionError("Wynik sekwencyjny jest niespojny.")

    sequential_median = median(sequential_times)
    print(f"\nPomiar {BENCHMARK_SIZE // (1024 * 1024)} MiB, mediana z {REPEATS} prob")
    print(
        f"Sekwencyjnie: {sequential_median:.6f} s, "
        f"{BENCHMARK_SIZE / (1024 * 1024) / sequential_median:.2f} MiB/s"
    )

    for workers in (1, 4):
        processing, total = benchmark_pool(benchmark_data, workers, expected)
        print(
            f"Pula {workers}: przetwarzanie {processing:.6f} s, "
            f"{BENCHMARK_SIZE / (1024 * 1024) / processing:.2f} MiB/s; "
            f"calosc {total:.6f} s, "
            f"{BENCHMARK_SIZE / (1024 * 1024) / total:.2f} MiB/s"
        )


if __name__ == "__main__":
    main()
