from pathlib import Path

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPublicKey


SHA256 = hashes.SHA256()
PSS = padding.PSS(mgf=padding.MGF1(SHA256), salt_length=32)


def zweryfikuj_podpis(klucz: RSAPublicKey, tresc: bytes, podpis: bytes) -> bool:
    try:
        klucz.verify(podpis, tresc, PSS, SHA256)
        return True
    except InvalidSignature:
        return False


katalog = Path(__file__).parent
dokumenty = katalog / "pliki-dla-studentow" / "dokumenty"
sciezka_klucza = katalog / "pliki-dla-studentow" / "klucz_podpisu.pem"

klucz_publiczny = serialization.load_pem_public_key(sciezka_klucza.read_bytes())
if not isinstance(klucz_publiczny, RSAPublicKey):
    raise TypeError("Plik klucza podpisującego nie zawiera klucza RSA.")

pliki = sorted(dokumenty.glob("*.txt"))
if len(pliki) != 4:
    raise ValueError(f"Oczekiwano 4 dokumentów, znaleziono {len(pliki)}.")

print("Weryfikacja dokumentów:")
for plik in pliki:
    tresc = plik.read_bytes()
    podpis = plik.with_suffix(plik.suffix + ".sig").read_bytes()
    wynik = "OK" if zweryfikuj_podpis(klucz_publiczny, tresc, podpis) else "BŁĄD"
    print(f"{plik.name}: {wynik}")


klucz_prywatny = rsa.generate_private_key(public_exponent=65537, key_size=3072)
klucz_wlasny_publiczny = klucz_prywatny.public_key()
tresc = "Laboratorium 8: Maciek8848".encode("utf-8")
podpis = klucz_prywatny.sign(tresc, PSS, SHA256)

(katalog / "podpis.txt").write_bytes(tresc)
(katalog / "podpis.txt.sig").write_bytes(podpis)
(katalog / "moj_klucz_publiczny.pem").write_bytes(
    klucz_wlasny_publiczny.public_bytes(
        serialization.Encoding.PEM,
        serialization.PublicFormat.SubjectPublicKeyInfo,
    )
)


print(
    "Podpis przed zmianą:",
    "OK" if zweryfikuj_podpis(klucz_wlasny_publiczny, tresc, podpis) else "BŁĄD",
)

kopia = bytearray(tresc)
kopia[0] ^= 1
print(
    "Podpis po zmianie bajtu:",
    "OK" if zweryfikuj_podpis(klucz_wlasny_publiczny, kopia, podpis) else "BŁĄD",
)
