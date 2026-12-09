# 2. Servidors virtuals

Un servidor web pot allotjar diversos llocs virtuals. Apache selecciona el lloc segons l'adreça IP i el port de la connexió i, entre els llocs coincidents, segons el nom sol·licitat. En HTTP/1.1 aquest nom arriba en la capçalera `Host`; en HTTP/2 i HTTP/3 s'utilitza `:authority`. En HTTPS, el nom SNI de la negociació TLS ajuda a seleccionar el certificat abans de la petició HTTP.

Cada `VirtualHost` pot definir `ServerName`, `ServerAlias`, `DocumentRoot` i registres propis. Si cap nom coincideix, Apache utilitza el primer lloc configurat per a aquella IP i port. El DNS determina a quina IP arriba el client; no selecciona el directori del lloc.

Per discriminar dos llocs en una mateixa IP, crea dos noms DNS que hi apunten i configura dos `VirtualHost`. També pots provar la selecció sense canviar DNS amb `curl --resolve nom:80:IP` i comparar les respostes. Substitueix el nom i la IP pels de l'entorn.

## Tres maneres de distingir el destí

* **IP:** llocs associats a adreces diferents; requereix que el servidor dispose d'aquestes adreces.
* **Port:** una mateixa IP escolta, per exemple, en 80 i 8080. Si no és el port habitual, el client l'ha d'indicar en la URL i cal permetre'l en la xarxa.
* **Nom:** diversos noms apunten a la mateixa IP i comparteixen port. És el cas que practicarem amb `ServerName`.

Amb `curl --resolve lloc.sublin.nomcognom.netsx.es:80:IP_PUBLICA http://lloc.sublin.nomcognom.netsx.es/` es força la IP mantenint el nom de la URL i `Host`. Açò prova Apache, però no la resolució DNS pública. Per provar DNS, repeteix sense `--resolve`. `apache2ctl -S` mostra els llocs carregats i ajuda a identificar el lloc per defecte.

**Comprova-ho:** dos noms poden resoldre la mateixa IP i mostrar pàgines diferents? Què passa si el nom no coincideix amb cap lloc?
