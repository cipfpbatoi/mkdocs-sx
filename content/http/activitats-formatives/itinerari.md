---
icon: material/hammer-wrench
---
# Activitats formatives: desplegament progressiu

Aquestes activitats són **sense qualificació**. Després de cada explicació, aplica el pas a les instàncies Linux i Windows existents d’AWS, amb Apache i IIS respectivament, i comprova els serveis des dels dos sistemes. Anota configuració, resultats i incidències per preparar l'entrega individual. Les dues hores guiades d'AF.5.2.x introdueixen C1–C4; completa la resta durant l'activitat d'aula.

Reutilitza també Windows Server per a instal·lar i configurar IIS en la subzona Windows. Les proves dels dos serveis formen part de la mateixa activitat qualificable. Les guies originals detallades d’Apache i IIS estan disponibles en **Guies originals d’Apache i IIS**. Els enunciats anteriors es conserven com a material de consulta; l’única entrega qualificable és AA-Q.5.2.1. Les guies originals poden incloure noms i configuracions d’exemple anteriors: adapta-les a les màquines existents.

## AF.5.1.x — Fonaments (2 h)

Explicació i preguntes sobre C1 servidors virtuals i `Host`; C2 identificació del lloc; C3 accés anònim i autenticat; C4 scripts de servidor i client; C5 connexions segures. Relaciona cada concepte amb els [fonaments](../README.md).

## AF.5.2.1 — Preparació i instal·lació

[Guia detallada: instal·lació d’Apache](../pindoles-formatives/readme/ud04.01.01.-instal-lacio-del-servei..md) i [fitxers de configuració](../pindoles-formatives/readme/ud04.01.02.-fitxers-de-configuracio..md).

Comprova els noms i IP de les màquines existents, els ports 80/443 en AWS i el tallafoc. Accedeix per SSH al Linux. Instal·la Apache amb `sudo apt update` i `sudo apt install apache2`; comprova `systemctl status apache2` i consulta el lloc per HTTP des dels dos sistemes. Revisa `apache2ctl configtest`, `apache2ctl -S` i els fitxers de `/etc/apache2/sites-available/`. No substituïsques els registres DNS de Windows per la IP de Linux.

## AF.5.2.2 — Llocs virtuals i identificació

Guies detallades: [lloc per defecte](../pindoles-formatives/readme/ud04.01.03.-virtualhost-per-defecte-000-default.conf.md), [directoris virtuals](../pindoles-formatives/readme/ud04.01.04.-directoris-virtuals..md) i [hosts virtuals](../pindoles-formatives/readme/ud04.01.05.-hosts-virtuals..md).

Utilitza `www.sublin.nomcognom.netsx.es` per a un lloc i crea un segon nom, per exemple `prova2.sublin.nomcognom.netsx.es`, apuntant tots dos a la IP pública del servidor Linux. Crea dos directoris amb pàgines identificables i dos fitxers `VirtualHost` a `sites-available`, amb `ServerName` i `DocumentRoot` propis. Habilita'ls amb `a2ensite`, comprova la sintaxi i recarrega Apache. Consulta els dos noms des de Linux i Windows. Compara `curl --resolve nom:80:IP http://nom/` per a cadascun i explica com canvia la resposta segons `Host`. Revisa també el lloc per defecte amb `apache2ctl -S`.

## AF.5.2.3 — Accés anònim i autenticat

[Guia detallada: control d’accés i autenticació](../pindoles-formatives/readme/ud04.01.06.-control-dacces-autenticacio-i-autoritzacio..md).

Mantín una pàgina pública i crea un directori protegit en un lloc. Instal·la `apache2-utils`, crea un fitxer de contrasenyes fora de `DocumentRoot` amb `htpasswd` i configura `AuthType Basic`, `AuthName`, `AuthUserFile` i `Require valid-user` en un bloc `Directory`. Comprova sintaxi i recarrega. Verifica accés sense credencials, amb credencials incorrectes i correctes. Fes les proves de credencials després d'habilitar HTTPS; no inclogues contrasenyes en les evidències.

## AF.5.2.4 — Codi client, codi servidor i mòduls

Segueix la [guia pas a pas de codi client, servidor i mòduls](codi-client-servidor.md). Crea una pàgina amb JavaScript que modifique un text al navegador. Configura PHP a Apache mitjançant els paquets compatibles amb Ubuntu de la instància, comprova el mòdul o processador utilitzat i crea un script senzill que mostre un text generat al servidor. Compara el codi font rebut pel navegador amb els fitxers originals. No publiques pàgines de diagnòstic detallat com `phpinfo()` en producció. Habilita un mòdul addicional, per exemple `headers` amb `sudo a2enmod headers`, configura una capçalera de prova, verifica-la amb `curl -I` i documenta el canvi.

## AF.5.2.5 — HTTPS

[Guia de certificats autosignats per a laboratori](../pindoles-formatives/readme/af.5.2.7-https-certificats-auto-signats.md).

Segueix la guia [Web HTTPS amb Apache2 i Certbot](../../dns/pindoles-formatives/web-https-amb-apache2-i-certbot.md) adaptant-la als noms que apunten a Apache. Si la validació pública no és possible, consulta el professorat abans d'usar un certificat autosignat de laboratori i documenta la manca de confiança. Comprova nom, emissor, vigència, cadena i accés HTTPS des dels clients; comprova també el directori protegit. Justifica qualsevol redirecció d'HTTP a HTTPS i comprova la renovació del certificat quan siga aplicable.

## AF.5.2.6 — IIS en la màquina Windows

Segueix l'[activitat guiada d’IIS](iis-a-windows.md) en paral·lel amb els passos anteriors: instal·lació, llocs i bindings, accés, codi i HTTPS. Conserva les evidències de tots dos servidors per a l'activitat qualificable.
