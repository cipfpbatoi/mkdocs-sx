# 3. Accés i execució de codi

L'accés anònim permet consultar un recurs sense identificar-se. L'**autenticació** identifica l'usuari; l'**autorització** decideix si pot accedir a un recurs. Apache pot limitar directoris i fer autenticació Basic amb un fitxer de contrasenyes. Basic codifica les credencials, però no les xifra: usa'l amb HTTPS. Altres formes inclouen autenticació Digest, certificats de client i mecanismes gestionats per aplicacions o proveïdors d'identitat.

El codi **client**, com JavaScript, s'executa al navegador després de rebre la pàgina. El codi **servidor**, com PHP, s'executa al servidor i genera una resposta; el client no ha de rebre el codi font. Apache necessita un mòdul o un processador extern configurat per executar-lo. Una pàgina HTML estàtica no executa codi de servidor.

Els mòduls amplien Apache: per exemple, `ssl` habilita TLS i `headers` permet gestionar capçaleres. Cal instal·lar o habilitar només allò necessari, comprovar la configuració i verificar el resultat.
