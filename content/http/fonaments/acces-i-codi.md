# 3. Accés i execució de codi

L'accés anònim permet consultar un recurs sense identificar-se. L'**autenticació** identifica l'usuari; l'**autorització** decideix si pot accedir a un recurs. Apache pot limitar directoris i fer autenticació Basic amb un fitxer de contrasenyes. Basic codifica les credencials, però no les xifra: usa'l amb HTTPS. Altres formes inclouen autenticació Digest, certificats de client i mecanismes gestionats per aplicacions o proveïdors d'identitat.

El codi **client**, com JavaScript, s'executa al navegador després de rebre la pàgina. El codi **servidor**, com PHP, s'executa al servidor i genera una resposta; el client no ha de rebre el codi font. Apache necessita un mòdul o un processador extern configurat per executar-lo. Una pàgina HTML estàtica no executa codi de servidor.

Els mòduls amplien Apache: per exemple, `ssl` habilita TLS i `headers` permet gestionar capçaleres. Cal instal·lar o habilitar només allò necessari, comprovar la configuració i verificar el resultat.

## Exemples de decisions d'accés

Una portada pot ser pública i `/privat/` exigir usuari i contrasenya. Sense credencials o amb credencials invàlides, Basic sol respondre `401` i sol·licitar autenticació; una regla que denega l'accés pot retornar `403`. Protegir un enllaç en la pàgina no protegeix el recurs: la restricció ha d'aplicar-se al servidor.

JavaScript pot canviar el text d'una pàgina després de descarregar-la. PHP, en canvi, genera la resposta abans d'enviar-la. Si el servidor entrega el fitxer PHP com a text en lloc d'executar-lo, pot exposar-ne el codi: comprova la configuració abans d'usar dades sensibles. El navegador mostra el resultat, no les instruccions PHP originals.

**Comprova-ho:** quin component comprova la contrasenya? En quin equip s'executa JavaScript? Per què Basic necessita TLS?
