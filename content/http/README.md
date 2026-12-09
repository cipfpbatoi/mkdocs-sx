---
icon: material/book-open-variant
description: Fonaments d'HTTP i desplegament progressiu d'Apache i IIS en AWS.
---

# Fonaments del servei HTTP

HTTP és el protocol que permet a un client sol·licitar recursos a un servidor web. En aquesta unitat estudiarem el protocol i construirem progressivament serveis amb Apache i IIS sobre la infraestructura d'AWS preparada en DNS.

## Itinerari de lectura

| Capítol | Què aprendràs |
| --- | --- |
| [1. HTTP i la web](fonaments/http-i-web.md) | Funcionament, aplicacions, missatges i característiques del protocol. |
| [2. Servidors virtuals](fonaments/servidors-virtuals.md) | Identificació de llocs per IP, port i nom; capçalera `Host`. |
| [3. Accés i execució de codi](fonaments/acces-i-codi.md) | Accés anònim, autenticació, autorització i codi client i servidor. |
| [4. HTTPS i diagnòstic](fonaments/https-i-diagnostic.md) | TLS, certificats, mòduls i comprovacions del servei. |

## Organització i metodologia

Després de l'explicació del professorat, segueix les activitats formatives sense qualificació i conserva les proves: cada pas amplia la configuració anterior. L'[activitat qualificable](qualificables/aa-q-5-2-1-servidor-web-apache.md) recull el treball individual i demana documentació i evidències pròpies.

| Activitat | Duració prevista | Continguts |
| --- | --- | --- |
| AF.5.1.x — Exposició de continguts teòrics | 2 h | C1, C2, C3, C4 i C5 |
| AF.5.2.x — Desplegament, configuració i prova del servei i dels clients HTTP en Linux i Windows | 2 h | C1, C2, C3 i C4 |
| AA-Q.5.2.1 — Activitat d'aula | 14 h | Instal·lació, configuració i comprovació del servidor web; documentació i evidències individuals |

Les dues hores d'AF.5.2.x són una introducció guiada; el desplegament complet, inclòs HTTPS, es consolida en les 14 hores de l'activitat avaluable.

## Escenari de treball

Reutilitza les màquines creades en DNS: el servidor Linux associat a `www.sublin.nomcognom.netsx.es` i el servidor Windows associat a `www.subwin.nomcognom.netsx.es`. Substitueix `nomcognom` pel nom assignat. Comprova els registres DNS i les IP públiques vigents. Instal·larem Apache en Linux i IIS en Windows. Els dos noms representen màquines diferents: per provar diversos llocs en cada servidor cal afegir noms DNS en la subzona corresponent que apunten a la IP pública d’aquell servidor. Cada màquina també pot actuar com a client de l’altra.

En AWS revisa els grups de seguretat: HTTP TCP/80 i HTTPS TCP/443 per als clients previstos, i SSH/RDP només des dels orígens d'administració autoritzats. Comprova també el tallafoc del sistema. No cal crear una instància nova.
