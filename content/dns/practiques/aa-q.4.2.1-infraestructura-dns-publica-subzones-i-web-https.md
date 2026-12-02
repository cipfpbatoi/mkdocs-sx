---
icon: material/paperclip
description: >-
  Única entrega qualificable: documentació d'una infraestructura DNS pública a
  AWS.
---

# 📎 AA-Q.4.2.1 - Infraestructura DNS pública, subzones i web HTTPS

> **Activitat d'aula qualificable única de DNS**
>
> **Tècnica d'avaluació:** activitat d'aula  
> **Instrument de qualificació:** rúbrica individual  
> **Resultat d'aprenentatge:** RA2 — Instal·la servicis de resolució de noms, descrivint les seues característiques i aplicacions.

## Objectiu

Documentar una infraestructura funcional a AWS formada per:

```
nomcognom.netsx.es
├── www.nomcognom.netsx.es       (Apache2 + Certbot)
├── sublin.nomcognom.netsx.es    (DNS Linux)
└── subwin.nomcognom.netsx.es    (DNS Windows)
```

Aquesta és l'**única entrega qualificable** de la secció de pràctiques DNS. Les instruccions de configuració estan en les píndoles formatives; ací s'indica **què** has de modificar i **què** has de demostrar, no les comandes de muntatge.

## Condicions

* El treball és **individual**. Les transferències de zona, que en el currículum es plantegen en grup, es fan entre les teues pròpies instàncies i es comproven amb `dig`.
* Cada evidència ha de mostrar el teu `nomcognom`, el nom de la màquina o la IP d'origen.
* **No lliures mai** contrasenyes, claus SSH (`.pem`, `.ppk`), claus privades de TLS ni credencials d'AWS. Tapa-les si apareixen en una captura.

## Esquema final de la infraestructura

El diagrama mostra una possible configuració final amb **tres instàncies EC2**. El DNS pare i el web comparteixen la primera instància; cada subzona té el seu propi servidor i la seua Elastic IP.

```mermaid
flowchart TB
    client["Client a Internet"]
    resolver["Resolutor DNS"]
    netsx["DNS autoritatiu de netsx.es<br/>Delegació i glue de nomcognom"]

    subgraph aws["☁️ AWS · instàncies EC2"]
        pare["🐧 Ubuntu Server 24.04 · IP_PARE<br/>BIND9: nomcognom.netsx.es<br/>Apache2 + Certbot: www.nomcognom.netsx.es"]
        linux["🐧 Ubuntu Server 24.04 · IP_SUBLIN<br/>BIND9: sublin.nomcognom.netsx.es<br/>dns1.sublin.nomcognom.netsx.es"]
        windows["🪟 Windows Server 2022 · IP_SUBWIN<br/>Windows DNS: subwin.nomcognom.netsx.es<br/>dns1.subwin.nomcognom.netsx.es"]
    end

    client -->|"1. Consulta DNS"| resolver
    resolver -->|"2. Consulta la jerarquia DNS"| netsx
    netsx -. "3. Referència: NS + glue del pare" .-> resolver
    resolver -->|"4. Consulta el DNS pare"| pare
    pare -. "5. Si és una subzona: NS + glue" .-> resolver
    resolver -->|"6a. Consulta sublin"| linux
    resolver -->|"6b. Consulta subwin"| windows
    client -->|"HTTPS · TCP/443 · www.nomcognom.netsx.es"| pare
```

Les fletxes numerades representen el flux simplificat de resolució, no connexions permanents entre servidors. El resolutor obté les referències de `netsx.es` i del DNS pare i després consulta directament el servidor autoritatiu corresponent. El professorat publica la delegació i el *glue* de `nomcognom.netsx.es` en `netsx.es`.

