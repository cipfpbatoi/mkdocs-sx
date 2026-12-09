---
icon: material/clipboard-check
---
# AA-Q.5.2.1 — Instal·lació i configuració d'un servidor web Apache

**Activitat d'aula · 14 hores · individual**  
**Tècnica i instrument d'avaluació:** activitats d'aula. **Instrument de qualificació:** rúbrica.

**RA5.** Gestiona servidors web identificant requeriments d'utilització i aplicant criteris de configuració.

## Enunciat

A partir de les activitats formatives, instal·la, configura i comprova Apache en la màquina Linux existent d'AWS. Utilitza també la màquina Windows existent com a client. Els noms `www.sublin.nomcognom.netsx.es` i `www.subwin.nomcognom.netsx.es` corresponen a màquines diferents. Afig sota la subzona Linux els noms necessaris per als llocs virtuals, sense alterar el destí del nom de Windows.

1. Explica HTTP, HTTPS, DNS i el recorregut d'una petició. Instal·la Apache i verifica servei, ports i accés extern.
2. Publica almenys dos llocs virtuals amb noms i continguts diferenciats en la mateixa IP. Demostra com Apache tria el lloc amb `Host` i descriu el paper de la IP i el port.
3. Mantín un recurs públic i protegeix un directori amb autenticació. Prova sense credencials, amb credencials incorrectes i correctes sobre HTTPS.
4. Demostra un script client i un script servidor, explica on s'executen i quina resposta rep el navegador.
5. Habilita i configura un mòdul d'Apache, explica'n la funció i verifica'n l'efecte.
6. Configura HTTPS, comprova certificat i connexió des de Linux i Windows i justifica la confiança i la renovació. Documenta els controls d'accés de xarxa i del servidor.

## Entrega individual

Lliura una memòria amb esquema de màquines i noms, configuració pertinent, decisions de seguretat, registre de canvis i incidències, i captures o eixides identificades amb nom, origen i resultat. Inclou `apache2ctl -S`, comprovació de sintaxi, proves dels dos llocs i de `Host`, els tres resultats d'accés, els dos scripts, el mòdul i la verificació TLS. Mostra proves des dels dos sistemes i una prova externa. Oculta contrasenyes i claus privades; utilitza noms i IP de documentació quan compartisques la memòria fora de l'aula.

## Rúbrica

Cada criteri es valora de 0 a 4: **4** complet, correcte i justificat amb evidències; **3** correcte amb alguna omissió menor; **2** parcial o amb evidències insuficients; **1** intent amb errors importants; **0** absent. La qualificació sobre 10 s’obté sumant, per a cada criteri, la puntuació dividida per 4 i multiplicada pel pes percentual; divideix el resultat entre 10.

| Criteri RA5 i evidència | Pes |
| --- | ---: |
| a) Fonaments i protocols explicats sobre el recorregut d'una petició | 10% |
| b) Instal·lació i funcionament d'Apache | 10% |
| c) Creació de llocs virtuals diferenciats | 10% |
| d) Discriminació per IP, port i nom, amb proves de `Host` | 10% |
| e) Seguretat del servidor i justificació dels controls | 15% |
| f) Comprovació d'accés públic i autenticat, inclosos errors | 10% |
| g) Execució i comparació de codi client i servidor | 10% |
| h) Instal·lació o habilitació, configuració i prova d'un mòdul | 10% |
| i) HTTPS, certificat i verificació de comunicacions | 15% |

La documentació i les evidències individuals es valoren dins de cada criteri. Si una prova no funciona, documenta l'error, el diagnòstic i els intents de resolució; el professorat valorarà el grau d'assoliment segons la rúbrica.

!!! note "Cobertura dels criteris"
    L'itinerari proposa proves per a tots els criteris a–i. La validació pública i la renovació real del certificat (i) depenen de la delegació DNS, de la connectivitat i de la disponibilitat de l'entorn AWS. Si no són possibles, deixa constància de la limitació: un certificat autosignat no acredita la confiança pública ni una renovació automàtica real.
