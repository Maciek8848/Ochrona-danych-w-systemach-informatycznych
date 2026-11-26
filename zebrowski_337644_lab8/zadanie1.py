from pathlib import Path
from time import perf_counter


def poteguj_modularnie(podstawa: int, wykladnik: int, modul: int) -> int:
    wynik = 1 % modul
    podstawa %= modul
    while wykladnik:
        if wykladnik & 1:
            wynik = wynik * podstawa % modul
        podstawa = podstawa * podstawa % modul
        wykladnik //= 2
    return wynik

def faktoryzuj(liczba: int) -> tuple[int, int]:
    dzielnik = 2
    while dzielnik * dzielnik <= liczba and liczba % dzielnik != 0:
        dzielnik = 3 if dzielnik == 2 else dzielnik + 2

    if dzielnik * dzielnik > liczba:
        raise ValueError("Modul nie ma nietrywialnego dzielnika.")
    return dzielnik, liczba // dzielnik



sciezka_wejscia = Path(__file__).parent / "pliki-dla-studentow" / "male_rsa.txt"
wartosci = {}
for wiersz in sciezka_wejscia.read_text(encoding="utf-8").splitlines():
    nazwa, wartosc = wiersz.split("=", 1)
    wartosci[nazwa.strip()] = wartosc.strip()

modul = int(wartosci["n"])
e = int(wartosci["e"])
szyfrogramy = [int(wartosc.strip()) for wartosc in wartosci["c"].split(",")]

poczatek = perf_counter()
p, q = faktoryzuj(modul)
czas_faktoryzacji = perf_counter() - poczatek


phi = (p - 1) * (q - 1)

d = pow(e, -1, phi)

if p * q != modul or e * d % phi != 1:
    raise ArithmeticError("Nie zgadza sie sprawdzenie klucza RSA.")


assert poteguj_modularnie(4, 13, 497) == 445
assert poteguj_modularnie(123, 0, modul) == 1


bajty = b"".join(
    poteguj_modularnie(szyfrogram, d, modul).to_bytes(4, "big")
    for szyfrogram in szyfrogramy
)
tekst = bajty.decode("utf-8").rstrip(" ")


print(f"p = {p}")
print(f"q = {q}")
print(f"phi(n) = {phi}")
print(f"d = {d}")
print(f"e * d % phi = {e * d % phi}")
print(f"Czas faktoryzacji = {czas_faktoryzacji:.6f} s")
print(f"Tekst jawny = {tekst}")