| Zona o servei | Nom | Destinació o delegació |
| --- | --- | --- |
| Zona pare | `nomcognom.netsx.es` | `dns1.nomcognom.netsx.es` → `IP_PARE` |
| Web principal | `www.nomcognom.netsx.es` | Registre A → `IP_PARE` |
| Subzona Linux | `sublin.nomcognom.netsx.es` | NS `dns1.sublin.nomcognom.netsx.es`; *glue* A → `IP_SUBLIN` |
| Subzona Windows | `subwin.nomcognom.netsx.es` | NS `dns1.subwin.nomcognom.netsx.es`; *glue* A → `IP_SUBWIN` |

Les tres Elastic IP són diferents. Els tres DNS han de permetre consultes per **UDP/53 i TCP/53**; el servidor principal també ha de permetre **TCP/80 i TCP/443** per al web i el certificat. Aplica aquestes regles tant als *Security Groups* com als tallafocs locals, si estan actius.

## Requisits funcionals

* La zona pare `nomcognom.netsx.es` és autoritativa i pública.
* `sublin.nomcognom.netsx.es` està delegada a un servidor BIND9 Linux amb NS i _glue_ correctes.
* `subwin.nomcognom.netsx.es` està delegada a un servidor Windows DNS amb NS i _glue_ correctes.
* Cada zona conté, com a mínim, registres **SOA, NS, A, TXT, MX i CNAME** (àlies).
* Els tres DNS responen consultes autoritatives per UDP/53 i TCP/53 i no ofereixen recursió pública.
* Les transferències de zona (AXFR) només s'autoritzen a **una IP concreta** de la teua infraestructura i es deneguen a qualsevol altre origen.
* `www.nomcognom.netsx.es` resol a l'Elastic IP del servidor web, mostra una web pròpia amb Apache2 i funciona per HTTPS amb un certificat vàlid de Let's Encrypt obtingut amb Certbot.
* Els _Security Groups_ i els tallafocs locals permeten només el trànsit necessari.

## Modificacions que has de realitzar

Les píndoles deixen les zones amb els registres bàsics i les transferències denegades. Per a aquesta activitat has de fer, a més, les modificacions següents. **Cada modificació ha d'aparéixer en el registre de modificacions (E04)** amb la màquina, el fitxer o l'eina, el canvi i la prova que el verifica.

### Instància pare (`IP_PARE`: BIND9 + Apache2)

| Núm. | Modificació | Què has de fer |
| --- | --- | --- |
| M01 | Xarxa i nom | Associa l'Elastic IP i dona a la màquina un nom identificable. |
| M02 | Opcions de BIND9 | Desactiva la recursió i denega les transferències de manera global. |
| M03 | Declaració de la zona pare | Declara `nomcognom.netsx.es` com a zona primària i **autoritza l'AXFR només a `IP_SUBLIN`**. |
| M04 | Registres de la zona pare | SOA, NS `dns1`, A de `dns1` i `www`, un TXT identificatiu, un **MX** que apunte a `mail.nomcognom.netsx.es` (amb el seu A) i un **CNAME** (per exemple `web` → `www`). |
| M05 | Delegació de subzones | NS i *glue* de `sublin` i `subwin` coherents amb les Elastic IP. Incrementa el **serial** del SOA en cada canvi. |
| M06 | Web | VirtualHost d'Apache2 per a `www.nomcognom.netsx.es` amb una pàgina pròpia que mostre el teu nom. |
| M07 | Certificat | Certificat de Let's Encrypt amb Certbot i redirecció de HTTP a HTTPS. |
| M08 | Filtratge | *Security Group* i tallafoc local: UDP/53, TCP/53, TCP/80, TCP/443 i SSH restringit. |

### Instància `sublin` (`IP_SUBLIN`: BIND9)

