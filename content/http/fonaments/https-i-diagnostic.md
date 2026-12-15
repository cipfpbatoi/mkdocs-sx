# 4. HTTPS i diagnòstic

HTTPS combina HTTP amb TLS. El certificat vincula un nom de domini amb una clau pública; el client verifica el nom, la vigència i la cadena de confiança. TLS protegeix les dades en trànsit, però no substitueix els permisos ni l'actualització del servidor. Un certificat autosignat és útil en laboratori, però el navegador no el considera fiable per defecte. Un certificat de Let's Encrypt requereix validar el control del domini i renovar-se.

Comprova la sintaxi amb `sudo apache2ctl configtest`, els llocs amb `sudo apache2ctl -S` i els mòduls amb `sudo apache2ctl -M`. Usa `curl -i` per a observar estat i capçaleres i `curl -v` per a diagnosticar la connexió. Per a TLS, comprova el nom, emissor i dates del certificat al navegador o amb `openssl s_client`. No interpretes una prova amb `curl -k` com una verificació de confiança: només servix per a diagnosticar un certificat no confiat.

Si falla l'accés, separa les comprovacions: resolució DNS, IP, grup de seguretat d'AWS, tallafoc, servei i ports, selecció del lloc i registres d'Apache. Una prova local no demostra l'accés extern.

## Què afegeix TLS a HTTP

HTTP sense TLS viatja en text plan: qui passe per enmig pot llegir el que s'envia o modificar-lo abans d'arribar. TLS afegeix tres coses:

* **Confidencialitat**: el trànsit viatja xifrat; tercers no el poden llegir.
* **Integritat**: les modificacions en el camí es detecten.
* **Autenticació**: el certificat li prova al client que està parlant amb el servidor legítim d'eixe nom.

L'ordre importa: TLS es negocia **abans** de cap HTTP. Només quan el certificat està verificat, el navegador envia la petició, ja xifrada. HTTPS usa el port 443 per defecte.

## Els passos de la negociació TLS

```mermaid
sequenceDiagram
    participant N as Navegador
    participant S as Apache2
    N->>S: ClientHello amb SNI i el nom
    S->>N: ServerHello i certificat
    N->>N: verifica nom, vigència i cadena
    N->>S: intercanvi de claus
    N->>S: petició HTTP xifrada
    S->>N: resposta HTTP xifrada
```

En el `ClientHello`, el client inclou el **SNI** (Server Name Indication): el nom que sol·licita. Així és com un servidor amb diversos noms i certificats —com `prova1` i `prova2` del [capítol 2](servidors-virtuals.md)— sap quin certificat presentar. Sense SNI, el servidor presentaria el de per defecte.

Este és un resum simplificat: els detalls criptogràfics (intercanvi de claus, ciphers) queden fora d'esta unitat, però la idea és que, al final, client i servidor tenen una clau que només eixos dos coneixen.

## Què vincula el certificat

Un certificat (format X.509) conté, entre altres coses:

* El **nom o noms** del lloc: el de la URL ha d'aparéixer en el certificat.
* L'**emissor**: l'autoritat de certificació que l'ha signat.
* El **període de vigència**: data d'inici i de fi.
* La **clau pública** i la **signatura** de l'autoritat.

El navegador verifica tres coses: que el nom de la URL coincidisca amb un dels noms del certificat, que les dates siguen actuals i que la cadena de signatures arribe a una autoritat arrel de confiança. Recorda: un certificat per a `www.nomcognom.netsx.es` no cobreix `nomcognom.netsx.es`; cada nom que uses necessita el seu. El desenvolupament complet del procés ACME està en el [capítol De netsx.es a HTTPS](../../dns/fonaments/netsx-es-i-https.md).

Els **certificats autosignats** estan signats pel mateix servidor que els presenta: no hi ha cap autoritat externa i el navegador no els confia per defecte. Són útils en laboratori per a comprendre el mecanisme sense un domini públic, però la manca de confiança s'ha de documentar (activitat AF.5.2.5).

**Let's Encrypt** és una autoritat de certificació lliure. Emit certificats mitjançant el protocol **ACME**, que automatitza tant l'emissió com la renovació amb un client com Certbot. Per a eindre, requereix validar el control del domini mitjançant un repte: HTTP-01 (publicar un fitxer en el port 80) o DNS-01 (afegir un registre TXT). Ací ens centrem en la part d'Apache.

