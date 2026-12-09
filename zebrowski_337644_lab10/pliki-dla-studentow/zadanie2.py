from hashlib import sha256
from multiprocessing import Pool
from pathlib import Path

from Crypto.Cipher import AES
from Crypto.Util.Padding import unpad


KEY = bytes.fromhex(
    "603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4"
)
IV = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
CHUNK_SIZE = 64 * 1024


def decrypt_chunk(job: tuple[bytes, bytes]) -> bytes:
    chunk, iv = job
    return AES.new(KEY, AES.MODE_CBC, iv).decrypt(chunk)


def main() -> None:
    ciphertext = Path(__file__).with_name("cbc.bin").read_bytes()
    if not ciphertext or len(ciphertext) % AES.block_size:
        raise ValueError("cbc.bin musi zawierac pelne bloki AES")

    jobs = []
    for offset in range(0, len(ciphertext), CHUNK_SIZE):
        chunk = ciphertext[offset : offset + CHUNK_SIZE]
        chunk_iv = IV if offset == 0 else ciphertext[offset - AES.block_size : offset]
        jobs.append((chunk, chunk_iv))

    with Pool(4) as pool:
        decrypted_chunks = pool.map(decrypt_chunk, jobs)
    parallel = unpad(b"".join(decrypted_chunks), AES.block_size)

    sequential_padded = AES.new(KEY, AES.MODE_CBC, IV).decrypt(ciphertext)
    sequential = unpad(sequential_padded, AES.block_size)

    text = parallel.decode("utf-8")
    print(parallel == sequential)
    print(f"Dlugosc tekstu: {len(parallel)} B")
    print(f"SHA-256: {sha256(parallel).hexdigest()}")
    print(f"Ostatni wiersz: {text.splitlines()[-1]}")


if __name__ == "__main__":
    main()
