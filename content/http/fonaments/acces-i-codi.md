# 3. Accés i execució de codi

L'accés anònim permet consultar un recurs sense identificar-se. L'**autenticació** identifica l'usuari; l'**autorització** decideix si pot accedir a un recurs. Apache pot limitar directoris i fer autenticació Basic amb un fitxer de contrasenyes. Basic codifica les credencials, però no les xifra: usa'l amb HTTPS. Altres formes inclouen autenticació Digest, certificats de client i mecanismes gestionats per aplicacions o proveïdors d'identitat.

El codi **client**, com JavaScript, s'executa al navegador després de rebre la pàgina. El codi **servidor**, com PHP, s'executa al servidor i genera una resposta; el client no ha de rebre el codi font. Apache necessita un mòdul o un processador extern configurat per a executar-lo. Una pàgina HTML estàtica no executa codi de servidor.

Els mòduls amplien Apache: per exemple, `ssl` habilita TLS i `headers` permet gestionar capçaleres. Cal instal·lar o habilitar només allò necessari, comprovar la configuració i verificar el resultat.

## Autenticació Basic en la pràctica

El mecanisme Basic és un intercanvi en dos passos. La primera petició arriba sense credencials i el servidor respon `401` amb una capçalera `WWW-Authenticate` que indica el mètode i el `realm` (el nom que mostrarà el navegador):

```http
GET /privat/ HTTP/1.1
Host: prova1.sublin.nomcognom.netsx.es

HTTP/1.1 401 Unauthorized
WWW-Authenticate: Basic realm="Accés restringit"
```

El navegador (o `curl`) demana usuari i contrasenya i repetix la petició, ara amb la capçalera `Authorization` i el parell `usuari:contra` codificat en base64:

```http
GET /privat/ HTTP/1.1
Host: prova1.sublin.nomcognom.netsx.es
Authorization: Basic dXN1YXJpOmNvbnRyYQ==
```

El valor `dXN1YXJpOmNvbnRyYQ==` és el base64 de `usuari:contra`. Base64 és una codificació, no un xifrat: qui intercepte el trànsit pot recuperar la contrasenya igual de fàcil. Per això Basic s'ha d'usar sempre amb HTTPS ([capítol 4](https-i-diagnostic.md)).

Al servidor, les contrasenyes no s'emmagatzemen en clar sinó en un fitxer de contrasenyes que es crea amb l'eina `htpasswd` (paquet `apache2-utils` en Ubuntu), **fora del `DocumentRoot`** perquè ningú el puga descarregar per la web:

```bash
sudo htpasswd -c /etc/apache2/htpasswd nomusuari
```

