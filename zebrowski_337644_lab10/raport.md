# Zadanie 1


Bajty dla równoległego są takie same jak w sekwencyjnym, to jest poprawne dla ECB
SHA-256: 393bf238029cfbf8f00589c51daf34d6b1e18fe00a06f93780113394dce39585
Ilosc roznych blokow 16 B: 32768
ilosc wszystkich blokow 16 B: 65536
czyli część bloków się powtarza.

Bloki ECB można szyfrować niezależnie, a powtarzające się bloki szyfrogramu
ujawniają powtarzające się bloki tekstu jawnego.

# Zadanie 2

Wynik równoległy i sekwencyjny taki sam. 
Długość tekstu: 1 359 846 B.
SHA-256: `829b2726e1c41c53e4c3a27448dc03382db39fd4a443c8a087f85b71807cfd76`.
Ostatni wiersz: „Wiersz 16384: koniec pliku, słowo kontrolne RUBIN-2048.”

Przy szyfrowaniu CBC każdy blok zależy od poprzedniego, ale przy deszyfrowaniu
gotowe bloki szyfrogramu można odszyfrować osobno, podając każdej porcji
poprzedni blok jako IV.