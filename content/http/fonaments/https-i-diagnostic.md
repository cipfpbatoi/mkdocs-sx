# 4. HTTPS i diagnòstic

HTTPS combina HTTP amb TLS. El certificat vincula un nom de domini amb una clau pública; el client verifica el nom, la vigència i la cadena de confiança. TLS protegeix les dades en trànsit, però no substitueix els permisos ni l'actualització del servidor. Un certificat autosignat és útil en laboratori, però el navegador no el considera fiable per defecte. Un certificat de Let's Encrypt requereix validar el control del domini i renovar-se.

Comprova la sintaxi amb `sudo apache2ctl configtest`, els llocs amb `sudo apache2ctl -S` i els mòduls amb `sudo apache2ctl -M`. Usa `curl -i` per observar estat i capçaleres i `curl -v` per diagnosticar la connexió. Per a TLS, comprova el nom, emissor i dates del certificat al navegador o amb `openssl s_client`. No interpretes una prova amb `curl -k` com una verificació de confiança: només serveix per diagnosticar un certificat no confiat.

Si falla l'accés, separa les comprovacions: resolució DNS, IP, grup de seguretat d'AWS, tallafoc, servei i ports, selecció del lloc i registres d'Apache. Una prova local no demostra l'accés extern.
