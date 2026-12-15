# 2. Servidors virtuals

Un servidor web pot allotjar diversos llocs virtuals. Apache selecciona el lloc segons l'adreça IP i el port de la connexió i, entre els llocs coincidents, segons el nom sol·licitat. En HTTP/1.1 este nom arriba en la capçalera `Host`; en HTTP/2 i HTTP/3 s'utilitza `:authority`. En HTTPS, el nom SNI de la negociació TLS ajuda a seleccionar el certificat abans de la petició HTTP.

Cada `VirtualHost` pot definir `ServerName`, `ServerAlias`, `DocumentRoot` i registres propis. Si cap nom coincideix, Apache utilitza el primer lloc configurat per a aquella IP i port. El DNS determina a quina IP arriba el client; no selecciona el directori del lloc.

## Un servidor, diversos llocs

Una instància EC2 té, en general, una única IP pública. En el nostre cas, la màquina Linux de la subzona `sublin.nomcognom.netsx.es` (`IP_SUBLIN`) ja executa BIND9 per a la unitat de DNS i, en esta unitat, instal·laràs Apache2 en ella. Una sola IP pot servir diversos llocs: el que cal és que el client indique el nom del lloc que vol i que Apache sàpiga associar eixe nom amb un directori.

Ací és on les dues unitats s'enllacen: perquè un nom arribe fins a la màquina, primer cal que DNS el resolga a `IP_SUBLIN`.

## El pas previ en DNS: diversos noms, la mateixa IP

En la zona `sublin.nomcognom.netsx.es` (fitxer `/etc/bind/forward.sublin.nomcognom.netsx.es`) ja hi ha els registres de la [píndola de subzona](../../dns/pindoles-formatives/configuracio-de-subzona-al-servei-dns-a-ubuntu-24.04.md). Per a la prova de llocs virtuals afegim noms propis que apunten a la mateixa IP:

```dns
@       IN A   IP_SUBLIN
prova1  IN A   IP_SUBLIN
prova2  IN A   IP_SUBLIN
```

`@` és l'arrel de la zona (`sublin.nomcognom.netsx.es`); `prova1` i `prova2` generen `prova1.sublin.nomcognom.netsx.es` i `prova2.sublin.nomcognom.netsx.es`. Després d'incrementar la sèrie del SOA i de recarregar BIND, comprova la resolució:

```bash
dig prova1.sublin.nomcognom.netsx.es A
dig prova2.sublin.nomcognom.netsx.es A
```

Els dos noms han de tornar `IP_SUBLIN`. Recorda: DNS tradueix nom → IP; no tria el lloc d'Apache. Substituïx `nomcognom` i `IP_SUBLIN` pels valors del teu entorn.

## La capçalera `Host`: qui decideix el lloc

Quan el navegador obri `http://prova1.sublin.nomcognom.netsx.es/`, després de resoldre la IP envia una petició que inclou el nom:

```http
GET / HTTP/1.1
Host: prova1.sublin.nomcognom.netsx.es
```

Apache llig la capçalera `Host` i la compara amb el `ServerName` (i amb els `ServerAlias`) de cada `VirtualHost` que escolta en aquela IP i port. La petició amb `Host: prova2...` arriba a la mateixa IP i al mateix port, però Apache servix un altre lloc. En HTTP/2 i HTTP/3 el nom viatja en el camp `:authority`; la funció és la mateixa.

En HTTPS, abans de la petició HTTP, el client indica el nom mitjançant SNI perquè el servidor seleccione el certificat correcte; esta part correspon al capítol 4.

## Tres maneres de distingir el destí

* **IP:** llocs associats a adreces diferents; requereix que el servidor dispose d'eixes adreces.
* **Port:** una mateixa IP escolta, per exemple, en 80 i 8080. Si no és el port habitual, el client l'ha d'indicar en la URL i cal permetre'l en la xarxa.
* **Nom:** diversos noms apunten a la mateixa IP i comparteixen port. És el cas que practicarem amb `ServerName`.

## Com configura Apache cada lloc

Cada lloc és un bloc `<VirtualHost>`. Un exemple mínim per a `prova1`:

```
<VirtualHost *:80>
    ServerName prova1.sublin.nomcognom.netsx.es
    ServerAlias www.prova1.sublin.nomcognom.netsx.es
    DocumentRoot /var/www/prova1/html
    ErrorLog ${APACHE_LOG_DIR}/prova1-error.log
    CustomLog ${APACHE_LOG_DIR}/prova1-access.log combined
</VirtualHost>
```

