# 2. Servidors virtuals

Un servidor web pot allotjar diversos llocs virtuals. Apache selecciona el lloc segons l'adreça IP i el port de la connexió i, entre els llocs coincidents, segons el nom sol·licitat. En HTTP/1.1 aquest nom arriba en la capçalera `Host`; en HTTP/2 i HTTP/3 s'utilitza `:authority`. En HTTPS, el nom SNI de la negociació TLS ajuda a seleccionar el certificat abans de la petició HTTP.

Cada `VirtualHost` pot definir `ServerName`, `ServerAlias`, `DocumentRoot` i registres propis. Si cap nom coincideix, Apache utilitza el primer lloc configurat per a aquella IP i port. El DNS determina a quina IP arriba el client; no selecciona el directori del lloc.

Per discriminar dos llocs en una mateixa IP, crea dos noms DNS que hi apunten i configura dos `VirtualHost`. També pots provar la selecció sense canviar DNS amb `curl --resolve nom:80:IP` i comparar les respostes. Substitueix el nom i la IP pels de l'entorn.
