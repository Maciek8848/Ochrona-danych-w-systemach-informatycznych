import secrets
from pathlib import Path

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.asymmetric import padding
from cryptography.hazmat.primitives.asymmetric.rsa import RSAPrivateKey, RSAPublicKey


OAEP = padding.OAEP(
    mgf=padding.MGF1(hashes.SHA256()),
    algorithm=hashes.SHA256(),
    label=None,
)


def odszyfruj(paczka: bytes, klucz: RSAPrivateKey) -> bytes:
    if len(paczka) < 2:
        raise ValueError("Plik jest za krotki na naglowek.")

    dlugosc_klucza = int.from_bytes(paczka[:2], "big")
    rozmiar_modulu = (klucz.key_size + 7) // 8
    if dlugosc_klucza != rozmiar_modulu:
        raise ValueError("Dlugosc zaszyfrowanego klucza nie zgadza sie z RSA.")
    if len(paczka) < dlugosc_klucza + 30:
        raise ValueError("Plik jest uciety.")

    poczatek_nonce = 2 + dlugosc_klucza
    nonce = paczka[poczatek_nonce : poczatek_nonce + 12]
    szyfrogram = paczka[poczatek_nonce + 12 :]

    klucz_aes = klucz.decrypt(paczka[2:poczatek_nonce], OAEP)
    if len(klucz_aes) != 32:
        raise ValueError("Odszyfrowany klucz AES nie ma 32 bajtow.")

    return AESGCM(klucz_aes).decrypt(nonce, szyfrogram, None)


def zaszyfruj(tekst: bytes, klucz: RSAPublicKey) -> bytes:
    klucz_aes = AESGCM.generate_key(bit_length=256)
    nonce = secrets.token_bytes(12)
    klucz_zaszyfrowany = klucz.encrypt(klucz_aes, OAEP)
    szyfrogram = AESGCM(klucz_aes).encrypt(nonce, tekst, None)
    dlugosc = len(klucz_zaszyfrowany)

    return dlugosc.to_bytes(2, "big") + klucz_zaszyfrowany + nonce + szyfrogram


katalog = Path(__file__).parent
pliki = katalog / "pliki-dla-studentow"

klucz_prywatny = serialization.load_pem_private_key(
    (pliki / "klucz_prywatny.pem").read_bytes(),
    password=b"Lab8-cwiczenie",
)
if not isinstance(klucz_prywatny, RSAPrivateKey):
    raise TypeError("Plik nie zawiera klucza prywatnego RSA.")

klucz_prowadzacego = serialization.load_pem_public_key(
    (pliki / "klucz_prowadzacego.pem").read_bytes()
)
if not isinstance(klucz_prowadzacego, RSAPublicKey):
    raise TypeError("Plik nie zawiera klucza publicznego RSA.")


paczka = (pliki / "paczka.bin").read_bytes()
tekst = odszyfruj(paczka, klucz_prywatny).decode("utf-8")
print("L dla paczka.bin:", int.from_bytes(paczka[:2], "big"))
print("Odszyfrowany tekst:")
print(tekst)

wiersze = tekst.splitlines()
if not wiersze:
    raise ValueError("Odszyfrowany tekst jest pusty.")

odpowiedz = f"{wiersze[0]}\nMaciek8848".encode("utf-8")
paczka_odpowiedzi = zaszyfruj(odpowiedz, klucz_prowadzacego)
(katalog / "odpowiedz.bin").write_bytes(paczka_odpowiedzi)
print("L dla odpowiedz.bin:", int.from_bytes(paczka_odpowiedzi[:2], "big"))


zmieniona_paczka = bytearray(paczka)
dlugosc_klucza = int.from_bytes(paczka[:2], "big")
indeks_szyfrogramu = 2 + dlugosc_klucza + 12
zmieniona_paczka[indeks_szyfrogramu] ^= 1

try:
    odszyfruj(bytes(zmieniona_paczka), klucz_prywatny)
except InvalidTag:
    print("paczka odrzucona).")
else:
    raise AssertionError("Paczka nie została odrzucona")
