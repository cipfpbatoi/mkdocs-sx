---
icon: material/hammer-wrench
---
# AF.5.2.6 — IIS en Windows Server

**Sense qualificació.** Després de cada explicació, completa el mateix pas que en Apache sobre la instància Windows ja creada. Usa `www.subwin.nomcognom.netsx.es` i substitueix `nomcognom` pel nom assignat. Les [guies originals d'instal·lació](../pindoles-formatives/ud04.02.-iis-instal-lat-a-windows-server-2022-desplegat-a-aws/ud04.02.01.-instal-lacio-del-servei-iis..md) i [llocs virtuals](../pindoles-formatives/ud04.02.-iis-instal-lat-a-windows-server-2022-desplegat-a-aws/ud04.02.02.-hosts-virtuals..md) inclouen captures; adapta els seus exemples a aquesta infraestructura.

## 1. Instal·lació i xarxa

Comprova el registre DNS, la IP pública, els grups de seguretat d'AWS i el tallafoc de Windows. Permet TCP/80 i TCP/443 als clients previstos, i restringeix RDP als orígens d'administració. En **Server Manager → Add Roles and Features**, instal·la **Web Server (IIS)** i les eines d'administració. Comprova l'estat del servei `W3SVC` i accedeix al lloc des de Linux i Windows. No canvies el registre de `www.sublin`.

## 2. Llocs i identificació

Crea dos directoris amb pàgines `index.html` diferents. En IIS Manager, en **Sites → Add Website**, crea dos llocs amb el camí físic corresponent, port 80 i noms de host diferents. Utilitza `www.subwin.nomcognom.netsx.es` i, per exemple, `prova2.subwin.nomcognom.netsx.es`; publica tots dos noms en DNS cap a la IP pública de Windows. Revisa els bindings del lloc predeterminat per evitar conflictes. Comprova cada nom amb navegador i `curl`, i compara una prova amb `curl --resolve nom:80:IP http://nom/` amb una consulta normal. Explica per què la primera no prova DNS.

## 3. Accés públic i protegit

Mantín una pàgina pública amb **Anonymous Authentication**. Instal·la la característica **Basic Authentication** d'IIS i configura una aplicació o directori protegit: desactiva-hi l'accés anònim, activa Basic i autoritza només un usuari de prova amb permisos de lectura NTFS adequats. No uses un compte administrador ni inclogues contrasenyes en les evidències. Prova sense credencials, amb credencials incorrectes i correctes **després de configurar HTTPS**. Comprova tant les regles d'autorització d'IIS com els permisos NTFS.

## 4. Codi i característiques

Publica una pàgina JavaScript semblant a la de la [guia de codi](codi-client-servidor.md) i comprova-la amb el navegador. Per al codi de servidor, instal·la la característica **ASP** d'IIS i crea en el lloc un fitxer `servidor.asp`:

```asp
<%@ Language="VBScript" %>
<% Response.ContentType = "text/plain" : Response.Write "Resposta generada en IIS" %>
```

Consulta'l amb el navegador i amb `curl`; compara el resultat amb el fitxer original. Si es mostra el codi font o no s'executa, revisa la característica i les restriccions de CGI/ISAPI abans de continuar. La instal·lació d'ASP és també una evidència d'instal·lació i comprovació d'una característica d'IIS; explica la seua funció.

## 5. HTTPS

Instal·la en Windows un certificat amb clau privada que cobrisca els noms utilitzats i configura un binding HTTPS/443 per lloc en IIS Manager. Si els llocs comparteixen IP, activa **SNI** i indica el nom de host corresponent. La validació pública i la renovació depenen de l'eina d'emissió i de l'accessibilitat del domini. Un certificat autosignat és una alternativa de laboratori si el professorat ho indica: documenta que no és públicament fiable. Comprova des de Linux i Windows el nom, emissor, vigència i confiança del certificat, i repeteix les proves d'accés protegit. No exportes ni entregues la clau privada.
