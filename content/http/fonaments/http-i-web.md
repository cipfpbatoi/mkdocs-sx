# 1. HTTP i la web

HTTP (Hypertext Transfer Protocol) és un protocol de la capa d'aplicació basat en peticions i respostes. Un navegador, `curl` o una aplicació client demana un recurs identificat per una URL; el servidor respon amb un codi d'estat, capçaleres i, quan correspon, un cos. S'utilitza per servir pàgines, imatges, descàrregues i API.

Una URL com `https://www.example.com/docs/index.html` indica l'esquema, el nom del servidor i el camí. DNS resol el nom a una IP; després el client es connecta al servidor web. HTTP sol usar el port 80 i HTTPS el 443. HTTP/1.1 i HTTP/2 utilitzen habitualment TCP; HTTP/3 utilitza QUIC sobre UDP.

```http
GET /index.html HTTP/1.1
Host: www.example.com
```

La resposta pot ser `200 OK`, `301` o `302` per a una redirecció, `401` si cal autenticació, `403` si l'accés està prohibit, `404` si no es troba el recurs o `500` si hi ha un error del servidor. `GET` recupera recursos i `POST` envia dades per a processar-les. Les capçaleres aporten metadades com el tipus de contingut o les credencials.

HTTP és **sense estat**: cada petició s'interpreta per si mateixa. Una aplicació pot mantindre una sessió amb galetes o altres mecanismes. Les connexions poden reutilitzar-se per a diverses peticions; això no canvia la naturalesa sense estat del protocol. HTTP sense TLS no protegeix la confidencialitat ni la integritat del trànsit.

## Anatomia d'una resposta

Una resposta com `HTTP/1.1 200 OK` pot incloure `Content-Type: text/html; charset=utf-8` i un cos amb HTML. El navegador pot fer peticions addicionals per a imatges, fulls d'estil i scripts. `curl -i http://www.example.com/` mostra l'estat i les capçaleres junt amb el cos; `curl -I` demana només les capçaleres mitjançant `HEAD`.

## De la URL a la pàgina

1. El client consulta DNS per resoldre el nom a una IP.
2. Estableix la connexió amb la IP i el port. En HTTPS negocia TLS i verifica el certificat abans d'enviar HTTP.
3. Envia el mètode, el camí i el nom del lloc. Apache selecciona el lloc i retorna la resposta.
4. El navegador interpreta el contingut i, si cal, sol·licita altres recursos.

Un error DNS impedeix trobar la IP; un `404` indica que un servidor HTTP ha respost, però no ha trobat el recurs. Una resposta `200` tampoc garanteix que siga el lloc virtual esperat: cal llegir el contingut.

**Comprova-ho:** quina diferència hi ha entre DNS i HTTP? Per què una resposta 404 demostra més connectivitat que un temps d'espera?
