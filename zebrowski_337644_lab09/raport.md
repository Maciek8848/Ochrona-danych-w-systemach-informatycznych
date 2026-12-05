## Zadanie 1

Weryfikacja: `serwer.crt: OK`
Issuer: CN=Lab9 CA Maciek8848
SAN: DNS:localhost
EKU: TLS Web Server Authentication (serverAuth)

Certyfikat serwera ma `CA:FALSE`, bo jest certyfikatem końcowym i nie może wystawiać kolejnych certyfikatów, więc przejęcie jego klucza nie pozwoli fałszować certyfikatów innych podmiotów.

## Zadanie2


Próba	                                         Wynik	                                 Kod curl
--cacert /pki/ca.crt https://localhost:8443/	 HTTP 200	                                0
bez CA, https://localhost:8443/             	000, unable to get local i...	            60
--cacert /pki/ca.crt https://127.0.0.1:8443...   000, no alternative certificate.....      	60

Wersja TLS: `TLSv1.3` (`Verification: OK`, `Verified peername: localhost`)
Log: `::1 [05/Dec/2026:00:37:07 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="-" weryfikacja=NONE`

Poza poprawnym podpisem klient sprawdza okres ważności certyfikatu, jego przeznaczenie (EKU serverAuth) oraz to, czy nazwa lub adres IP z URL-a zgadza się z wpisami SAN.
