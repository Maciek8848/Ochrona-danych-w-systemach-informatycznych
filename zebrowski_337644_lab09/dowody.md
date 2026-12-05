## Zadanie 1
WARN[0000] Found orphan containers (pliki-dla-studentow-zbieracz-1) for this project. If you removed or renamed this service in your compose file, you can run this command with the --remove-orphans flag to clean it up. 
Container pliki-dla-studentow-narzedzia-run-2e93d01f9c43 Creating 
Container pliki-dla-studentow-narzedzia-run-2e93d01f9c43 Created 
serwer.crt: OK
WARN[0000] Found orphan containers (pliki-dla-studentow-zbieracz-1) for this project. If you removed or renamed this service in your compose file, you can run this command with the --remove-orphans flag to clean it up. 
Container pliki-dla-studentow-narzedzia-run-008ab6c364c2 Creating 
Container pliki-dla-studentow-narzedzia-run-008ab6c364c2 Created 
Certificate:
    Data:
        Version: 3 (0x2)
        Serial Number:
            54:22:81:91:70:3c:2b:cc:ef:15:c9:83:34:94:89:f7:1b:56:2b:ff
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: CN=Lab9 CA Maciek8848
        Validity
            Not Before: Dec  5 00:15:19 2026 GMT
            Not After : Jan  4 00:15:19 2027 GMT
        Subject: CN=localhost
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey
                Public-Key: (256 bit)
                pub:
                    04:eb:db:ea:ed:ab:19:79:fe:55:f0:2d:71:6c:a8:
                    4f:af:c2:1c:0f:26:20:6e:b2:31:97:f3:40:ce:74:
                    65:c6:89:87:4b:db:95:a7:2a:8b:7a:d9:91:2d:0f:
                    1f:77:6e:e3:2f:ed:f3:88:b2:e2:30:b6:3d:f6:80:
                    e1:92:67:7c:cb
                ASN1 OID: prime256v1
                NIST CURVE: P-256
        X509v3 extensions:
            X509v3 Subject Alternative Name: 
                DNS:localhost
            X509v3 Extended Key Usage: 
                TLS Web Server Authentication
            X509v3 Key Usage: critical
                Digital Signature
            X509v3 Basic Constraints: critical
                CA:FALSE
            X509v3 Subject Key Identifier: 
                08:F6:2D:03:D3:37:6B:87:D7:E8:E0:70:CD:91:C2:4D:49:11:46:A8
            X509v3 Authority Key Identifier: 
                F2:04:BB:37:50:12:73:65:D1:FE:27:3F:93:94:C0:40:60:D4:69:E3
    Signature Algorithm: ecdsa-with-SHA256
    Signature Value:
        30:45:02:20:42:9d:31:d8:8b:25:8f:19:54:fb:a4:d3:68:ac:
        97:57:4f:a6:da:f4:19:36:8d:c4:9e:f9:b2:c0:4f:c3:1c:6f:
        02:21:00:fe:82:18:67:f6:32:73:4b:d8:76:a5:f0:c5:d7:20:
        70:bc:14:a0:62:0a:82:8c:5e:39:1d:26:ac:2c:c7:70:c2
PS C:\Users\macze\Desktop\OchronaDanych\laby\Ochrona-danych-w-systemach-informatycznych\zebrowski_337644_lab09\pliki-dla-studentow> 


## Zadanie 2

apache
Listen 8443

<VirtualHost *:8443>
    ServerName localhost
    SSLEngine on
    SSLCertificateFile /pki/serwer.crt
    SSLCertificateKeyFile /pki/serwer.key
    SSLProtocol -all +TLSv1.2 +TLSv1.3
    CustomLog /proc/self/fd/1 tls
</VirtualHost>


docker compose exec web httpd -t
Syntax OK
docker compose restart web



docker compose exec web curl -sS -o /dev/null -w '%{http_code}\n' --cacert /pki/ca.crt https://localhost:8443/
200
(kod wyjścia: 0)

docker compose exec web curl -sS -o /dev/null -w '%{http_code}\n' https://localhost:8443/
curl: (60) SSL certificate OpenSSL verify result: unable to get local issuer certificate (20)
000
(kod wyjścia: 60)

docker compose exec web curl -sS -o /dev/null -w '%{http_code}\n' --cacert /pki/ca.crt https://127.0.0.1:8443/
curl: (60) SSL: no alternative certificate subject name matches target IPv4 address '127.0.0.1'
000
(kod wyjścia: 60)
```


docker compose exec web sh -c "openssl s_client -connect localhost:8443 -CAfile /pki/ca.crt -verify_hostname localhost -verify_return_error -brief </dev/null"
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN=localhost
Verification: OK
Verified peername: localhost