| Núm. | Modificació | Què has de fer |
| --- | --- | --- |
| M09 | Xarxa i opcions | Elastic IP pròpia; recursió desactivada i transferències denegades de manera global. |
| M10 | Declaració de la zona | Declara `sublin.nomcognom.netsx.es` com a primària i **autoritza l'AXFR només a `IP_PARE`**. |
| M11 | Registres de la zona | SOA, NS `dns1`, A de `dns1` i `www`, TXT, **MX** (amb el seu A) i **CNAME**. |
| M12 | Filtratge | *Security Group* i tallafoc local: UDP/53, TCP/53 i SSH restringit. |

### Instància `subwin` (`IP_SUBWIN`: Windows DNS)

| Núm. | Modificació | Què has de fer |
| --- | --- | --- |
| M13 | Xarxa i rol | Elastic IP pròpia i rol DNS instal·lat. |
| M14 | Zona i registres | Zona primària `subwin.nomcognom.netsx.es` amb SOA, NS `dns1`, A de `dns1` i `www`, TXT, **MX** (amb el seu A) i **CNAME**. |
| M15 | Seguretat del servei | Recursió desactivada (opcions avançades del servidor) i transferències de zona **permeses només a `IP_SUBLIN`** (pestanya *Zone Transfers*). |
| M16 | Filtratge | *Security Group* i Windows Firewall: UDP/53, TCP/53 i RDP restringit. |

!!! tip "Transferències entre instàncies d'AWS"

    Fes les proves d'AXFR contra l'**Elastic IP** del servidor. Si consultes per la IP privada dins de la VPC, l'origen que veu el servidor és la IP privada i és eixa la que has d'autoritzar. L'AXFR usa sempre **TCP/53**.

## Documentació a entregar

S'entrega **un únic PDF individual** amb les evidències **E01 a E14 en aquest ordre**. Cada evidència indica el seu número, què demostra, la màquina d'origen i la de destinació.

| Evidència | Contingut |
| --- | --- |
| **E01 — Diagrama** | Instàncies, Elastic IP, zones, NS, *glue* i flux de resolució. |
| **E02 — Taula de màquines** | IP públiques, noms DNS i funció de cada màquina. |
| **E03 — Escenari i conceptes** | Amb les teues paraules: per què aquesta infraestructura necessita un servei de resolució de noms; comparació breu entre fitxer `hosts`, DNS i un altre mecanisme (mDNS, LLMNR o NetBIOS); explicació de FQDN, zona, delegació, *glue*, SOA i serial aplicada als teus noms. |
| **E04 — Registre de modificacions** | Taula amb **M01 a M16**: màquina, fitxer o eina, canvi realitzat i evidència que el comprova. Afig-hi qualsevol modificació extra que hages necessitat. |
| **E05 — Configuració de les zones** | Fragments rellevants de les tres zones i de les opcions de BIND9, i captures de la configuració de Windows DNS. Sense claus ni credencials. |
| **E06 — Filtratge** | Captures dels *Security Groups* i dels tallafocs locals de les tres instàncies. |
| **E07 — Registres de cada zona** | Consultes directes a cada autoritatiu de SOA, NS, A, TXT, MX i CNAME, amb el flag `aa`. |
| **E08 — Transport i recursió** | Consulta per UDP i per TCP a cada autoritatiu; consulta d'un nom extern (per exemple `www.google.com`) que demostre que la recursió està denegada. |
| **E09 — Referència del pare** | Consulta sense recursió al pare d'un nom de `sublin` i de `subwin` que mostre la secció *AUTHORITY* (NS) i *ADDITIONAL* (*glue*). |
| **E10 — Resolució completa** | `dig +trace` de `www.sublin…` i `www.subwin…`, i resolució per un resolutor públic. |
| **E11 — Transferències de zona** | Des de la IP autoritzada: AXFR correcte de cada zona (pare i `subwin` des de `sublin`; `sublin` des del pare). Des del teu equip: AXFR denegat a les tres zones. Explica quina opció controla cada resultat. |
| **E12 — Web** | `www.nomcognom.netsx.es` per HTTP (redirecció) i per HTTPS amb la pàgina pròpia. |
| **E13 — Certificat** | Nom, emissor i vigència del certificat, i `certbot renew --dry-run` correcte. |
| **E14 — Incidències i conclusions** | Almenys una incidència real, la seua causa i com l'has resolta. |

