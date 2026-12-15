# 1. HTTP i la web

HTTP (Hypertext Transfer Protocol) és un protocol de la capa d'aplicació basat en peticions i respostes. Un navegador, `curl` o una aplicació client demana un recurs identificat per una URL; el servidor respon amb un codi d'estat, capçaleres i, quan correspon, un cos. S'utilitza per servir pàgines, imatges, descàrregues i API.

Una URL com `https://www.example.com/docs/index.html` indica l'esquema, el nom del servidor i el camí. DNS resol el nom a una IP; després el client es connecta al servidor web. HTTP sol usar el port 80 i HTTPS el 443. HTTP/1.1 i HTTP/2 utilitzen habitualment TCP; HTTP/3 utilitza QUIC sobre UDP.

La resposta pot ser `200 OK`, `301` o `302` per a una redirecció, `401` si cal autenticació, `403` si l'accés està prohibit, `404` si no es troba el recurs o `500` si hi ha un error del servidor. `GET` recupera recursos i `POST` envia dades per a processar-les. Les capçaleres aporten metadades com el tipus de contingut o les credencials.

HTTP és **sense estat**: cada petició s'interpreta per si mateixa. Una aplicació pot mantindre una sessió amb galetes o altres mecanismes. Les connexions poden reutilitzar-se per a diverses peticions; això no canvia la naturalesa sense estat del protocol. HTTP sense TLS no protegeix la confidencialitat ni la integritat del trànsit.

## Anatomia d'una petició

La part essencial d'una petició és la línia de petició: el mètode, el camí del recurs i la versió del protocol:

```http
GET /index.html HTTP/1.1
Host: www.example.com
```

La capçalera `Host` és **obligatòria** en HTTP/1.1: indica el nom de domini que el client sol·licita. Si falta, el servidor ha de respondre `400 Bad Request`. I és també el que permet a Apache triar quin [host virtual](servidors-virtuals.md) respondrà (capítol 2).

Una petició pot incloure capçaleres addicionals: `User-Agent` (identifica el programa client), `Accept` (tipus de contingut que el client accepta), `Cookie` (dades de sessió). Una petició amb cos (com `POST`) afegeix `Content-Type` i `Content-Length` per a descriure les dades que envia.

## Anatomia d'una resposta

Una resposta com `HTTP/1.1 200 OK` pot incloure `Content-Type: text/html; charset=utf-8` i un cos amb HTML. El navegador pot fer peticions addicionals per a imatges, fulls d'estil i scripts. `curl -i http://www.example.com/` mostra l'estat i les capçaleres junt amb el cos; `curl -I` demana només les capçaleres mitjançant `HEAD`.

Una resposta completa té tres parts: la línia d'estat (versió, codi i text explicatiu), les capçaleres i, opcionalment, el cos:

```http
HTTP/1.1 200 OK
Content-Type: text/html; charset=utf-8

<html>
  <head><title>Prova</title></head>
  <body><h1>Hola</h1></body>
</html>
```

El que mana és el codi de tres xifres; el text que l'acompanya (`OK`) és informatiu i el client no s'hi ha de basar.

## Mètodes

El mètode indica què li demana el client al servidor. Els més habituals:

| Mètode | Per a què servix |
| --- | --- |
| `GET` | Recuperar un recurs: una pàgina, una imatge, un fitxer. |
| `HEAD` | Igual que `GET`, però la resposta no té cos: només estat i capçaleres. `curl -I` l'usa. |
| `POST` | Enviar dades al servidor per a processar-les: formularis, API. |

`GET` i `HEAD` són mètodes **segurs**: només consulten el recurs, no el modifyen. RFC 9110 definix altres mètodes (`PUT`, `DELETE`, `OPTIONS`, …).

## Codis d'estat

Els codis s'agrupen en cinc classes:

| Classe | Significat | Exemples |
| --- | --- | --- |
| 1xx | Informacional | — |
| 2xx | Èxit | `200 OK` |
| 3xx | Redirecció | `301`, `302`, amb la nova URL en `Location` |
| 4xx | Error del client | `400`, `401`, `403`, `404` |
| 5xx | Error del servidor | `500`, `503` |

Un `4xx` assenyala que el problema està en qui demana: una ruta que no existix, credencials que falten o no valen. Un `5xx` assenyala que el servidor no ha pogut completar una petició que, en principi, era vàlida. Distinguir les dues famílies és el primer pas del diagnòstic ([capítol 4](https-i-diagnostic.md)).

## Capçaleres

Algunes capçaleres que trobaràs sovint:

* `Content-Type`: el tipus del cos (`text/html`, `application/json`, …) i la seua codificació de caràcters.
* `Content-Length`: la mida del cos en bytes.
* `Host`: el nom de domini sol·licitat.
* `User-Agent`: el programa client que fa la petició.
* `Location`: la nova URL en una redirecció.
* `Set-Cookie` i `Cookie`: guarden i retornen dades de sessió.
* `Authorization`: credencials en l'accés autenticat ([capítol 3](acces-i-codi.md)).

## Sense estat i sessions

HTTP és sense estat: el servidor no recorda peticions anteriors i cada petició s'interpreta per si mateixa. Quan una aplicació necessita continuïtat —un inici de sessió, unes compres— usa **galetes**: el servidor envia una capçalera `Set-Cookie` en la resposta i el client la torna amb `Cookie` en cada petició següent. Reutilitzar la connexió TCP per a diverses peticions (connexió persistent) és una optimització que no canvia açò: el protocol continua sent sense estat.

## Versions del protocol

* **HTTP/1.1**: missatges de text i connexions persistents per defecte. És la versió que més veuràs en els diagnòstics.
* **HTTP/2**: format binari; permet diverses peticions i respostes en парал·lel sobre la mateixa connexió.
* **HTTP/3**: usa QUIC sobre UDP en lloc de TCP.

La semàntica —mètodes, codis d'estat, capçaleres— és la mateixa en les tres versions; el que canvia és la sintaxi en la xarxa. En `curl -v`, la versió realment utilitzada apareix en la línia d'estat de la resposta.

## De la URL a la pàgina

1. El client consulta DNS per a resoldre el nom a una IP.
2. Estableix la connexió amb la IP i el port. En HTTPS negocia TLS i verifica el certificat abans d'enviar HTTP.
3. Envia el mètode, el camí i el nom del lloc. Apache selecciona el lloc i retorna la resposta.
4. El navegador interpreta el contingut i, si cal, sol·licita altres recursos.

Un error DNS impedeix trobar la IP; un `404` indica que un servidor HTTP ha respost, però no ha trobat el recurs. Una resposta `200` tampoc garanteix que siga el lloc virtual esperat: cal llegir el contingut.

**Comprova-ho:** quina diferència hi ha entre DNS i HTTP? Per què una resposta 404 demostra més connectivitat que un temps d'espera? Per què `Host` és obligatòria en HTTP/1.1? Quina diferència hi ha entre `GET` i `HEAD`?

**Consulta:** [HTTP Semantics (RFC 9110)](https://www.rfc-editor.org/rfc/rfc9110), [HTTP/1.1 (RFC 9112)](https://www.rfc-editor.org/rfc/rfc9112).