El directori protegit es declara amb un bloc `<Directory>` i quatre directives (les que usa l'activitat AF.5.2.3):

```apache
<Directory "/var/www/prova1/privat">
    AuthType Basic
    AuthName "Accés restringit"
    AuthUserFile /etc/apache2/htpasswd
    Require valid-user
</Directory>
```

* `AuthType Basic`: el mecanisme d'autenticació.
* `AuthName`: el `realm` que mostra el navegador.
* `AuthUserFile`: el fitxer amb els usuaris i les seues contrasenyes (xifrades).
* `Require valid-user`: hi pot accedir qualsevol usuari del fitxer; `Require user nomusuari` limita a usuaris concrets.

Després de cada canvi, comprova la sintaxi amb `sudo apache2ctl configtest` i recarrega amb `sudo systemctl reload apache2`. Compte amb els tutorials antics que usen `Allow`, `Deny` i `Order`: eixes directives estan obsoletes en Apache 2.4; la forma actual és `Require`.

## Restringir per IP o xarxa

L'autenticació no és l'unic control: també es pot limitar l'accés segons l'origen. `Require` accepta adreces IP o noms d'equip, i es poden combinar requisits amb `<RequireAll>`, `<RequireAny>` i `<RequireNone>`:

```apache
<Directory "/var/www/prova1/admin">
    Require ip 192.0.2.0/24
</Directory>
```

Este bloc només permet l'accés dels hosts d'eixa xarxa. Canvia'l pel rang del teu entorn; `192.0.2.x` és una adreça de documentació.

## Exemples de decisions d'accés

Una portada pot ser pública i `/privat/` exigir usuari i contrasenya. Sense credencials o amb credencials invàlides, Basic sol respondre `401` i sol·licitar autenticació; una regla que denega l'accés pot retornar `403`. Protegir un enllaç en la pàgina no protegeix el recurs: la restricció ha d'aplicar-se al servidor.

El `401` significa «no sé qui ets, identifica-te»; el `403`, «sé qui ets (o no cal que ho sigues), però no pots passar». Comprovar un o altre amb `curl -I` t'indica en quin punt de la porta t'has quedat.

JavaScript pot canviar el text d'una pàgina després de descarregar-la. PHP, en canvi, genera la resposta abans d'enviar-la. Si el servidor entrega el fitxer PHP com a text en lloc d'executar-lo, pot exposar-ne el codi: comprova la configuració abans d'usar dades sensibles. El navegador mostra el resultat, no les instruccions PHP originals.

## Codi al client: JavaScript

El JavaScript arriba com a part de la resposta (dins de `<script>` o en un fitxer `.js`) i **el navegador l'executa**: pot modificar la pàgina, validar un formulari o consumir una API. Dues conseqüències:

* Qualsevol pot veure el codi: amb «View Source», amb les eines de desenvolupador o amb un simple `curl`. No poses mai secrets ni lògica que cal amagar en el codi client.
* No tots els clients l'executen: `curl` descarrega el document però no executa JavaScript. L'activitat [codi client, codi servidor i mòduls](../activitats-formatives/codi-client-servidor.md) (AF.5.2.4) ho demostra comparant el text visible amb el codi font.

## Codi al servidor: PHP

Un fitxer `.php` no s'envia tal qual: Apache el passa al processador PHP, que executa les instruccions i genera una resposta HTML. En Ubuntu, l'activitat instal·la el paquet `php` i el mòdul `libapache2-mod-php`, que integra PHP en Apache:

```mermaid
flowchart LR
    C["Client (navegador)"] -->|"GET /servidor.php"| A["Apache2"]
    A -->|"li passa el fitxer .php"| P["Mòdul PHP"]
    P -->|"HTML generat"| A
    A -->|"resposta HTTP"| C
```

El client només rep l'HTML generat; el codi font PHP no ix mai del servidor. Si el mòdul no està habilitat, Apache pot entregar el fitxer com a text plan: el navegador mostrarà el codi literal amb `<?php … ?>`. Per això l'activitat avisa: si veus codi PHP, no continues publicant scripts fins a revisar la configuració del processador. I no inclogues secrets en estos fitxers.

## Mòduls d'Apache

Els mòduls afegeixen funcionalitat sense reescriure Apache: `ssl` per a TLS (capítol [4](https-i-diagnostic.md)), `headers` per a afegir o modificar capçaleres, el mòdul PHP per a executar scripts. El cicle en Ubuntu és sempre el mateix:

```bash
sudo a2enmod headers
sudo apache2ctl configtest
sudo systemctl reload apache2
sudo apache2ctl -M | grep headers
```

`a2enmod` habilita un mòdul, `a2dismod` l'inhabilita i `apache2ctl -M` llista els habilitats. En l'exemple de `headers`: dins del `VirtualHost`, afegeix `Header set X-Practica "apache"` i verifica amb `curl -I http://NOM/` que la capçalera apareix en la resposta.

Compte amb la diferència: `apt install` porta fitxers nous al sistema; `a2enmod` habilita un mòdul que el paquet ja ha instal·lat (Ubuntu els té a `/etc/apache2/mods-available/`).

**Comprova-ho:** quin component comprova la contrasenya? En quin equip s'executa JavaScript? Per què Basic necessita TLS? Per què el fitxer de contrasenyes ha d'estar fora del `DocumentRoot`? Què veuria el navegador si el mòdul PHP no està habilitat?

**Consulta:** [Authentication and Authorization (how-to d'Apache)](https://httpd.apache.org/docs/2.4/howto/auth.html), [Access Control (how-to d'Apache)](https://httpd.apache.org/docs/2.4/howto/access.html).