!!! note "Nota"

    El criteri **e)** de l'RA2 (servei que emmagatzema respostes de servidors públics per als equips de la xarxa local) no s'avalua en aquesta activitat: tots els servidors són autoritatius i sense recursió.

## Rúbrica RA2

Cada ítem es qualifica amb tres nivells: **Assolit** (puntuació completa), **Parcial** (meitat) i **No assolit** (0).

| Criteri | Evidències | Assolit | Parcial | No assolit | Punts |
| --- | --- | --- | --- | --- | --- |
| **a, b, c)** Escenari, mecanismes i sistema jeràrquic | E03 | Justifica la necessitat del DNS en l'escenari, compara correctament tres mecanismes i explica FQDN, zona, delegació, *glue*, SOA i serial amb els seus noms. | Explicació correcta però incompleta (falta un mecanisme o algun concepte) o genèrica, sense aplicar-la als seus noms. | No hi ha explicació, és copiada o conté errors conceptuals greus. | 1 |
| **d)** Servei jeràrquic instal·lat | E01, E02, E05, E09 | Les tres zones funcionen; NS, *glue* i Elastic IP coincideixen i el pare retorna la referència correcta de les dues subzones. | Les zones funcionen però hi ha una incoherència (*glue* o NS erroni, serial sense actualitzar) o només una subzona està ben delegada. | La zona pare no és autoritativa o cap subzona està delegada correctament. | 2 |
| **f)** Registres de la zona: correu i àlies | E05, E07 | Les tres zones tenen SOA, NS, A, TXT, MX (amb el seu A) i CNAME correctes i comprovats. | Falten registres MX o CNAME en alguna zona, o el MX apunta a un nom sense A o a un CNAME. | No hi ha registres MX ni CNAME o no es comproven. | 1,5 |
| **g)** Transferències de zona | E05, E11 | L'AXFR funciona des de la IP autoritzada i es denega des de qualsevol altre origen a les tres zones, i explica l'opció que ho controla en BIND9 i en Windows. | Les transferències estan controlades en algunes zones però no en totes, o falta la prova permesa o la denegada, o l'explicació. | L'AXFR està obert a qualsevol origen o no hi ha proves. | 1,5 |
| **Seguretat** del servei | E06, E08 | Recursió denegada als tres DNS i filtratge mínim i coherent als *Security Groups* i tallafocs. | Recursió o filtratge correcte només en part de les instàncies, o ports oberts innecessàriament. | Recursió oberta o ports DNS/web no configurats. | 1 |
| **Web HTTPS** | E12, E13 | Pàgina pròpia per HTTPS amb certificat vàlid de Let's Encrypt, redirecció HTTP→HTTPS i renovació provada. | HTTPS funciona però falta la redirecció, la pàgina no és pròpia o no es prova la renovació. | No hi ha HTTPS o el certificat no és vàlid. | 1 |
| **h)** Comprovació del funcionament | E07–E10 | Proves UDP, TCP i `+trace` correctes de les tres zones, amb interpretació breu de cada resultat (flags, seccions, codi de resposta). | Proves completes sense interpretació o interpretació de només una part de les zones. | Proves absents, d'una altra infraestructura o sense relació amb el que es demana. | 1 |
| **Registre de modificacions i documentació** | E04, E14, conjunt | Registre complet M01–M16 lligat a evidències, incidència real explicada, dossier ordenat i sense credencials. | Registre incomplet o no lligat a evidències, o dossier desordenat. | Sense registre de modificacions o amb credencials exposades. | 1 |

**Total: 10 punts.** Una evidència que no indique número, origen, destinació i resultat no es considera vàlida fins que es complete.

[Guies formatives de DNS](../README.md)