## Emissió amb Certbot

El pas a pas complet està en la guia [Web HTTPS amb Apache2 i Certbot](../../dns/pindoles-formatives/web-https-amb-apache2-i-certbot.md). L'essencial en Ubuntu:

```bash
sudo apt update
sudo apt install certbot python3-certbot-apache
sudo certbot --apache -d NOM
```

Substituïx `NOM` pel nom que apunta a Apache (per exemple, `www.sublin.nomcognom.netsx.es`). Si uses diversos noms, pots demanar-los amb `-d` repetits, sempre que cadascun resolga i responga. Certbot modifica la configuració d'Apache i habilita el mòdul `ssl`; revisa sempre el resultat.

Abans de demanar, has de tindre:

* El nom ha de resoldre públicament a la IP del servidor: `dig NOM A`.
* El grup de seguretat i el tallafoc han de permetre **80/TCP** (repte HTTP-01) i **443/TCP** (HTTPS).
* El repte ha de ser accessible des de la infraestructura de Let's Encrypt: no has de limitar el port 80 a IPs concretos.

Els certificats de Let's Encrypt són de vigència curta (uns 90 dies), per la qual cosa la renovació ha d'automatitzar-se. A més del planificador que instal·la el paquet, pots comprovar:

```bash
sudo certbot certificates
systemctl list-timers --all | grep -i certbot
```

El repte HTTP-01 de Let's Encrypt necessita que el nom siga públic i que el port 80 arribe al servidor correcte. La renovació s'ha de comprovar segons el mecanisme instal·lat, per exemple amb `sudo certbot renew --dry-run`; una simulació satisfactòria no és una renovació real.

Si configures una redirecció d'HTTP a HTTPS, justifiqui-la (activitat AF.5.2.5). El port 80 l'has de deixar obert igualment: el repte HTTP-01 sempre arriba ací. La clau privada roman al servidor: no l'exportes ni l'entregues. Per a assajos repetits, Let's Encrypt té un [entorn de proves](https://letsencrypt.org/docs/staging-environment/) que emet certificats que el navegador no confia.

## Comprovació pas a pas

1. Consulta el nom amb `nslookup` i comprova que apunta a la IP pública prevista.
2. Revisa `sudo systemctl status apache2` i `sudo ss -ltnp`; confirma els ports escoltats.
3. Comprova grups de seguretat d'AWS i tallafoc del sistema des de l'origen que fa la prova.
4. Compara `curl -i http://NOM/` i `curl -v https://NOM/`; revisa el certificat i els registres si la resposta no és l'esperada.

Cada capa demostra una cosa diferent:

| Capa | Eina | Què demostra |
| --- | --- | --- |
| DNS | `dig NOM A` | El nom resol a la IP prevista. |
| Xarxa | Grup de seguretat, `ufw`, prova des de fora | El camí pels ports 80/443 està obert. |
| Servei | `systemctl status`, `ss -ltnp` | Apache està en marxa i escolta. |
| Lloc | `apache2ctl -S`, `curl --resolve` | Respon el host virtual correcte. |
| HTTP | `curl -i` | Estat i capçaleres. |
| TLS | `openssl s_client -connect NOM:443 -servername NOM` | Certificat: nom, emissor i dates. |
| Registres | `/var/log/apache2/` | Què ha guardat el servidor de la petició. |

En `openssl s_client`, el paràmetre `-servername NOM` importa: sense ell, un servidor amb diversos noms pot presentar el certificat per defecte i estaries diagnosticant una cosa incorrecta. I recorda: una prova amb `curl -k` omet la verificació de confiança; servix per a diagnosticar, no per a demostrar que el certificat és vàlid.

**Comprova-ho:** què verifica el navegador en un certificat? Per què `curl -k` no demostra confiança? Què t'indica `openssl s_client -servername NOM`? Què passa si entres en un nom el certificat del qual només cobreix la versió amb `www.`?

**Consulta:** [Apache mod_ssl](https://httpd.apache.org/docs/2.4/mod/mod_ssl.html), [tipus de reptes de Let's Encrypt](https://letsencrypt.org/docs/challenge-types/), [guia de Certbot](https://eff-certbot.readthedocs.io/en/stable/using.html), [entorn de proves de Let's Encrypt](https://letsencrypt.org/docs/staging-environment/).