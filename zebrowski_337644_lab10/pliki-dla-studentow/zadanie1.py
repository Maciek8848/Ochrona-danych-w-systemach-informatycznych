from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path

from Crypto.Cipher import AES


KEY = bytes.fromhex(
    "603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4"
)
CHUNK_SIZE = 64 * 1024


def encrypt_chunk(chunk: bytes) -> bytes:
    return AES.new(KEY, AES.MODE_ECB).encrypt(chunk)


def main() -> None:
    data = Path(__file__).with_name("dane.bin").read_bytes()
    if len(data) % AES.block_size:
        raise ValueError("dane.bin nie ma pełnych bloków AES")

    chunks = []
    for i in range(0, len(data), CHUNK_SIZE):
        chunks.append(data[i : i + CHUNK_SIZE])

    with Pool(4) as pool:
        parallel = b"".join(pool.map(encrypt_chunk, chunks))
    sequential = AES.new(KEY, AES.MODE_ECB).encrypt(data)

    digest = sha256(parallel).hexdigest()
    unique_blocks = set()
    for i in range(0, len(parallel), AES.block_size):
        unique_blocks.add(parallel[i : i + AES.block_size])

    print(parallel == sequential)
    print(f"SHA-256: {digest}")
    print(f"Ilosc roznych blokow 16 B: {len(unique_blocks)}")
    print(f"ilosc wszystkich blokow 16 B: {len(parallel) // AES.block_size}")


if __name__ == "__main__":
    main()