* `ServerName`: nom principal amb el qual s'identifica el lloc.
* `ServerAlias`: sinònims que responen igual (per exemple, amb `www.` davant).
* `DocumentRoot`: directori del qual es servixen els fitxers.

En Ubuntu, cada lloc viu en un fitxer `.conf` dins de `/etc/apache2/sites-available/`; `a2ensite` crea l'enllaç simbòlic en `sites-enabled/` i `a2dissite` l'elimina. Després de cada canvi, comprova la sintaxi amb `sudo apache2ctl configtest` i recarrega amb `sudo systemctl reload apache2`. El pas a pas amb totes les ordres està en la [píndola d'hosts virtuals](../pindoles-formatives/readme/ud04.01.05.-hosts-virtuals..md).

**El lloc per defecte.** Si el `Host` no coincideix amb cap `ServerName`/`ServerAlias` —o si entres directament a la IP—, Apache respon amb el primer vhost carregat per a aquella IP i port. En Ubuntu sol ser `000-default.conf`. Per això un nom «desconegut» o l'accés directe a la IP mostren el lloc per defecte.

## El filtrat de xarxa: el grup de seguretat

Que DNS resolga el nom no és suficient: perquè el client arribe a Apache, el camí ha d'estar obert. A AWS, el **grup de seguretat** de la instància ha de permetre l'entrada **TCP/80** per als clients previstos (i el tallafoc del sistema, `ufw`, si està actiu). Esta és la regla de seguretat que has posat a la màquina `sublin` per a este exercici.

De moment trebalem **només amb HTTP** (port 80). HTTPS (port 443) i els certificats vàlids es treballen al capítol 4 i en l'activitat guiada corresponent; encara no obres ni configures TLS.

## Recorregut d'una petició

```mermaid
flowchart TD
    C["Client: navegador o curl"] -->|"1. Consulta el nom"| DNS["BIND9 de IP_SUBLIN (zona sublin)"]
    DNS -->|"2. A: prova1 i prova2 apunten a IP_SUBLIN"| C
    C -->|"3. Obri TCP/80 (regla del SG)"| AP["Apache2 escolta en IP_SUBLIN:80"]
    AP -->|"4. Host: prova1.sublin..."| S1["Lloc de prova1: /var/www/prova1/html"]
    AP -->|"4. Host: prova2.sublin..."| S2["Lloc de prova2: /var/www/prova2/html"]
    AP -->|"4. cap nom coincideix"| S0["Lloc per defecte: 000-default"]
```

DNS i Apache fan la seua part per separat: DNS diu **on** està la màquina i el `Host` diu **quin lloc** d'eixa màquina.

## Prova-ho en el teu entorn

Des d'una màquina diferent del servidor (una altra instància, el teu equip amb connexió a Internet o dades mòbils), consulta els dos noms:

```bash
curl -I http://prova1.sublin.nomcognom.netsx.es/
curl -I http://prova2.sublin.nomcognom.netsx.es/
```

Els dos han de respondre `200` des de la mateixa IP, però amb contingut distint i amb una línia d'accés (log) pròpia de cada lloc.

Si vols provar la selecció d'Apache sense dependre del DNS públic, força la IP mantent el nom de la URL i del `Host`:

```bash
curl --resolve prova1.sublin.nomcognom.netsx.es:80:IP_SUBLIN http://prova1.sublin.nomcognom.netsx.es/
```

`--resolve` prova Apache (el `Host`), però no prova la resolució DNS pública: per a açò, repetix la consulta sense `--resolve` i comprova amb `dig`. `sudo apache2ctl -S` mostra els vhost carregats i ajuda a identificar el lloc per defecte.

## Comprova-ho

* Dos noms poden resoldre la mateixa IP i mostrar pàgines diferents? Per què?
* Què passa si el nom no coincideix amb cap lloc? Quin vhost respon i com te'n dones compte?
* Per què un `curl` a la IP no demostra que el vhost d'un nom estiga ben configurat?
* Si `prova1` no respon des de fora, en quina capa comproves primer: DNS, grup de seguretat o Apache?

**Consulta:** [Virtual Hosts d'Apache](https://httpd.apache.org/docs/2.4/vhosts/), [llocs basats en nom](https://httpd.apache.org/docs/2.4/vhosts/name-based.html), [exemples de configuració](https://httpd.apache.org/docs/2.4/vhosts/examples.html) i [detalls de la correspondència de noms](https://httpd.apache.org/docs/2.4/vhosts/details.html).