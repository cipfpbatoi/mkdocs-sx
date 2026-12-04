#!/usr/bin/env python3
"""Genera la bateria GIFT d'autodiagnòstic DNS.

Ús: python3 moodle/dns/generate_gift.py > moodle/dns/dns-autodiagnostic.gift
    python3 moodle/dns/validate_gift.py moodle/dns/dns-autodiagnostic.gift

Totes les eixides de named-checkconf i dig són reals (BIND 9.18.39, Ubuntu 24.04),
amb les IP substituïdes per adreces de documentació.
"""
import html
import sys

IP_PARE = "203.0.113.10"
IP_SUBLIN = "203.0.113.20"
IP_SUBWIN = "203.0.113.30"
IP_RES = "198.51.100.53"

OUT = []
COUNT = {"n": 0}


def esc(s: str) -> str:
    s = s.replace("\\", "\\\\")
    for c in "~=#{}:":
        s = s.replace(c, "\\" + c)
    return s.replace("\n", "\\n")


def h(s: str) -> str:
    """Text amb marques mínimes: `codi` -> <code>, **negreta** -> <strong>."""
    s = html.escape(s, quote=False)
    out, code, bold = [], False, False
    i = 0
    while i < len(s):
        if s[i] == "`":
            out.append("</code>" if code else "<code>")
            code = not code
            i += 1
        elif s.startswith("**", i) and not code:
            out.append("</strong>" if bold else "<strong>")
            bold = not bold
            i += 2
        else:
            out.append(s[i])
            i += 1
    return "".join(out)


def pre(s: str) -> str:
    return "<pre>" + html.escape(s.strip("\n"), quote=False) + "</pre>"


def para(s: str) -> str:
    return "".join(f"<p>{h(p.strip())}</p>" for p in s.strip().split("\n\n"))


def body(text, code=None, after=None):
    b = para(text)
    if code:
        b += pre(code)
    if after:
        b += para(after)
    return b


def category(name):
    OUT.append(f"$CATEGORY: $course$/top/DNS - Autodiagnòstic/{name}\n")


SKIP = {"Comentaris en zona", "Parèntesis del SOA", "+norecurse", "Flag tc", "Actualitzacions dinàmiques",
        "AXFR per UDP", "PTR", "Serial i memòria cau", "NS apunta a nom"}

# Respostes concises: les explicacions detallades continuen en la retroacció.
RESPOSTES_CURTES = {
    1: "Continua dins del domini, però fora de la zona pare.",
    2: "El nom és absolut i no s'hi afig l'origen.",
    5: "La subzona és una zona diferent; la secundària és una còpia.",
    6: "Cal esperar que caduquen les còpies en memòria cau.",
    7: "UDP per a consultes; TCP també per a respostes grans i AXFR.",
    8: "La resolució només canvia en el teu ordinador.",
    10: "A guarda IPv4 i AAAA guarda IPv6.",
    11: "Alguns clients poden intentar IPv6 i fallar.",
    12: "Resol l'adreça de `www`, però el navegador demana `web`.",
    13: "L'àpex ja té SOA i NS, incompatibles amb CNAME.",
    14: "A `mail`, perquè 10 té més prioritat.",
    17: 'Un TXT amb cadenes separades: "El" "significat" ... "42".',
    18: "El correu del responsable de la zona.",
    19: "Carrega, però el contacte publicat és incorrecte.",
    20: "Apuntarà a un nom relatiu, no a l'adreça IP.",
    23: "El primari serveix el canvi; el secundari pot no detectar-lo.",
    24: "300 s per defecte; 3600 intervé en el TTL negatiu.",
    25: "L'origen actual de la zona.",
    26: "L'espai inicial fa que `www` s'interprete com un tipus.",
    27: "No transferirà la zona: el serial 2 és més antic.",
    29: "Amb `-z` també comprova les zones primàries.",
    30: "Les zones mostrades s'han carregat correctament.",
    31: "Falta `;` en la línia anterior a `dnssec-validation`.",
    32: "Falta `;` al final de la zona en el fitxer inclòs.",
    33: "Falta el punt final a l'NS i s'afig l'origen.",
    34: "La zona carrega, però el MX apunta a un CNAME.",
    35: "`web` té un CNAME i un altre registre.",
    36: "El camí declarat no coincideix amb el fitxer real.",
    37: "El serial supera el màxim d'un enter de 32 bits.",
    38: "Falta el parèntesi de tancament del SOA.",
    39: "La zona carrega, però falta el glue de `sublin`.",
    40: "La IPv4 no és vàlida: 300 supera 255.",
    41: "S'ha posat una IPv6 en un A; cal un AAAA.",
    42: "La mateixa zona està declarada dues vegades.",
    43: "El tipus de zona ha de ser `primary` o `master`.",
    44: "Falta `$TTL`; BIND usa el MINIMUM del SOA.",
    45: "El nom és fora de la zona i BIND l'ignora.",
    46: "`sublin` és una ACL que no s'ha definit.",
    48: "Falta un registre NS en l'àpex de la zona.",
    49: "El destí de l'NS ha de ser un nom, no una IP.",
    50: "Al MX li falta el número de preferència.",
    51: "Hi ha un error al fitxer de zona no comprovat sense `-z`.",
    52: "És autoritativa (`aa`) i `www` resol correctament.",
    53: "`dig` demana recursió, però el servidor no l'ofereix.",
    54: "El nom consultat no existeix, segons l'autoritatiu.",
    56: "L'autoritatiu rebutja resoldre el nom extern.",
    57: "El pare retorna una referència amb NS i glue.",
    58: "La zona declarada no s'ha pogut carregar.",
    59: "L'AXFR ha estat rebutjat per a eixa IP.",
    60: "L'AXFR funciona: el SOA marca inici i final.",
    61: "El port 53 està tancat o el servei no hi escolta.",
    62: "No identifica la causa; cal contrastar la prova.",
    63: "UDP funciona, però TCP/53 sembla filtrat.",
    64: "Amaga l'estat, els flags i el servidor consultat.",
    65: "`web` és un àlies; la resposta inclou CNAME i A.",
    66: "El MX apunta a `mail` i ADDITIONAL inclou el seu A.",
    67: "Que `sublin` serveix el registre consultat.",
    68: "Segueix i mostra les referències des de l'arrel.",
    69: "La resposta no és autoritativa, però pot ser correcta.",
    70: "Són els octets UTF-8 de la «ó» en decimal.",
    72: "El TTL restant de la còpia en memòria cau baixa.",
    73: "L'autoritatiu té el valor nou; el resolutor, l'antic.",
    74: "S'ha buidat la memòria local, no la del resolutor.",
    75: "1 hora (3600 s), per defecte en eixa zona.",
    76: "El resolutor pot conservar temporalment l'NXDOMAIN.",
    77: "No: el resolutor encara té la còpia amb el TTL antic.",
    79: "El TTL autoritatiu, les còpies i la política del resolutor.",
    80: "Consultar l'autoritatiu des d'AWS i comprovar el text.",
    81: "Per a trobar l'NS sense haver de consultar-lo primer.",
    82: "Les consultes poden arribar al servidor equivocat i fallar.",
    83: "Internet no pot descobrir la subzona a través del pare.",
    84: "No. Només eixe resolutor sap on ha de preguntar.",
    85: "Un NS delegat apunta a un servidor no autoritatiu.",
    86: "Incrementar el serial, validar i recarregar BIND.",
    87: "Per a evitar que siga un resolutor obert.",
    88: "Només `203.0.113.20`: preval l'opció de la zona.",
    89: "El pare veu com a origen la IP privada de `sublin`.",
    90: "Recursió en el servidor; transferències en la zona.",
    91: "El tallafoc local de la instància.",
    93: "El glue apunta a un servidor que no serveix `subwin`.",
    94: "Let's Encrypt ha de resoldre el nom i arribar al web.",
    96: "Perquè `-k` ignora errors del certificat.",
    98: "Autoritza Let's Encrypt a emetre certificats.",
}

RESPOSTES_CURTES.update({
    3: "Autoritatius, sense recursió pública.",
    5: "Zones diferents; la secundària replica.",
    10: "A és IPv4; AAAA és IPv6.",
    14: "A `mail`, per la prioritat 10.",
    17: 'Diverses cadenes: "El" "significat" ...',
    20: "A un nom relatiu, no a la IP.",
    21: "Un nom pot tindre diverses IP i a l'inrevés.",
    26: "L'espai fa que `www` semble un tipus.",
    29: "`-z` comprova també les zones.",
    31: "Falta `;` a la línia anterior.",
    33: "Falta el punt final de l'NS.",
    34: "Carrega, però el MX apunta a un CNAME.",
    37: "El serial supera el límit de 32 bits.",
    41: "Una IPv6 necessita un registre AAAA.",
    47: "Falta l'adreça de `dns1`.",
    48: "Falta l'NS en l'àpex de la zona.",
    49: "L'NS ha d'apuntar a un nom.",
    50: "Al MX li falta la preferència.",
    51: "Hi ha un error al fitxer de zona.",
    52: "És autoritativa i resol `www`.",
    54: "El nom no existeix en la zona.",
    55: "El nom existeix, però no té AAAA.",
    56: "La recursió està desactivada.",
    58: "La zona no s'ha pogut carregar.",
    59: "L'AXFR ha estat rebutjat.",
    60: "L'AXFR funciona correctament.",
    61: "Ningú escolta al port 53.",
    63: "TCP/53 sembla filtrat.",
    64: "Amaga flags, estat i servidor.",
    69: "No és autoritativa, però pot ser correcta.",
    70: "Són els octets UTF-8 de la «ó».",
    75: "1 hora (3600 s), per defecte.",
    77: "No: encara conserva el TTL antic.",
    79: "El TTL autoritatiu i la memòria cau.",
    80: "Consultar l'autoritatiu des d'AWS.",
    81: "Per a poder trobar l'NS delegat.",
    83: "El pare no anuncia la subzona.",
    84: "No. Només eixe resolutor sap on preguntar.",
    85: "L'NS apunta a un servidor no autoritatiu.",
    88: "Només `203.0.113.20`, segons la zona.",
    90: "Recursió al servidor; AXFR a la zona.",
    91: "El tallafoc local.",
    92: "El serial s'incrementa automàticament.",
    93: "El glue apunta al servidor equivocat.",
    94: "Ha de resoldre el nom i arribar al web.",
    96: "Perquè ignora errors del certificat.",
    97: "Un TXT en `_acme-challenge`.",
    98: "Autoritza Let's Encrypt.",
})

# En aquestes preguntes es conserven les respostes originals i s'amplien
# els distractors al text de la pregunta per equilibrar el nivell de detall.
for numero in (1, 2, 5, 6, 7, 8, 10, 13):
    RESPOSTES_CURTES.pop(numero, None)


def _head(title):
    COUNT["n"] += 1
    return f"::DNS-{COUNT['n']:03d} {esc(title)}::[html]"


def mc(title, text, options, general, code=None, after=None):
    """options: llista de (pes, text, retro). pes=True correcta, False incorrecta, o int %."""
    if title in SKIP:
        return
    lines = [_head(title) + esc(body(text, code, after)) + " {"]
    # Alternem la posició correcta també en previsualitzacions sense barreja.
    offset = (COUNT["n"] - 1) % len(options)
    options = options[offset:] + options[:offset]
    for w, t, fb in options:
        if w is True:
            t = RESPOSTES_CURTES.get(COUNT["n"], t)
        if w is True:
            mark = "="
        elif w is False:
            mark = "~"
        else:
            mark = f"~%{w}%"
        lines.append(f"\t{mark}{esc(h(t))}#{esc(h(fb))}")
    lines.append(f"\t####{esc(para(general))}")
    lines.append("}\n")
    OUT.append("\n".join(lines))


def tf(title, text, value, fb_wrong, fb_right, general, code=None, after=None):
    if title in SKIP:
        return
    q = _head(title) + esc(body(text, code, after))
    q += " {" + ("TRUE" if value else "FALSE")
    q += f"#{esc(h(fb_wrong))}#{esc(h(fb_right))}"
    q += f"####{esc(para(general))}" + "}\n"
    OUT.append(q)


def match(title, text, pairs, general):
    if title in SKIP:
        return
    lines = [_head(title) + esc(body(text)) + " {"]
    for a, b in pairs:
        lines.append(f"\t={esc(h(a))} -> {esc(b)}")
    lines.append(f"\t####{esc(para(general))}")
    lines.append("}\n")
    OUT.append("\n".join(lines))


def essay(title, html_body, general):
    OUT.append(_head(title) + esc(html_body) + " {" + f"####{esc(general)}" + "}\n")


# Retroacció genèrica reutilitzable
G_TOOLS = ("Diagnòstic: abans de canviar res, identifica **origen, servidor consultat, nom, tipus i resultat esperat**. "
           "Llig sempre `status`, `flags` i les seccions, no només `ANSWER`.")

# ---------------------------------------------------------------------------
# Eixides reals (retallades: s'han llevat les línies COOKIE i EDNS)
# ---------------------------------------------------------------------------
DIG_A_AA = f"""$ dig @{IP_PARE} www.nomcognom.netsx.es A +norecurse

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 1116
;; flags: qr aa; QUERY: 1, ANSWER: 1, AUTHORITY: 1, ADDITIONAL: 2

;; QUESTION SECTION:
;www.nomcognom.netsx.es.		IN	A

;; ANSWER SECTION:
www.nomcognom.netsx.es.	300	IN	A	{IP_PARE}

;; AUTHORITY SECTION:
nomcognom.netsx.es.	300	IN	NS	dns1.nomcognom.netsx.es.

;; ADDITIONAL SECTION:
dns1.nomcognom.netsx.es. 300	IN	A	{IP_PARE}

;; SERVER: {IP_PARE}#53({IP_PARE}) (UDP)"""

DIG_A_RD = f"""$ dig @{IP_PARE} www.nomcognom.netsx.es A

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 19965
;; flags: qr aa rd; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1
;; WARNING: recursion requested but not available

;; QUESTION SECTION:
;www.nomcognom.netsx.es.		IN	A

;; ANSWER SECTION:
www.nomcognom.netsx.es.	300	IN	A	{IP_PARE}

;; SERVER: {IP_PARE}#53({IP_PARE}) (UDP)"""

DIG_NX = f"""$ dig @{IP_PARE} wwww.nomcognom.netsx.es A +norecurse

;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 24150
;; flags: qr aa; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1

;; QUESTION SECTION:
;wwww.nomcognom.netsx.es.	IN	A

;; AUTHORITY SECTION:
nomcognom.netsx.es.	300	IN	SOA	dns1.nomcognom.netsx.es. admin.nomcognom.netsx.es. 2026120401 3600 600 1209600 300

;; SERVER: {IP_PARE}#53({IP_PARE}) (UDP)"""

DIG_NODATA = f"""$ dig @{IP_PARE} www.nomcognom.netsx.es AAAA +norecurse

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 13447
;; flags: qr aa; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1

;; QUESTION SECTION:
;www.nomcognom.netsx.es.		IN	AAAA

;; AUTHORITY SECTION:
nomcognom.netsx.es.	300	IN	SOA	dns1.nomcognom.netsx.es. admin.nomcognom.netsx.es. 2026120401 3600 600 1209600 300

;; SERVER: {IP_PARE}#53({IP_PARE}) (UDP)"""

DIG_MX = f"""$ dig @{IP_PARE} nomcognom.netsx.es MX +norecurse

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 36875
;; flags: qr aa; QUERY: 1, ANSWER: 1, AUTHORITY: 1, ADDITIONAL: 3

;; ANSWER SECTION:
nomcognom.netsx.es.	300	IN	MX	10 mail.nomcognom.netsx.es.

;; AUTHORITY SECTION:
nomcognom.netsx.es.	300	IN	NS	dns1.nomcognom.netsx.es.

;; ADDITIONAL SECTION:
mail.nomcognom.netsx.es. 300	IN	A	{IP_PARE}
dns1.nomcognom.netsx.es. 300	IN	A	{IP_PARE}"""

DIG_CNAME = f"""$ dig @{IP_PARE} web.nomcognom.netsx.es A +norecurse

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 57211
;; flags: qr aa; QUERY: 1, ANSWER: 2, AUTHORITY: 1, ADDITIONAL: 2

;; QUESTION SECTION:
;web.nomcognom.netsx.es.		IN	A

;; ANSWER SECTION:
web.nomcognom.netsx.es.	300	IN	CNAME	www.nomcognom.netsx.es.
www.nomcognom.netsx.es.	300	IN	A	{IP_PARE}"""

DIG_REFUSED = f"""$ dig @{IP_PARE} www.google.com A

;; ->>HEADER<<- opcode: QUERY, status: REFUSED, id: 8025
;; flags: qr rd; QUERY: 1, ANSWER: 0, AUTHORITY: 0, ADDITIONAL: 1
;; WARNING: recursion requested but not available

;; QUESTION SECTION:
;www.google.com.			IN	A

;; SERVER: {IP_PARE}#53({IP_PARE}) (UDP)"""

DIG_REFERRAL = f"""$ dig @{IP_PARE} www.subwin.nomcognom.netsx.es A +norecurse

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 28385
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 2

;; QUESTION SECTION:
;www.subwin.nomcognom.netsx.es.	IN	A

;; AUTHORITY SECTION:
subwin.nomcognom.netsx.es. 300	IN	NS	dns1.subwin.nomcognom.netsx.es.

;; ADDITIONAL SECTION:
dns1.subwin.nomcognom.netsx.es.	300 IN	A	{IP_SUBWIN}

;; SERVER: {IP_PARE}#53({IP_PARE}) (UDP)"""

DIG_SERVFAIL = f"""$ dig @{IP_PARE} www.sublin.nomcognom.netsx.es A +norecurse

;; ->>HEADER<<- opcode: QUERY, status: SERVFAIL, id: 50369
;; flags: qr; QUERY: 1, ANSWER: 0, AUTHORITY: 0, ADDITIONAL: 1

;; QUESTION SECTION:
;www.sublin.nomcognom.netsx.es.	IN	A

;; SERVER: {IP_PARE}#53({IP_PARE}) (UDP)"""

DIG_AXFR_NO = f"""$ dig @{IP_PARE} nomcognom.netsx.es AXFR

; <<>> DiG 9.18.39-0ubuntu0.24.04.9-Ubuntu <<>> @{IP_PARE} nomcognom.netsx.es AXFR
; (1 server found)
;; global options: +cmd
; Transfer failed."""

DIG_AXFR_OK = f"""$ dig @{IP_PARE} nomcognom.netsx.es AXFR      (executat des de {IP_SUBLIN})

nomcognom.netsx.es.	300	IN	SOA	dns1.nomcognom.netsx.es. admin.nomcognom.netsx.es. 2026120401 3600 600 1209600 300
nomcognom.netsx.es.	300	IN	MX	10 mail.nomcognom.netsx.es.
nomcognom.netsx.es.	300	IN	TXT	"Zona de NOM COGNOM"
nomcognom.netsx.es.	300	IN	NS	dns1.nomcognom.netsx.es.
dns1.nomcognom.netsx.es. 300	IN	A	{IP_PARE}
mail.nomcognom.netsx.es. 300	IN	A	{IP_PARE}
subwin.nomcognom.netsx.es. 300	IN	NS	dns1.subwin.nomcognom.netsx.es.
dns1.subwin.nomcognom.netsx.es.	300 IN	A	{IP_SUBWIN}
web.nomcognom.netsx.es.	300	IN	CNAME	www.nomcognom.netsx.es.
www.nomcognom.netsx.es.	300	IN	A	{IP_PARE}
nomcognom.netsx.es.	300	IN	SOA	dns1.nomcognom.netsx.es. admin.nomcognom.netsx.es. 2026120401 3600 600 1209600 300
;; SERVER: {IP_PARE}#53({IP_PARE}) (TCP)
;; XFR size: 11 records (messages 1, bytes 336)"""

DIG_REFUSED_CONN = f"""$ dig @{IP_SUBLIN} www.sublin.nomcognom.netsx.es A +time=2 +tries=1
;; communications error to {IP_SUBLIN}#53: connection refused

; <<>> DiG 9.18.39-0ubuntu0.24.04.9-Ubuntu <<>> @{IP_SUBLIN} www.sublin.nomcognom.netsx.es A +time=2 +tries=1
; (1 server found)
;; global options: +cmd
;; no servers could be reached"""

DIG_TIMEOUT = f"""$ dig @{IP_SUBLIN} www.sublin.nomcognom.netsx.es A +time=2 +tries=1
;; communications error to {IP_SUBLIN}#53: timed out

; <<>> DiG 9.18.39-0ubuntu0.24.04.9-Ubuntu <<>> @{IP_SUBLIN} www.sublin.nomcognom.netsx.es A +time=2 +tries=1
; (1 server found)
;; global options: +cmd
;; no servers could be reached"""

DIG_TIMEOUT_TCP = f"""$ dig @{IP_SUBLIN} sublin.nomcognom.netsx.es SOA +norecurse +notcp +ignore
...
;; flags: qr aa; QUERY: 1, ANSWER: 1, AUTHORITY: 1, ADDITIONAL: 2
...
;; SERVER: {IP_SUBLIN}#53({IP_SUBLIN}) (UDP)

$ dig @{IP_SUBLIN} sublin.nomcognom.netsx.es SOA +norecurse +tcp +time=2 +tries=1
;; Connection to {IP_SUBLIN}#53({IP_SUBLIN}) for sublin.nomcognom.netsx.es failed: timed out.
;; no servers could be reached"""

FAITH_RES1 = f"""$ dig faith.subwin.nomcognom.netsx.es TXT        (10:00:00, resolutor {IP_RES})

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 51987
;; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1

;; ANSWER SECTION:
faith.subwin.nomcognom.netsx.es. 3600 IN TXT	"El significat de la vida es 42"

;; SERVER: {IP_RES}#53({IP_RES}) (UDP)"""

FAITH_RES2 = f"""$ dig faith.subwin.nomcognom.netsx.es TXT        (10:00:25, resolutor {IP_RES})

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 24962
;; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1

;; ANSWER SECTION:
faith.subwin.nomcognom.netsx.es. 3575 IN TXT	"El significat de la vida es 42\""""

FAITH_AUT = f"""$ dig @{IP_SUBWIN} faith.subwin.nomcognom.netsx.es TXT +norecurse     (10:00:27)

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 63298
;; flags: qr aa; QUERY: 1, ANSWER: 1, AUTHORITY: 1, ADDITIONAL: 2

;; ANSWER SECTION:
faith.subwin.nomcognom.netsx.es. 3600 IN TXT	"Se perdi\\195\\179 en su propio museo"

;; SERVER: {IP_SUBWIN}#53({IP_SUBWIN}) (UDP)"""

FAITH_RES3 = f"""$ dig faith.subwin.nomcognom.netsx.es TXT        (10:00:27, resolutor {IP_RES})

;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 56665
;; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1

;; ANSWER SECTION:
faith.subwin.nomcognom.netsx.es. 3573 IN TXT	"El significat de la vida es 42\""""

NX_NEG = f"""$ dig faith.subwin.nomcognom.netsx.es TXT          (resolutor {IP_RES})

;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 61558
;; flags: qr rd ra; QUERY: 1, ANSWER: 0, AUTHORITY: 1, ADDITIONAL: 1

;; AUTHORITY SECTION:
subwin.nomcognom.netsx.es. 3600	IN	SOA	dns1.subwin.nomcognom.netsx.es. hostmaster.subwin.nomcognom.netsx.es. 6 900 600 86400 3600"""

NSLOOKUP = f"""$ nslookup -type=TXT faith.subwin.nomcognom.netsx.es
Server:		{IP_RES}
Address:	{IP_RES}#53

Non-authoritative answer:
faith.subwin.nomcognom.netsx.es	text = "El significat de la vida es 42\""""

LOADED_TAIL = """zone localhost/IN: loaded serial 2
zone 127.in-addr.arpa/IN: loaded serial 1
zone 0.in-addr.arpa/IN: loaded serial 1
zone 255.in-addr.arpa/IN: loaded serial 1"""

ZONE_OK = f"""$TTL 300
@ IN SOA dns1.nomcognom.netsx.es. admin.nomcognom.netsx.es. (
    2026120401 3600 600 1209600 300
)
@      IN NS  dns1.nomcognom.netsx.es.
dns1   IN A   {IP_PARE}
www    IN A   {IP_PARE}
mail   IN A   {IP_PARE}
web    IN CNAME www.nomcognom.netsx.es.
@      IN MX  10 mail.nomcognom.netsx.es.
@      IN TXT "Zona de NOM COGNOM"
sublin      IN NS dns1.sublin.nomcognom.netsx.es.
dns1.sublin IN A  {IP_SUBLIN}
subwin      IN NS dns1.subwin.nomcognom.netsx.es.
dns1.subwin IN A  {IP_SUBWIN}"""

# ===========================================================================
# 01. Conceptes
# ===========================================================================
category("01 Conceptes i jerarquia")

mc("Domini i zona",
   "Has delegat `sublin.nomcognom.netsx.es` a un altre servidor. Quina afirmació és correcta?",
   [(True, "`sublin.nomcognom.netsx.es` continua sent part del domini `nomcognom.netsx.es`, però ja no forma part de la seua zona.",
     "Correcte. El domini és l'arbre de noms; la zona és la part que administra una autoritat i exclou les filles delegades."),
    (False, "`sublin` deixa de ser un subdomini de `nomcognom.netsx.es` perquè ara té un servidor autoritatiu propi.",
     "No. El nom continua penjant de `nomcognom.netsx.es` en l'arbre; el que canvia és qui en té l'autoritat."),
    (False, "La zona `nomcognom.netsx.es` continua contenint tots els registres de `sublin`, encara que s'haja delegat.",
     "No. Després de delegar, el pare només guarda la delegació (NS) i el glue; els registres de `sublin` són en el servidor fill."),
    (False, "Domini i zona són sinònims en BIND, de manera que la delegació no modifica els límits de la zona.",
     "No. Domini és un concepte de l'espai de noms; zona és una unitat d'administració i autoritat.")],
   "Domini = subarbre lògic de noms. Zona = part d'eixe subarbre servida per una autoritat, que acaba on comença una delegació (NS en el pare).")

mc("Punt final d'un FQDN",
   "Què indica el punt final en `dns1.nomcognom.netsx.es.` dins d'un fitxer de zona?",
   [(True, "Que el nom és absolut (FQDN) i BIND no hi ha d'afegir l'origen de la zona.",
     "Correcte. El punt representa l'arrel. Sense ell, BIND afegiria `$ORIGIN` al final."),
    (False, "És opcional: BIND interpreta igual el nom amb punt final i sense.",
     "Té efecte: sense punt el nom es considera relatiu i es converteix en `dns1.nomcognom.netsx.es.nomcognom.netsx.es.`"),
    (False, "Que el registre és autoritatiu i no pot aparéixer en una memòria cau.",
     "No. L'autoritat no depén de la sintaxi del nom."),
    (False, "Que el nom pertany directament a un domini de primer nivell.",
     "No. El punt final representa l'arrel de l'arbre DNS, no un TLD.")],
   "En els fitxers de zona, un nom sense punt final és relatiu a `$ORIGIN`. És l'error més freqüent en NS, MX i CNAME.")

mc("Rol dels servidors de la pràctica",
   "Quin rol tenen els tres servidors DNS de la infraestructura d'AWS (pare, `sublin` i `subwin`)?",
   [(True, "Autoritatius de la seua zona, sense recursió per a clients d'Internet.",
     "Correcte. Publiquen les seues zones i no resolen dominis aliens (`recursion no`)."),
    (False, "Resolutors recursius públics que també fan d'autoritatius.",
     "No. Un resolutor recursiu obert a Internet és un risc (amplificació, enverinament de memòria cau)."),
    (False, "El pare és primari i els fills són secundaris del pare.",
     "No. Cada fill és primari de la seua pròpia zona; ser «més avall» en l'arbre no el fa secundari."),
    (False, "Reenviadors (forwarders) cap al DNS de netsx.es.",
     "No. No hi ha reenviament: hi ha delegació mitjançant NS i glue.")],
   "Autoritatiu: publica dades de les seues zones. Recursiu: busca respostes per a clients i les guarda en memòria cau. En AWS tots tres servidors són només autoritatius.")

mc("Qui segueix les referències",
   "Quan el teu ordinador vol resoldre `www.sublin.nomcognom.netsx.es` per primera vegada, qui va preguntant a l'arrel, a `.es`, a `netsx.es` i al pare?",
   [(True, "El resolutor recursiu que té configurat el client.",
     "Correcte. El resolutor fa consultes iteratives i segueix cada referència."),
    (False, "Els servidors arrel, que reenvien la consulta cap avall.",
     "No. L'arrel només respon amb una referència als NS de `.es`; no truca ningú en nom del client."),
    (False, "El servidor `dns1.sublin` directament, perquè és l'autoritatiu.",
     "No. El client encara no sap on és `dns1.sublin`; ho descobreix el resolutor seguint la jerarquia."),
    (False, "El client resolutor (stub) del sistema operatiu.",
     "No. El stub només envia una consulta recursiva al resolutor i espera la resposta final.")],
   "Client (stub) → consulta recursiva al resolutor → el resolutor fa consultes iteratives seguint referències (arrel, TLD, pare...) fins a l'autoritatiu.")

mc("Subzona no és zona secundària",
   "Quina diferència hi ha entre una subzona i una zona secundària?",
   [(True, "La subzona és una altra part de l'arbre (zona diferent); la secundària és una còpia de la mateixa zona.",
     "Correcte. `sublin` és una zona nova; una secundària de `nomcognom.netsx.es` tindria els mateixos registres que el primari."),
    (False, "Són el mateix: totes dues són còpies que depenen del servidor pare.",
     "No. Una subzona té SOA i NS propis; una secundària replica la zona d'un primari per AXFR/IXFR."),
    (False, "La subzona és autoritativa, però la zona secundària només és memòria cau.",
     "No. Primari i secundari són tots dos autoritatius de la mateixa zona."),
    (False, "Una subzona s'obté per transferència; una secundària, per delegació.",
     "No. Una subzona es crea per delegació (NS + glue en el pare), no per transferència.")],
   "Delegació → nova zona amb autoritat pròpia. Secundari → mateixa zona, replicada amb transferències i controlada pel serial del SOA.")

mc("Propagació DNS",
   "Un company diu: «He canviat el registre i ara toca esperar 48 hores que es propague pel món». Què hi ha de cert?",
   [(True, "No hi ha cap còpia global que s'envie: el que cal esperar és que caduquen les còpies en memòria cau (TTL) dels resolutors.",
     "Correcte. Cada resolutor actualitza quan caduca la seua còpia; no hi ha un termini universal de 48 hores."),
    (False, "És cert: tots els servidors del món reben els canvis en un termini fix de 48 hores.",
     "No. DNS no empeny canvis als resolutors; ells tornen a preguntar quan caduca el TTL."),
    (False, "Només cal esperar quan no s'ha incrementat el serial que consulten els resolutors.",
     "No. El serial sincronitza autoritatius (primari/secundaris), no buida les memòries cau dels resolutors."),
    (False, "Cal reiniciar BIND perquè envie el nou registre a tots els resolutors d'Internet.",
     "No. Amb `reload` el servidor ja serveix la nova dada; la resta depén del TTL de les còpies.")],
   "«Propagació» = caducitat de memòries cau (TTL) + sincronització d'autoritatius si n'hi ha diversos. Per a canvis planificats es baixa el TTL abans del canvi.")

mc("UDP i TCP al port 53",
   "Per què el Security Group dels DNS ha de permetre **UDP/53 i TCP/53**?",
   [(True, "Perquè les consultes normals solen anar per UDP, però les respostes grans (truncades) i les transferències de zona usen TCP.",
     "Correcte. TCP no és només per a AXFR; també s'usa per a consultes ordinàries quan cal."),
    (False, "Perquè totes les consultes ordinàries usen UDP i TCP s'utilitza exclusivament per a AXFR.",
     "Incomplet. TCP també s'usa quan una resposta arriba truncada (`tc`) o per decisió del client."),
    (False, "No cal TCP/53: UDP transporta tant les consultes com les transferències de zona.",
     "No. Sense TCP fallarien `dig +tcp`, les respostes truncades i les transferències."),
    (False, "Perquè UDP/53 transporta les consultes IPv4 i TCP/53 les consultes IPv6.",
     "No. UDP i TCP són protocols de transport; tots dos funcionen sobre IPv4 i IPv6.")],
   "Comprova sempre els dos: `dig ... +notcp +ignore` (UDP) i `dig ... +tcp` (TCP). Que funcione un no prova l'altre.")

mc("Fitxer hosts i DNS",
   "Afegeixes `" + IP_PARE + " www.nomcognom.netsx.es` al fitxer `hosts` del teu ordinador. Quina conseqüència té?",
   [(True, "Només el teu ordinador resol eixe nom així; ni Internet ni Let's Encrypt en saben res.",
     "Correcte. El fitxer hosts és local a l'equip."),
    (False, "Es publica a Internet quan el servidor rep la pròxima consulta sobre eixe nom.",
     "No. El fitxer hosts no s'envia enlloc."),
    (False, "BIND llig el fitxer del client i incorpora automàticament el registre a la zona.",
     "No. BIND no llig el fitxer hosts del client."),
    (False, "Demostra que la delegació pública funciona perquè el navegador resol el nom.",
     "No. Precisament evita el DNS; no prova res de la delegació.")],
   "hosts: resolució local i manual. DNS: sistema distribuït i jeràrquic. Una prova amb hosts (o amb `curl --resolve`) aïlla el web, però no prova el DNS.")

# ===========================================================================
# 02. Tipus de registre
# ===========================================================================
category("02 Tipus de registre")

match("Tipus de registre i funció",
      "Relaciona cada tipus de registre amb la seua funció.",
      [("A", "Associa un nom amb una adreça IPv4"),
       ("AAAA", "Associa un nom amb una adreça IPv6"),
       ("CNAME", "Fa que un nom siga àlies d'un altre nom"),
       ("MX", "Indica el servidor que rep el correu del domini i la seua preferència"),
       ("NS", "Indica un servidor autoritatiu d'una zona o d'una delegació"),
       ("TXT", "Publica text que interpreten altres aplicacions (verificacions, ACME...)"),
       ("SOA", "Conté les dades administratives de la zona: primari, contacte, serial i temporitzadors"),
       ("PTR", "Associa una adreça (nom in-addr.arpa) amb un nom: resolució inversa")],
      "Repassa la taula de tipus de registre dels fonaments. Recorda que NS, MX, CNAME i PTR apunten a **noms**, no a IP.")

mc("Diferència entre A i AAAA",
   "Quina és la diferència entre un registre A i un registre AAAA?",
   [(True, "A conté una adreça IPv4 (32 bits) i AAAA una adreça IPv6 (128 bits).",
     "Correcte. «AAAA» perquè l'adreça és quatre vegades més llarga que la d'un A."),
    (False, "AAAA és un registre A que té més prioritat en la resposta DNS.",
     "No. No hi ha prioritat entre A i AAAA; són tipus diferents."),
    (False, "AAAA és un registre A que només retorna un servidor autoritatiu.",
     "No. L'autoritat depén del servidor (flag `aa`), no del tipus de registre."),
    (False, "AAAA agrupa quatre adreces IPv4 en un únic registre DNS.",
     "No. Per a diverses IPv4 es posen diversos registres A amb el mateix nom.")],
   "A → IPv4 (`203.0.113.10`). AAAA → IPv6 (`2001:db8::10`). Es consulten per separat: `dig nom A` i `dig nom AAAA`.")

mc("AAAA sense IPv6 funcional",
   "La teua instància no té IPv6, però publiques un AAAA per a `www`. Què pot passar?",
   [(True, "Alguns clients i validadors (per exemple, Let's Encrypt) intentaran connectar per IPv6 i fallaran.",
     "Correcte. Un AAAA incorrecte pot trencar el web i l'obtenció del certificat encara que l'A siga correcte."),
    (False, "Res: els clients sempre usen l'A si existeix.",
     "No. Molts clients prefereixen IPv6 si hi ha AAAA."),
    (False, "BIND rebutja la zona perquè no té IPv6.",
     "No. BIND no comprova si la IP és accessible; només la sintaxi."),
    (False, "L'AAAA es converteix automàticament en A.",
     "No. Són registres independents.")],
   "Publica només el que funciona. No publiques AAAA si no hi ha IPv6 operatiu.")

mc("CNAME no és una redirecció",
   "Tens `web IN CNAME www.nomcognom.netsx.es.` Quan un navegador obri `http://web.nomcognom.netsx.es`...",
   [(True, "El DNS li dona la IP de `www`, però el navegador continua demanant `Host: web.nomcognom.netsx.es` al servidor web.",
     "Correcte. CNAME només afecta la resolució; el VirtualHost i el certificat han de cobrir també `web`."),
    (False, "El navegador canvia la barra d'adreces a `www.nomcognom.netsx.es`.",
     "No. Això seria una redirecció HTTP (301/302), que configura el servidor web, no el DNS."),
    (False, "El certificat de `www` és vàlid automàticament per a `web`.",
     "No. El certificat ha d'incloure el nom que demana el navegador."),
    (False, "El DNS retorna un error perquè `web` no té A.",
     "No. El resolutor segueix el CNAME i retorna també l'A de `www`.")],
   "CNAME = àlies DNS. Redirecció = HTTP. No els confongues.")

mc("CNAME en l'àpex",
   "Per què no pots posar `@ IN CNAME www.nomcognom.netsx.es.` en la teua zona?",
   [(True, "Perquè un nom amb CNAME no pot tindre altres registres, i l'àpex ja té SOA i NS.",
     "Correcte. BIND ho rebutja amb «CNAME and other data»."),
    (False, "Perquè els CNAME només poden apuntar a noms que estiguen en altres zones.",
     "No. Poden apuntar a noms de la mateixa zona."),
    (False, "Perquè l'àpex identifica la zona però no pot contindre registres DNS.",
     "No. L'àpex té SOA, NS i pot tindre A, MX, TXT..."),
    (False, "Sí que es pot; un CNAME en l'àpex és la forma recomanada d'apuntar al web.",
     "No. Per al web sense `www` es posa un A en `@`.")],
   "Regla: si un nom té CNAME, no pot tindre res més. Per això l'àpex no pot ser CNAME.")

mc("Preferència MX",
   "La zona té `@ IN MX 20 mx2.nomcognom.netsx.es.` i `@ IN MX 10 mail.nomcognom.netsx.es.` A quin servidor s'intentarà entregar primer el correu?",
   [(True, "A `mail`, perquè la preferència menor té prioritat.",
     "Correcte. 10 va abans que 20."),
    (False, "A `mx2`, perquè 20 és major.",
     "No. En MX, el número menor guanya."),
    (False, "A tots dos alhora.",
     "No. S'intenta per ordre de preferència; valors iguals reparteixen la càrrega."),
    (False, "A l'IP del registre A de l'àpex.",
     "No. Només s'usa l'A de l'àpex si no hi ha cap MX.")],
   "MX: `preferència nom`. Menor = més prioritari. Un MX no crea bústies ni instal·la cap servidor de correu.")

mc("MX amb IP",
   "Quin d'aquests registres MX és correcte?",
   [(True, "`@ IN MX 10 mail.nomcognom.netsx.es.` (i `mail IN A ...`)",
     "Correcte: preferència, nom absolut i un A per a eixe nom."),
    (False, "`@ IN MX 10 " + IP_PARE + "`",
     "No. MX apunta a un nom, no a una IP. BIND ho interpretaria com un nom relatiu."),
    (False, "`@ IN MX mail.nomcognom.netsx.es.`",
     "No. Falta la preferència; BIND dona «not a valid number»."),
    (False, "`@ IN MX 10 web.nomcognom.netsx.es.` on `web` és un CNAME",
     "No. Un MX no pot apuntar a un CNAME; BIND avisa «is a CNAME (illegal)».")],
   "MX = preferència + nom de host amb A/AAAA propi (no CNAME, no IP).")

mc("NS apunta a nom",
   "Quina línia de delegació és correcta en el fitxer de zona del pare?",
   [(True, "`sublin IN NS dns1.sublin.nomcognom.netsx.es.`",
     "Correcte: l'NS apunta a un nom absolut."),
    (False, "`sublin IN NS " + IP_SUBLIN + "`",
     "No. NS apunta a un nom; BIND avisa «NS record ... appears to be an address» i la zona no carrega."),
    (False, "`sublin IN A " + IP_SUBLIN + "`",
     "No. Això crea un host `sublin`, no una delegació."),
    (False, "`sublin IN CNAME dns1.sublin.nomcognom.netsx.es.`",
     "No. CNAME crea un àlies, no delega autoritat.")],
   "Delegació = NS (nom del servidor) + glue (A d'eixe nom) quan el nom és dins de la zona delegada.")

mc("Usos del TXT",
   "Per a què **no** serveix un registre TXT?",
   [(True, "Per a indicar a un navegador a quina IP ha de connectar.",
     "Correcte: això és A/AAAA. TXT només publica text."),
    (False, "Per a verificar la propietat d'un domini davant un servei.",
     "Sí que és un ús habitual de TXT."),
    (False, "Per al repte DNS-01 d'ACME (`_acme-challenge`).",
     "Sí que és un ús de TXT."),
    (False, "Per a publicar un text identificatiu, com el teu nom en la pràctica.",
     "Sí que és un ús vàlid.")],
   "TXT és un contenidor de text; el significat el posa l'aplicació que el llig (SPF, verificacions, ACME...).")

mc("TXT sense cometes",
   "Escrius `faith IN TXT El significat de la vida es 42` (sense cometes) i `named-checkconf -z` no dona cap error. Què publicarà el servidor?",
   [(True, "Un TXT amb diverses cadenes separades: `\"El\" \"significat\" \"de\" \"la\" \"vida\" \"es\" \"42\"`.",
     "Correcte. Cada paraula és una cadena de text diferent. Sintàcticament és vàlid, però no és el que volies."),
    (False, "Exactament el text amb espais, igual que amb cometes.",
     "No. Sense cometes, l'espai separa cadenes."),
    (False, "Només la primera paraula, `El`.",
     "No. Es publiquen totes, però com a cadenes separades."),
    (False, "Res: el registre s'ignora.",
     "No. La zona carrega i el registre existeix.")],
   "Posa sempre el text d'un TXT entre cometes dobles. Que `named-checkconf -z` diga «loaded» no garanteix que les dades siguen les que volies: comprova-ho amb `dig`.")

mc("PTR",
   "Què és un registre PTR?",
   [(True, "Un registre, en una zona `in-addr.arpa` o `ip6.arpa`, que associa una adreça amb un nom.",
     "Correcte. S'usa en la resolució inversa."),
    (False, "El mateix registre A llegit a l'inrevés.",
     "No. La resolució inversa no busca els A al revés; consulta una altra zona."),
    (False, "Un registre que es crea automàticament en crear un A.",
     "No. En BIND, A i PTR s'administren en zones diferents i independents."),
    (False, "Un àlies d'un altre nom.",
     "No. Això és un CNAME.")],
   "Inversa: `dig -x IP` construeix el nom `d.c.b.a.in-addr.arpa` i pregunta pel PTR.")

mc("Contacte del SOA",
   "En `@ IN SOA dns1.nomcognom.netsx.es. admin.nomcognom.netsx.es. (...)`, què representa `admin.nomcognom.netsx.es.`?",
   [(True, "L'adreça de correu del responsable: `admin@nomcognom.netsx.es`.",
     "Correcte. El primer punt fa de `@` (RNAME)."),
    (False, "Un servidor DNS secundari.",
     "No. Els servidors s'indiquen amb NS."),
    (False, "El nom del servidor web d'administració.",
     "No. És un camp de contacte."),
    (False, "L'usuari de Linux que executa BIND.",
     "No. No té relació amb usuaris del sistema.")],
   "SOA: MNAME (servidor primari), RNAME (correu amb `.` en lloc de `@`), serial, refresh, retry, expire i minimum.")

mc("RNAME amb arroba",
   "Escrius el SOA com `@ IN SOA dns1.nomcognom.netsx.es. admin@nomcognom.netsx.es. (...)`. `named-checkconf -z` mostra `zone nomcognom.netsx.es/IN: loaded serial 2026120401`. Quina conclusió és correcta?",
   [(True, "La zona carrega, però el contacte publicat és incorrecte: s'ha de posar `admin.nomcognom.netsx.es.`",
     "Correcte. BIND accepta `admin@...` com a etiqueta estranya, però no representa el correu que vols."),
    (False, "Tot és correcte, perquè BIND ha carregat la zona.",
     "No. «loaded» només vol dir que la sintaxi és acceptable, no que les dades siguen les correctes."),
    (False, "La zona no s'ha carregat.",
     "No. L'eixida diu explícitament «loaded serial»."),
    (False, "BIND ha convertit l'arroba en punt automàticament.",
     "No. BIND no corregeix les teues dades.")],
   "Validar sintaxi no és validar dades. Després de `named-checkconf -z`, consulta el registre amb `dig` i revisa què es publica.")

mc("CNAME cap a una IP",
   "Escrius `web IN CNAME " + IP_PARE + "` i la zona carrega sense errors. Què passarà en consultar `web.nomcognom.netsx.es`?",
   [(True, "El CNAME apuntarà al nom `" + IP_PARE + ".nomcognom.netsx.es.`, que no existeix, i el web no resoldrà.",
     "Correcte. Sense punt final, la «IP» es tracta com un nom relatiu i s'hi afig l'origen."),
    (False, "Resoldrà a la IP " + IP_PARE + ", com un A.",
     "No. CNAME sempre conté un nom, mai una IP."),
    (False, "BIND convertirà el CNAME en A.",
     "No. BIND no canvia el tipus dels registres."),
    (False, "Donarà error al carregar la zona.",
     "No. Sintàcticament és un nom vàlid; per això és un error silenciós.")],
   "CNAME, NS, MX i PTR apunten a noms. Si vols una IP, usa A/AAAA. Comprova sempre el resultat amb `dig`.")

mc("Un nom, diverses IP",
   "Quina afirmació sobre noms i IP és correcta?",
   [(True, "Diversos noms poden apuntar a la mateixa IP i un nom pot tindre diversos A.",
     "Correcte. En la pràctica `dns1`, `www` i `mail` poden compartir l'Elastic IP."),
    (False, "Cada IP només pot tindre un nom.",
     "No. Pots tindre tants A amb la mateixa IP com vulgues."),
    (False, "Si un nom té diversos A, el DNS comprova quin servidor està viu.",
     "No. DNS no fa comprovacions de salut; és repartiment simple, no balanceig intel·ligent."),
    (False, "Si dos noms comparteixen IP, cal un CNAME obligatòriament.",
     "No. Es poden usar dos A independents.")],
   "Relació nom↔IP: molts a molts. El servidor web distingeix els noms amb el VirtualHost (`ServerName`).")

# ===========================================================================
# 03. Fitxer de zona i SOA
# ===========================================================================
category("03 Fitxer de zona i SOA")

soa_v1 = """; Versió 1
$TTL 300
@ IN SOA dns1.sublin.nomcognom.netsx.es. admin.nomcognom.netsx.es. (
    2        ; serial
    3600     ; refresh
    600      ; retry
    1209600  ; expire
    300      ; minimum
)"""
soa_v2 = """; Versió 2
$TTL 300
@ IN SOA dns1.sublin.nomcognom.netsx.es. admin.nomcognom.netsx.es. (
    26120401 ; serial
    3600     ; refresh
    600      ; retry
    1209600  ; expire
    300      ; minimum
)"""
OUT.append(
    _head("SOA amb serial 2 o 26120401")
    + esc(para("Observa aquestes dues versions del registre SOA de la zona `sublin.nomcognom.netsx.es`. "
               "L'única diferència és el número de sèrie.")
          + pre(soa_v1) + pre(soa_v2)
          + para("Quina afirmació és correcta?"))
    + " {\n"
    + "\t~" + esc(h("La versió 1 és correcta.")) + "#" + esc(h(
        "Incomplet. La versió 1 és correcta, però la 2 també ho és: el serial només ha de ser un enter de 32 bits sense signe.")) + "\n"
    + "\t~" + esc(h("La versió 2 és correcta.")) + "#" + esc(h(
        "Incomplet. La versió 2 és correcta (pot llegir-se com AAMMDDnn), però la versió 1 també: DNS no exigeix cap format de data.")) + "\n"
    + "\t=" + esc(h("Les dues versions són correctes.")) + "#" + esc(h(
        "Correcte. El serial és un número de 0 a 4294967295. El format de data és una convenció per a no perdre's, no una regla de DNS.")) + "\n"
    + "\t~" + esc(h("Les dues versions són incorrectes.")) + "#" + esc(h(
        "No. Totes dues carreguen sense problemes: `named-checkzone` donaria «loaded serial 2» i «loaded serial 26120401».")) + "\n"
    + "\t####" + esc(para(
        "El serial és un enter sense signe de 32 bits (màxim 4294967295). Els formats `AAAAMMDDnn` (`2026120401`) o `AAMMDDnn` (`26120401`) són convencions útils, però DNS no interpreta la data.\n\n"
        "El que importa és que **augmente cada vegada que modifiques la zona**, perquè els secundaris decideixen si transfereixen comparant serials.\n\n"
        "Compte: si una zona ja té `26120401` i la canvies a `2`, el secundari considerarà que la nova versió és **més antiga** i no la transferirà. Tria un esquema i mantín-lo.\n\n"
        "Un serial massa gran (`20261204011`, 11 xifres) sí que és un error: `out of range`."))
    + "\n}\n")

mc("Oblidar incrementar el serial",
   "Modifiques la zona del pare, fas `systemctl reload named` però **no** incrementes el serial. Què passa?",
   [(True, "El primari serveix les dades noves, però un secundari que compare el serial no detectarà el canvi i no transferirà la zona.",
     "Correcte. El serial és la versió que comparen els secundaris."),
    (False, "BIND rebutja carregar la zona.",
     "No. BIND carrega la zona igualment; el problema apareix en la sincronització."),
    (False, "Els resolutors d'Internet continuen veient la dada antiga per sempre.",
     "No. Els resolutors no miren el serial; quan caduca el TTL tornen a preguntar."),
    (False, "No passa res, el serial és només decoratiu.",
     "No. En una infraestructura amb secundaris és imprescindible.")],
   "Serial → sincronitza autoritatius (primari ↔ secundaris). TTL → governa les memòries cau dels resolutors. Són mecanismes diferents.")

tf("Serial i memòria cau",
   "Incrementar el serial del SOA obliga els resolutors (per exemple, el de Conselleria) a buidar la seua memòria cau i demanar la dada nova.",
   False,
   "No és cert. Els resolutors no comproven el serial: conserven la còpia fins que caduca el seu TTL.",
   "Correcte. El serial només és per als secundaris; la memòria cau depén del TTL.",
   "Si un resolutor té una dada en memòria cau, només el TTL (o la seua pròpia política) decideix quan torna a preguntar.")

mc("$TTL i MINIMUM",
   "En la zona tens `$TTL 300` i el SOA acaba en `... 1209600 3600 )`. Quina afirmació és correcta?",
   [(True, "Els registres sense TTL explícit tenen 300 s; el 3600 (MINIMUM) intervé en el TTL de les respostes negatives.",
     "Correcte. En BIND modern, `$TTL` és el TTL per defecte; MINIMUM limita la memòria cau negativa."),
    (False, "Tots els registres tenen TTL 3600 perquè el MINIMUM mana sobre `$TTL`.",
     "No. Eixe era un significat antic; avui MINIMUM s'usa per a la memòria cau negativa."),
    (False, "El 3600 és el temps entre transferències de zona.",
     "No. Això és el refresh (el segon número dels temporitzadors)."),
    (False, "`$TTL` només afecta el SOA.",
     "No. Afecta tots els registres que no indiquen un TTL propi.")],
   "TTL negatiu = mínim entre el TTL del SOA i el camp MINIMUM. Si preguntes per un nom abans de crear-lo, la resposta NXDOMAIN també es guarda en memòria cau.")

mc("Símbol @",
   "Què representa `@` en un fitxer de zona de BIND?",
   [(True, "L'origen actual de la zona (per defecte, el nom declarat en `named.conf.local`).",
     "Correcte. En la zona `nomcognom.netsx.es`, `@` és `nomcognom.netsx.es.`"),
    (False, "L'adreça de correu de l'administrador.",
     "No. En el SOA, el correu s'escriu amb punt en lloc de `@`."),
    (False, "Tots els noms de la zona (comodí).",
     "No. El comodí és `*`."),
    (False, "El servidor primari.",
     "No. El primari s'indica en el MNAME del SOA.")],
   "`@` = `$ORIGIN`. Els noms sense punt final són relatius a l'origen.")

mc("Espai inicial",
   "Tens aquesta eixida després d'editar la zona:",
   [(True, "La línia 7 comença amb un espai: BIND pren el propietari de la línia anterior i interpreta `www` com un tipus de registre.",
     "Correcte. Una línia que comença amb espai hereta el nom de l'anterior."),
    (False, "`www` no és un nom vàlid en DNS.",
     "No. `www` és vàlid; el problema és la posició."),
    (False, "Falta declarar el tipus `www` en `named.conf.options`.",
     "No. No existeix cap tipus de registre `www`."),
    (False, "Cal escriure `www` en majúscules.",
     "No. DNS no distingeix majúscules en els noms.")],
   "Els espais al principi de línia són significatius en els fitxers de zona. «unknown RR type» sol indicar un camp desplaçat.",
   code=f"""$ sudo named-checkconf -z
/etc/bind/forward.nomcognom.netsx.es:7: unknown RR type 'www'
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx.es failed: unknown class/type
zone nomcognom.netsx.es/IN: not loaded due to errors.
_default/nomcognom.netsx.es/IN: unknown class/type""",
   after="Quina és la causa més probable?")

mc("Parèntesis del SOA",
   "Per a què serveixen els parèntesis en el registre SOA?",
   [(True, "Per a escriure un mateix registre en diverses línies.",
     "Correcte. Tot el que hi ha entre parèntesis forma part del mateix registre."),
    (False, "Per a marcar valors opcionals.",
     "No. Els cinc números del SOA són obligatoris."),
    (False, "Per a indicar comentaris.",
     "No. Els comentaris comencen amb `;`."),
    (False, "Són obligatoris en tots els registres.",
     "No. Només calen quan un registre ocupa més d'una línia.")],
   "Si obris un parèntesi i no el tanques, BIND continua llegint les línies següents com a part del SOA i dona errors estranys (com «extra input text»).")

mc("Serial cap avall",
   "La zona del pare tenia el serial `2026120401` i el secundari ja l'ha transferit. Canvies la zona i poses el serial `2`. Què passarà amb el secundari?",
   [(True, "No transferirà la zona, perquè segons l'aritmètica de serials el 2 és «més antic».",
     "Correcte. El secundari només transfereix si el serial del primari és més nou."),
    (False, "Transferirà la zona perquè el serial ha canviat.",
     "No. No n'hi ha prou amb canviar: ha d'augmentar."),
    (False, "BIND no deixarà carregar la zona en el primari.",
     "No. El primari la carrega; el problema és la sincronització."),
    (False, "El secundari esborrarà la zona.",
     "No. Continuarà servint la seua còpia fins que expire.")],
   "El serial sempre ha d'augmentar. Si t'equivoques i el baixes, hi ha procediments per a recuperar-lo, però és més fàcil no fer-ho.")

match("Temporitzadors del SOA",
      "Relaciona cada camp del SOA `( 2026120401 3600 600 1209600 300 )` amb el seu significat.",
      [("`2026120401`", "Serial: versió de la zona"),
       ("`3600`", "Refresh: cada quant el secundari comprova si hi ha versió nova"),
       ("`600`", "Retry: espera abans de reintentar si el refresh falla"),
       ("`1209600`", "Expire: temps sense contactar amb el primari després del qual el secundari deixa de servir la zona"),
       ("`300`", "Minimum: TTL màxim de les respostes negatives")],
      "Refresh, retry i expire són per als secundaris. Minimum afecta la memòria cau negativa dels resolutors.")

mc("Comentaris en zona",
   "Quin caràcter inicia un comentari en un fitxer de zona de BIND?",
   [(True, "`;`", "Correcte."),
    (False, "`#`", "No. `#` és comentari en molts fitxers de Linux, però no en els fitxers de zona."),
    (False, "`//`", "No. `//` es pot usar en `named.conf`, però no en els fitxers de zona."),
    (False, "`--`", "No.")],
   "Fitxer de zona: `;`. `named.conf*`: `//`, `/* */` o `#`. No barreges les dues sintaxis.")

# ===========================================================================
# 04. named-checkconf -z
# ===========================================================================
category("04 named-checkconf i named-checkzone")

mc("Què fa -z",
   "Quina diferència hi ha entre `named-checkconf` i `named-checkconf -z`?",
   [(True, "Sense `-z` només revisa la sintaxi de `named.conf`; amb `-z` també carrega i comprova els fitxers de totes les zones primàries.",
     "Correcte. Amb `-z` veus els errors dels fitxers de zona abans de reiniciar."),
    (False, "Són iguals; `-z` només mostra més text.",
     "No. Sense `-z` un error en un fitxer de zona passa desapercebut."),
    (False, "`-z` reinicia BIND si tot està bé.",
     "No. Cap de les dues ordres reinicia el servei."),
    (False, "`-z` comprova la delegació en el pare.",
     "No. Només comprova els fitxers locals; la delegació es prova amb `dig`.")],
   "Seqüència recomanada: `sudo named-checkconf -z` → si no hi ha errors → `sudo systemctl reload named` → comprova amb `dig`.")

mc("Eixida correcta",
   "Executes `sudo named-checkconf -z` i obtens:",
   [(True, "Tot és correcte: s'han carregat la teua zona i les zones per defecte de BIND.",
     "Correcte. `localhost`, `127`, `0` i `255.in-addr.arpa` són zones que Ubuntu porta per defecte."),
    (False, "Hi ha un error, perquè apareixen zones que no has creat.",
     "No. Són zones per defecte de `named.conf.default-zones`."),
    (False, "La zona `localhost` té un error perquè el serial és 2.",
     "No. Qualsevol serial vàlid és correcte."),
    (False, "Cal esborrar les zones per defecte.",
     "No. No molesten i no s'han de tocar.")],
   "Una eixida correcta llista cada zona amb «loaded serial N». Si apareix «not loaded due to errors», hi ha un problema.",
   code="$ sudo named-checkconf -z\nzone nomcognom.netsx.es/IN: loaded serial 2026120401\n" + LOADED_TAIL,
   after="Quina interpretació és correcta?")

mc("Falta ; en options",
   "Has editat `named.conf.options` i obtens:",
   [(True, "Falta el `;` al final de la línia anterior a `dnssec-validation` (probablement `recursion no`).",
     "Correcte. BIND detecta l'error quan troba la paraula següent; la causa sol estar just abans."),
    (False, "L'opció `dnssec-validation` està mal escrita.",
     "No. El missatge diu que falta un `;` abans d'ella."),
    (False, "Cal afegir `;` després de `dnssec-validation`.",
     "No necessàriament: el problema és abans, no després."),
    (False, "L'error és en la línia 6 de la zona.",
     "No. El fitxer indicat és `named.conf.options`, no el fitxer de zona.")],
   "Llig el missatge sencer: **fitxer:línia: missatge**. «missing ';' before X» vol dir que la línia anterior a X no acaba en `;`.",
   code="$ sudo named-checkconf -z\n/etc/bind/named.conf.options:6: missing ';' before 'dnssec-validation'",
   after="On és l'error?")

mc("Error en named.conf",
   "Has afegit una zona en `named.conf.local` i obtens aquest error, que apunta a `named.conf`, fitxer que no has tocat:",
   [(True, "Falta el `;` després de la clau final `}` de la declaració de zona en `named.conf.local`; l'error es detecta en tornar a `named.conf`.",
     "Correcte. `named.conf` inclou els altres fitxers; quan acaba `named.conf.local` sense `};`, l'error apareix en la línia `include` següent."),
    (False, "`named.conf` està corromput i s'ha de reinstal·lar BIND.",
     "No. L'error ve d'un fitxer inclòs."),
    (False, "Cal esborrar la línia `include` de `named.conf`.",
     "No. Llavors BIND deixaria de llegir altres fitxers de configuració."),
    (False, "Falta un `;` al fitxer de zona.",
     "No. Els fitxers de zona no usen `;` com a terminador (és el comentari).")],
   "Els blocs de `named.conf*` acaben en `};`. Un error que apunta a un `include` sovint té l'origen al final del fitxer inclòs anterior.",
   code="$ sudo named-checkconf -z\n/etc/bind/named.conf:11: missing ';' before 'include'",
   after="Quina és la causa més probable?")

mc("NS sense punt final",
   "Obtens aquesta eixida:",
   [(True, "A l'NS li falta el punt final, i BIND ha afegit l'origen: `dns1.nomcognom.netsx.es.nomcognom.netsx.es`.",
     "Correcte. Escriu `dns1.nomcognom.netsx.es.` (amb punt) o simplement `dns1`."),
    (False, "Falta el registre A de `dns1`.",
     "No del tot: el nom que busca BIND està duplicat. L'A de `dns1` sí que existeix, però el nom de l'NS és un altre."),
    (False, "La zona està declarada dues vegades.",
     "No. Aquest seria un altre missatge («already exists»)."),
    (False, "És un avís sense importància.",
     "No. Diu «not loaded due to errors»: la zona no es serveix.")],
   "Quan veges un nom repetit (`...netsx.es.nomcognom.netsx.es`), pensa en el punt final oblidat.",
   code="""$ sudo named-checkconf -z
zone nomcognom.netsx.es/IN: NS 'dns1.nomcognom.netsx.es.nomcognom.netsx.es' has no address records (A or AAAA)
zone nomcognom.netsx.es/IN: not loaded due to errors.
_default/nomcognom.netsx.es/IN: bad zone
""" + LOADED_TAIL,
   after="Quina és la causa?")

mc("MX cap a CNAME",
   "Obtens aquesta eixida i el codi de retorn és 0:",
   [(True, "La zona carrega, però el MX apunta a un CNAME, cosa que no està permesa: cal apuntar a un nom amb A (`mail`).",
     "Correcte. És un avís que has de corregir, encara que la zona s'haja carregat."),
    (False, "Tot correcte, perquè posa «loaded serial».",
     "No. La primera línia indica un error de contingut («illegal»)."),
    (False, "La zona no s'ha carregat.",
     "No. S'ha carregat; per això és fàcil passar-ho per alt."),
    (False, "Cal eliminar el CNAME de `web`.",
     "No necessàriament: el CNAME pot existir; el que cal canviar és el destí del MX.")],
   "Llig totes les línies, no només l'última. Un missatge pot ser un avís i la zona carregar igualment. La rúbrica penalitza «MX que apunta a un CNAME».",
   code="""$ sudo named-checkconf -z
zone nomcognom.netsx.es/IN: nomcognom.netsx.es/MX 'web.nomcognom.netsx.es' is a CNAME (illegal)
zone nomcognom.netsx.es/IN: loaded serial 2026120401
""" + LOADED_TAIL,
   after="Quina interpretació és correcta?")

mc("CNAME and other data",
   "Obtens aquesta eixida:",
   [(True, "En la línia 16 has creat un altre registre per a `web`, que ja és un CNAME.",
     "Correcte. Un nom amb CNAME no pot tindre cap altre registre."),
    (False, "El CNAME apunta a un nom inexistent.",
     "No. El missatge parla d'«other data» en el mateix nom."),
    (False, "Falta el punt final al CNAME.",
     "No. Això donaria un altre tipus de problema."),
    (False, "Els CNAME no estan permesos en BIND.",
     "No. Estan permesos, però sols.")],
   "«CNAME and other data» → el nom té CNAME i un altre registre (A, MX, TXT...). Tria: o és àlies, o té dades pròpies.",
   code="""$ sudo named-checkconf -z
dns_master_load: /etc/bind/forward.nomcognom.netsx.es:16: web.nomcognom.netsx.es: CNAME and other data
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx.es failed: CNAME and other data
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Què has fet?")

mc("File not found",
   "Obtens aquesta eixida:",
   [(True, "El nom del fitxer en la directiva `file` de `named.conf.local` no coincideix amb el fitxer real (`forward.nomcognom.netsx` en lloc de `forward.nomcognom.netsx.es`).",
     "Correcte. Copia el camí exacte o comprova'l amb `ls -l`."),
    (False, "El fitxer de zona té un error de sintaxi.",
     "No. BIND ni tan sols l'ha pogut obrir."),
    (False, "Cal crear el directori `/etc/bind`.",
     "No. El directori existeix; el que no existeix és eixe fitxer."),
    (False, "És normal la primera vegada; BIND el crearà.",
     "No. Per a una zona primària el fitxer l'has de crear tu.")],
   "Si una zona no carrega, el servidor respondrà SERVFAIL per a eixa zona. Comprova camí, nom i permisos.",
   code="""$ sudo named-checkconf -z
_default/nomcognom.netsx.es/IN: file not found
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx failed: file not found
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quina és la causa?")

mc("Serial out of range",
   "Obtens aquesta eixida:",
   [(True, "El serial té 11 xifres i supera el màxim de 32 bits (4294967295).",
     "Correcte. Has afegit una xifra de més: `2026120401` és vàlid; `20261204011`, no."),
    (False, "El serial ha de tindre exactament 10 xifres.",
     "No. `2` o `26120401` també són vàlids; només hi ha un màxim."),
    (False, "El serial no pot començar per 2.",
     "No."),
    (False, "Falta el `$TTL`.",
     "No. El missatge indica el valor exacte que falla.")],
   "«near 'X': out of range» → el valor X és massa gran per al camp. El serial és un enter sense signe de 32 bits.",
   code="""$ sudo named-checkconf -z
dns_rdata_fromtext: /etc/bind/forward.nomcognom.netsx.es:2: near '20261204011': out of range
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx.es failed: out of range
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quin és el problema?")

mc("Parèntesi sense tancar",
   "Aquesta és la teua zona i l'eixida de la comprovació:",
   [(True, "Falta tancar el parèntesi del SOA; BIND continua llegint la línia següent com si fora part del SOA.",
     "Correcte. «extra input text» apareix perquè `@ IN NS ...` no encaixa dins del SOA."),
    (False, "La línia de l'NS està mal escrita.",
     "No. L'NS és correcte; BIND l'ha llegit en un context equivocat."),
    (False, "Sobren números en el SOA.",
     "No. Hi ha els cinc necessaris."),
    (False, "Cal posar el SOA en una sola línia obligatòriament.",
     "No. Es pot repartir en diverses línies si tanques el parèntesi.")],
   "Un error pot detectar-se en una línia posterior a la causa. Mira també les línies anteriors.",
   code="""$TTL 300
@ IN SOA dns1.nomcognom.netsx.es. admin.nomcognom.netsx.es. (
    2026120401 3600 600 1209600 300

@      IN NS  dns1.nomcognom.netsx.es.
...

$ sudo named-checkconf -z
dns_rdata_fromtext: /etc/bind/forward.nomcognom.netsx.es:3: near '@': extra input text
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx.es failed: extra input text
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quin és l'error?")

mc("Falta el glue",
   "Després d'afegir la delegació de `sublin` en el pare, obtens:",
   [(True, "La zona carrega, però falta el registre `dns1.sublin IN A IP_SUBLIN` (glue); ningú no podrà trobar el servidor de `sublin`.",
     "Correcte. El nom de l'NS és dins de la zona delegada: sense glue hi ha una dependència circular."),
    (False, "Tot correcte: posa «loaded serial».",
     "No. El missatge diu explícitament que falta el glue REQUIRED."),
    (False, "Cal crear el glue en la zona `sublin`, no en el pare.",
     "No. El glue ha d'estar en el pare (i l'A també en el fill, amb la mateixa IP)."),
    (False, "Cal canviar l'NS per la IP de `sublin`.",
     "No. NS sempre apunta a un nom.")],
   "Delegació completa en el pare: `sublin IN NS dns1.sublin.nomcognom.netsx.es.` + `dns1.sublin IN A IP_SUBLIN`. Incrementa el serial i fes `reload`.",
   code="""$ sudo named-checkconf -z
zone nomcognom.netsx.es/IN: sublin.nomcognom.netsx.es/NS 'dns1.sublin.nomcognom.netsx.es' has no REQUIRED GLUE address records (A or AAAA)
zone nomcognom.netsx.es/IN: loaded serial 2026120401
""" + LOADED_TAIL,
   after="Quina interpretació és correcta?")

mc("Bad dotted quad",
   "Obtens aquesta eixida:",
   [(True, "La IP de la línia 7 no és una IPv4 vàlida (300 > 255).",
     "Correcte. Cada octet va de 0 a 255."),
    (False, "Falta el punt final a la IP.",
     "No. Les IP no porten punt final."),
    (False, "Cal escriure la IP entre cometes.",
     "No."),
    (False, "És una IPv6 i s'ha de posar en un AAAA.",
     "No en aquest cas: és una IPv4 amb un octet fora de rang.")],
   "«bad dotted quad» → el valor d'un A no és una IPv4 vàlida. Si hi has posat una IPv6, usa AAAA.",
   code="""$ sudo named-checkconf -z
dns_rdata_fromtext: /etc/bind/forward.nomcognom.netsx.es:7: near '203.0.113.300': bad dotted quad
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx.es failed: bad dotted quad
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quina és la causa?")

mc("IPv6 en un A",
   "Obtens aquesta eixida:",
   [(True, "Has posat una adreça IPv6 en un registre A; havia de ser un AAAA.",
     "Correcte. A només admet IPv4."),
    (False, "BIND no admet IPv6.",
     "No. L'admet amb registres AAAA."),
    (False, "L'adreça IPv6 està mal escrita.",
     "No. `2001:db8::10` és una IPv6 vàlida."),
    (False, "Cal activar `listen-on-v6`.",
     "No. Això controla on escolta BIND, no el contingut de la zona.")],
   "A → IPv4, AAAA → IPv6. I recorda: no publiques AAAA si no tens IPv6 funcional.",
   code="""$ sudo named-checkconf -z
dns_rdata_fromtext: /etc/bind/forward.nomcognom.netsx.es:7: near '2001:db8::10': bad dotted quad
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx.es failed: bad dotted quad
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quina és la causa?")

mc("Zona duplicada",
   "Obtens aquesta eixida:",
   [(True, "Has declarat dues vegades la mateixa zona en `named.conf.local` (línies 1 i 6).",
     "Correcte. Cada zona només es pot declarar una vegada en la mateixa vista."),
    (False, "El fitxer de zona està duplicat en el disc.",
     "No. El problema és en la configuració, no en el fitxer de zona."),
    (False, "Cal reiniciar BIND per esborrar la zona antiga.",
     "No. Cal esborrar la declaració duplicada."),
    (False, "És normal quan hi ha subzones.",
     "No. Les subzones són zones diferents, amb noms diferents.")],
   "Típic en copiar i enganxar blocs. El missatge indica la línia de la segona declaració i la de la primera.",
   code="""$ sudo named-checkconf -z
/etc/bind/named.conf.local:6: zone 'nomcognom.netsx.es': already exists previous definition: /etc/bind/named.conf.local:1""",
   after="Quina és la causa?")

mc("Paraula inesperada",
   "Obtens aquesta eixida:",
   [(True, "En la línia 2 has escrit malament el tipus de zona: ha de ser `primary` (o l'antic `master`).",
     "Correcte. «'X' unexpected» indica una paraula que BIND no esperava en eixa posició."),
    (False, "Falta un `;`.",
     "No. El missatge seria «missing ';'»."),
    (False, "La zona primària s'ha de declarar en `named.conf.options`.",
     "No. Les zones es declaren en `named.conf.local`."),
    (False, "Cal instal·lar el paquet `bind9-primari`.",
     "No existeix.")],
   "Valors vàlids de `type`: `primary` (`master`), `secondary` (`slave`), `forward`, `stub`, `hint`...",
   code="""$ sudo named-checkconf -z
/etc/bind/named.conf.local:2: 'primari' unexpected""",
   after="Quina és la causa?")

mc("Sense $TTL",
   "Obtens aquesta eixida:",
   [(True, "Falta la directiva `$TTL`; és un avís i BIND usa el MINIMUM del SOA com a TTL per defecte.",
     "Correcte. Afig `$TTL 300` al principi del fitxer per a controlar-lo tu."),
    (False, "La zona no s'ha carregat.",
     "No. Diu «loaded serial»."),
    (False, "Cal afegir el TTL a cada registre obligatòriament.",
     "No. És més pràctic posar `$TTL` una vegada."),
    (False, "El SOA no té camp MINIMUM.",
     "No. El té; per això BIND l'usa.")],
   "Avís ≠ error, però indica que un valor no és el que esperes. Corregeix-lo.",
   code="""$ sudo named-checkconf -z
/etc/bind/forward.nomcognom.netsx.es:1: no TTL specified; using SOA MINTTL instead
zone nomcognom.netsx.es/IN: loaded serial 2026120401""",
   after="Quina interpretació és correcta?")

mc("Dades fora de zona",
   "Obtens aquesta eixida:",
   [(True, "La línia 16 conté un nom que no pertany a la zona; BIND l'ignora.",
     "Correcte. No pots publicar `www.google.com` des de la teua zona."),
    (False, "Has segrestat `www.google.com` per a tot Internet.",
     "No. BIND ignora la dada i, a més, no tens autoritat sobre `google.com`."),
    (False, "La zona no s'ha carregat.",
     "No. Ha carregat ignorant eixa línia."),
    (False, "Falta el punt final de `www.google.com`.",
     "No. Precisament té punt final i per això és un nom absolut fora de la zona.")],
   "Un fitxer de zona només pot contindre noms dins del seu origen. Si un nom absolut no acaba en el teu domini, és «out-of-zone».",
   code="""$ sudo named-checkconf -z
/etc/bind/forward.nomcognom.netsx.es:16: ignoring out-of-zone data (www.google.com)
zone nomcognom.netsx.es/IN: loaded serial 2026120401""",
   after="Què vol dir?")

mc("ACL indefinida",
   "Per a autoritzar l'AXFR de la zona del pare a un servidor secundari has escrit `allow-transfer { sublin; };` i obtens:",
   [(True, "BIND interpreta `sublin` com el nom d'una ACL que no existeix; has de posar la IP (`" + IP_SUBLIN + ";`) o definir l'ACL amb `acl`.",
     "Correcte. Dins de les llistes d'adreces, una paraula és el nom d'una ACL."),
    (False, "`allow-transfer` no existeix en BIND 9.18.",
     "No. Existeix i és l'opció que controla l'AXFR."),
    (False, "Cal posar el nom complet `dns1.sublin.nomcognom.netsx.es`.",
     "No. Les ACL no admeten noms de host; usen IP o xarxes."),
    (False, "Cal reiniciar BIND perquè carregue la zona secundària.",
     "No. És un error de configuració.")],
   "Opcions vàlides: `allow-transfer { " + IP_SUBLIN + "; };` o `acl sublin { " + IP_SUBLIN + "; };` i després `allow-transfer { sublin; };`. Una delegació de subzona no requereix una transferència AXFR del pare.",
   code="""$ sudo named-checkconf -z
/etc/bind/named.conf.options:4: undefined ACL 'sublin'
/etc/bind/named.conf.options:4: undefined ACL 'sublin'
/etc/bind/named.conf.options:4: undefined ACL 'sublin'""",
   after="Quina és la causa?")

mc("NS sense A",
   "Obtens aquesta eixida:",
   [(True, "No existeix el registre A de `dns1` en la zona.",
     "Correcte. Si l'NS és dins de la zona, BIND exigeix que tinga adreça."),
    (False, "L'NS no té punt final.",
     "No. El nom apareix correcte, sense duplicar l'origen."),
    (False, "Cal posar un AAAA obligatòriament.",
     "No. N'hi ha prou amb un A."),
    (False, "El servidor no té connexió a Internet.",
     "No. És una comprovació del fitxer local.")],
   "Compara amb l'error de l'NS sense punt: ací el nom és correcte, però falta l'A.",
   code="""$ sudo named-checkconf -z
_default/nomcognom.netsx.es/IN: bad zone
zone nomcognom.netsx.es/IN: NS 'dns1.nomcognom.netsx.es' has no address records (A or AAAA)
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quina és la causa?")

mc("Zona sense NS",
   "Obtens aquesta eixida:",
   [(True, "La zona no té cap registre NS en l'àpex (potser està comentat amb `;`).",
     "Correcte. Tota zona necessita SOA i almenys un NS."),
    (False, "Falta el glue en el pare.",
     "No. Això és la delegació; ací falta l'NS dins de la teua zona."),
    (False, "Cal declarar l'NS en `named.conf.local`.",
     "No. L'NS va en el fitxer de zona."),
    (False, "És un avís; la zona funciona.",
     "No. Diu «not loaded due to errors».")],
   "Mínim d'una zona: `$TTL`, SOA, NS i l'A del servidor de noms si és dins de la zona.",
   code="""$ sudo named-checkconf -z
zone nomcognom.netsx.es/IN: has no NS records
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quina és la causa?")

mc("NS amb IP",
   "Obtens aquesta eixida:",
   [(True, "Has posat una IP com a destí de l'NS; ha de ser un nom (`dns1.nomcognom.netsx.es.`).",
     "Correcte. BIND fins i tot t'ho suggereix: «appears to be an address»."),
    (False, "La IP no és vàlida.",
     "No. La IP és vàlida, però en el lloc equivocat."),
    (False, "Cal afegir un punt final a la IP.",
     "No. Seguiria sent incorrecte: NS ha de contindre un nom."),
    (False, "Falta el registre PTR de la IP.",
     "No. El PTR no té cap relació amb aquest error.")],
   "NS, MX, CNAME → nom. Si hi poses una IP sense punt, BIND hi afig l'origen i resulta un nom absurd (`203.0.113.10.nomcognom.netsx.es`).",
   code="""$ sudo named-checkconf -z
/etc/bind/forward.nomcognom.netsx.es:5: NS record '203.0.113.10' appears to be an address
_default/nomcognom.netsx.es/IN: bad zone
zone nomcognom.netsx.es/IN: NS '203.0.113.10.nomcognom.netsx.es' has no address records (A or AAAA)
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quina és la causa?")

mc("MX sense preferència",
   "Obtens aquesta eixida:",
   [(True, "El MX de la línia 10 no té preferència: BIND esperava un número abans del nom.",
     "Correcte. Ha de ser `@ IN MX 10 mail.nomcognom.netsx.es.`"),
    (False, "El nom `mail` no existeix.",
     "No. El missatge diu que s'esperava un número."),
    (False, "MX no admet noms absoluts.",
     "No. Els admet i és recomanable."),
    (False, "La línia 10 té un TTL incorrecte.",
     "No.")],
   "«not a valid number» → falta (o sobra) un camp numèric. En MX, la preferència és obligatòria.",
   code="""$ sudo named-checkconf -z
dns_rdata_fromtext: /etc/bind/forward.nomcognom.netsx.es:10: near 'mail.nomcognom.netsx.es.': not a valid number
zone nomcognom.netsx.es/IN: loading from master file /etc/bind/forward.nomcognom.netsx.es failed: not a valid number
zone nomcognom.netsx.es/IN: not loaded due to errors.""",
   after="Quina és la causa?")

mc("Checkconf correcte però no resol",
   "`sudo named-checkconf` (sense `-z`) no mostra res, reinicies BIND i la zona respon SERVFAIL. Què és el més probable?",
   [(True, "Hi ha un error en el fitxer de zona que `named-checkconf` sense `-z` no comprova.",
     "Correcte. Executa `named-checkconf -z` o `named-checkzone` i revisa `journalctl -u named`."),
    (False, "BIND té un error intern i cal reinstal·lar-lo.",
     "No. Primer descarta errors en les teues zones."),
    (False, "El Security Group bloqueja el port 53.",
     "No. Si el bloquejara, no rebries cap resposta (temps esgotat), no un SERVFAIL."),
    (False, "Falta esperar la propagació.",
     "No. El servidor és local i autoritatiu; no hi ha res a propagar.")],
   "Que BIND arranque no vol dir que totes les zones s'hagen carregat. Si una zona falla, BIND continua funcionant amb les altres i respon SERVFAIL per a la que falla.")

# ===========================================================================
# 05. dig
# ===========================================================================
category("05 Diagnòstic amb dig i nslookup")

mc("Resposta autoritativa",
   "Observa aquesta eixida:",
   [(True, "És una resposta autoritativa (`aa`) correcta: `www` resol a " + IP_PARE + ".",
     "Correcte. `status: NOERROR`, `aa` i el registre en ANSWER."),
    (False, "No és autoritativa perquè no apareix `ra`.",
     "No. `ra` indica que el servidor ofereix recursió, cosa que no volem en un autoritatiu."),
    (False, "És un error perquè hi ha secció AUTHORITY.",
     "No. L'autoritatiu afig els seus NS a AUTHORITY i el glue a ADDITIONAL."),
    (False, "La resposta ve d'una memòria cau.",
     "No. Una resposta de memòria cau no porta `aa`.")],
   "Flags: `qr` resposta, `aa` autoritativa, `rd` recursió demanada, `ra` recursió disponible, `tc` truncada. Comprova sempre `status` i `flags`.",
   code=DIG_A_AA, after="Quina interpretació és correcta?")

mc("WARNING recursion requested",
   "Consultes el teu autoritatiu sense `+norecurse` i obtens:",
   [(True, "És normal: `dig` demana recursió per defecte (`rd`) i el servidor, que té `recursion no`, avisa que no l'ofereix. La resposta és vàlida i autoritativa.",
     "Correcte. Usa `+norecurse` per a consultar autoritatius i evitar l'avís."),
    (False, "El servidor està mal configurat: hauria d'oferir recursió.",
     "No. En AWS volem precisament que no l'oferisca."),
    (False, "La resposta no és fiable.",
     "No. Té `aa` i NOERROR."),
    (False, "Cal activar `recursion yes` per a eliminar l'avís.",
     "No. Seria convertir el servidor en un resolutor obert.")],
   "`+norecurse` no buida cap memòria cau: només demana al servidor que no faça recursió.",
   code=DIG_A_RD, after="Què significa l'avís?")

mc("NXDOMAIN",
   "Obtens aquesta resposta:",
   [(True, "El nom `wwww.nomcognom.netsx.es` no existeix en la zona; l'autoritatiu ho afirma (`aa`) i adjunta el SOA.",
     "Correcte. Revisa l'ortografia: has escrit `wwww`."),
    (False, "El servidor no està funcionant.",
     "No. Ha respost, i amb autoritat."),
    (False, "El registre existeix però no és de tipus A.",
     "No. Això seria NOERROR sense resposta (NODATA)."),
    (False, "Cal obrir el port TCP/53.",
     "No. Hi ha resposta; no és un problema de xarxa.")],
   "NXDOMAIN = el nom no existeix. El SOA de la secció AUTHORITY indica quant de temps pot guardar-se la resposta negativa en memòria cau.",
   code=DIG_NX, after="Quina interpretació és correcta?")

mc("NODATA",
   "Obtens aquesta resposta:",
   [(True, "El nom `www` existeix però no té cap registre AAAA (NODATA).",
     "Correcte. `NOERROR` amb `ANSWER: 0` i el SOA en AUTHORITY."),
    (False, "El nom `www` no existeix.",
     "No. Seria NXDOMAIN."),
    (False, "El servidor està caigut.",
     "No. Ha respost amb autoritat."),
    (False, "La resposta és una referència a un altre servidor.",
     "No. Una referència portaria NS en AUTHORITY, sense `aa`, no el SOA.")],
   "NOERROR no sempre vol dir «hi ha resposta». Mira el comptador ANSWER i la secció AUTHORITY.",
   code=DIG_NODATA, after="Quina interpretació és correcta?")

mc("REFUSED per a un nom extern",
   "Per a l'evidència E08 obtens:",
   [(True, "Correcte per a la pràctica: el teu autoritatiu rebutja resoldre noms aliens perquè té la recursió desactivada.",
     "Exacte. És l'evidència que demostra que no és un resolutor obert."),
    (False, "Error: el servidor no té accés a Internet.",
     "No. REFUSED és una decisió de política, no un problema de connectivitat."),
    (False, "Error: cal afegir `forwarders` cap a 8.8.8.8.",
     "No. Un autoritatiu públic no ha de resoldre noms aliens."),
    (False, "Error: `www.google.com` no existeix.",
     "No. Seria NXDOMAIN, i aquest servidor ni ho ha comprovat.")],
   "REFUSED = el servidor ha rebut la consulta, però la seua política no li permet respondre-la (recursió, `allow-query`, zona no servida).",
   code=DIG_REFUSED, after="Quina interpretació és correcta?")

mc("Referència del pare",
   "Per a l'evidència E09 consultes el pare per un nom de `subwin`:",
   [(True, "És una referència correcta: el pare no és autoritatiu per a `subwin` i indica l'NS delegat i el seu glue.",
     "Correcte. No hi ha `aa`, ANSWER està buida, AUTHORITY té l'NS i ADDITIONAL el glue."),
    (False, "Error: falta la resposta en ANSWER.",
     "No. El pare no ha de saber la IP de `www.subwin`; només on preguntar."),
    (False, "Error: falta el flag `aa`.",
     "No. En una referència el pare no és autoritatiu per al nom demanat."),
    (False, "Error: el pare ha de reenviar la consulta a `subwin`.",
     "No. Amb `+norecurse` i `recursion no`, el pare només dona la referència.")],
   "Delegació correcta = AUTHORITY amb NS + ADDITIONAL amb glue i la IP del glue coincideix amb l'Elastic IP del fill.",
   code=DIG_REFERRAL, after="Quina interpretació és correcta?")

mc("SERVFAIL d'un autoritatiu",
   "Consultes el teu servidor i obtens:",
   [(True, "El servidor té la zona declarada però no l'ha pogut carregar; cal revisar `named-checkconf -z` i els registres del servei.",
     "Correcte. En aquest cas, la zona tenia un `bad dotted quad` i no s'havia carregat."),
    (False, "El nom no existeix.",
     "No. Això seria NXDOMAIN."),
    (False, "El Security Group bloqueja la consulta.",
     "No. Hi ha hagut resposta; el bloqueig donaria temps esgotat."),
    (False, "La recursió està desactivada.",
     "No. Això donaria REFUSED, no SERVFAIL.")],
   "SERVFAIL = el servidor no ha pogut completar la consulta. En un autoritatiu sovint és una zona que no s'ha carregat; en un resolutor, problemes de delegació, servidors inaccessibles o DNSSEC.",
   code=DIG_SERVFAIL, after="Què és el més probable?")

mc("AXFR denegat",
   "Des d'una instància d'AWS que **no** està autoritzada fas:",
   [(True, "La transferència ha estat rebutjada: és el resultat esperat des d'una IP no autoritzada.",
     "Correcte. Ho controla `allow-transfer` (global o de la zona)."),
    (False, "El servidor està caigut.",
     "No. dig ha contactat amb el servidor; si no, diria «no servers could be reached»."),
    (False, "Cal fer l'AXFR per UDP.",
     "No. L'AXFR sempre va per TCP."),
    (False, "La zona està buida.",
     "No. Una zona buida no carregaria (li faltarien SOA i NS).")],
   "Prova sempre els dos casos: AXFR permés des de la IP autoritzada i denegat des de qualsevol altra.",
   code=DIG_AXFR_NO, after="Quina interpretació és correcta?")

mc("AXFR permés",
   "Des de la instància `sublin` (" + IP_SUBLIN + ") obtens:",
   [(True, "L'AXFR funciona: el SOA apareix al principi i al final, i s'ha fet per TCP.",
     "Correcte. El SOA repetit marca l'inici i el final de la transferència."),
    (False, "Error: el SOA està duplicat en la zona.",
     "No. És el format normal d'una AXFR."),
    (False, "És perillós: qualsevol pot veure la zona.",
     "No necessàriament: només si `allow-transfer` ho permet a tothom. Comprova també la denegació."),
    (False, "S'ha fet per UDP.",
     "No. La línia SERVER indica (TCP).")],
   "AXFR = còpia completa de la zona per TCP/53. L'origen que veu el servidor és l'IP des de la qual fas la prova (Elastic IP o IP privada dins de la VPC).",
   code=DIG_AXFR_OK, after="Quina interpretació és correcta?")

mc("Connection refused",
   "Des d'una altra instància d'AWS obtens:",
   [(True, "La màquina és accessible, però ningú escolta en el port 53 (BIND aturat o `listen-on` incorrecte).",
     "Correcte. «connection refused» vol dir que l'equip ha respost que el port està tancat."),
    (False, "El Security Group descarta el trànsit.",
     "No. Un Security Group descarta en silenci: donaria «timed out»."),
    (False, "La zona no existeix.",
     "No. Seria una resposta DNS (REFUSED o SERVFAIL), no un error de comunicació."),
    (False, "Cal esperar la propagació DNS.",
     "No. No hi ha cap resolució pendent: és una connexió directa a una IP.")],
   "Comprova en el servidor: `systemctl status named`, `ss -lunp | grep :53` i `ss -ltnp | grep :53`.",
   code=DIG_REFUSED_CONN, after="Què és el més probable?")

mc("Timed out",
   "Des del teu ordinador de l'aula, connectat a la xarxa de Conselleria, obtens:",
   [(True, "El temps esgotat no identifica la causa. Cal repetir la prova des d'una altra xarxa, per exemple una instància d'AWS.",
     "Correcte. Pot haver-hi filtratge o un altre problema de xarxa; comprova també el servei i el tallafoc."),
    (False, "El nom no existeix (NXDOMAIN).",
     "No. Un NXDOMAIN és una resposta; açò és absència de resposta."),
    (False, "El Security Group de la instància bloqueja el port 53.",
     "És una possibilitat, però aquesta prova no permet assegurar-ho. Repeteix-la des d'una EC2 i revisa la configuració."),
    (False, "Cal augmentar `+time` fins que responga.",
     "Pot ajudar en xarxes lentes, però no és el diagnòstic.")],
   "Temps esgotat = possible filtratge o problema de xarxa, però no diu on. En proves de l'aula s'ha observat que la xarxa de Conselleria pot interceptar consultes amb servidor explícit; comprova si continua passant i contrasta el resultat des d'AWS.",
   code=DIG_TIMEOUT, after="Quina interpretació és correcta?")

mc("UDP sí, TCP no",
   "Obtens aquestes dues eixides consecutives:",
   [(True, "UDP/53 està obert però TCP/53 està filtrat (Security Group o tallafoc).",
     "Correcte. Afig la regla TCP/53 al SG i, si està actiu, a UFW."),
    (False, "BIND no admet TCP.",
     "No. BIND escolta per UDP i TCP."),
    (False, "És normal: TCP només s'usa per a AXFR.",
     "No. TCP és necessari també per a consultes; la pràctica exigeix les dues."),
    (False, "La zona no s'ha carregat.",
     "No. La consulta UDP ha rebut una resposta autoritativa.")],
   "Que funcione UDP no prova que funcione TCP. Per això l'evidència E08 demana totes dues.",
   code=DIG_TIMEOUT_TCP, after="Quin és el diagnòstic?")

mc("+short",
   "Per què no és una bona evidència `dig www.nomcognom.netsx.es +short` → `" + IP_PARE + "`?",
   [(True, "Perquè amaga l'estat, els flags (`aa`), el servidor consultat i les seccions.",
     "Correcte. Per a una evidència cal la resposta completa."),
    (False, "Perquè `+short` sempre dona IP antigues.",
     "No. Mostra la mateixa resposta, però retallada."),
    (False, "Perquè no funciona per UDP.",
     "No."),
    (False, "Perquè només funciona amb IPv6.",
     "No.")],
   "`+short` és pràctic per a scripts. En una evidència no es veu si la resposta és autoritativa, de quin servidor ve ni si és NODATA (eixida buida).")

mc("Lectura d'un CNAME",
   "Consultes l'A de `web`:",
   [(True, "`web` és un àlies de `www`; el servidor retorna el CNAME i també l'A de `www`.",
     "Correcte. ANSWER té 2 registres: el CNAME i l'A del destí."),
    (False, "`web` té dos registres A.",
     "No. Un és CNAME."),
    (False, "Error: un CNAME no pot aparéixer en una consulta A.",
     "No. El servidor retorna el CNAME i el segueix si el destí és en la mateixa zona."),
    (False, "El navegador serà redirigit a `www`.",
     "No. El CNAME no és una redirecció HTTP.")],
   "En una evidència de CNAME (E07) ha d'aparéixer el registre CNAME i el destí ha de resoldre.",
   code=DIG_CNAME, after="Quina interpretació és correcta?")

mc("Lectura d'un MX",
   "Consultes el MX de la zona:",
   [(True, "El correu es lliura a `mail.nomcognom.netsx.es` (preferència 10); el servidor afig l'A de `mail` a ADDITIONAL.",
     "Correcte. Aquesta resposta és una bona evidència per al criteri f)."),
    (False, "El MX apunta a la IP " + IP_PARE + ".",
     "No. Apunta a un nom; la IP és l'A d'eixe nom."),
    (False, "Hi ha 3 servidors de correu.",
     "No. ADDITIONAL té 3 entrades, però només hi ha un MX."),
    (False, "El MX és incorrecte perquè `mail` i `dns1` tenen la mateixa IP.",
     "No. Poden compartir IP.")],
   "Comprova que el nom del MX té el seu A i que no és un CNAME.",
   code=DIG_MX, after="Quina interpretació és correcta?")

mc("Què prova dig @IP",
   "`dig @" + IP_SUBLIN + " www.sublin.nomcognom.netsx.es A +norecurse` respon bé amb `aa`. Què has demostrat?",
   [(True, "Que el servidor `sublin` serveix el registre; no que la delegació des del pare funcione.",
     "Correcte. En indicar `@IP` evites el descobriment del servidor."),
    (False, "Que tot Internet ja pot resoldre el nom.",
     "No. Falta comprovar la referència del pare, `+trace` i un resolutor públic."),
    (False, "Que el glue del pare és correcte.",
     "No. No has preguntat al pare."),
    (False, "Res, perquè `+norecurse` invalida la prova.",
     "No. És la manera correcta de consultar un autoritatiu.")],
   "Seqüència: autoritatiu directe (E07) → referència del pare (E09) → `+trace` i resolutor públic (E10).")

mc("Per a què serveix +trace",
   "Què fa `dig +trace www.subwin.nomcognom.netsx.es A`?",
   [(True, "Segueix les referències des de l'arrel (`.` → `es.` → `netsx.es.` → pare → `subwin`) i mostra qui respon en cada pas.",
     "Correcte. És la millor evidència de la cadena de delegació."),
    (False, "Mostra el camí de xarxa (routers) fins al servidor DNS.",
     "No. Això és `traceroute`."),
    (False, "Consulta el resolutor configurat i mostra la seua memòria cau.",
     "No. `+trace` fa les consultes iteratives des de la teua màquina."),
    (False, "Fa una transferència de zona.",
     "No. Això és AXFR.")],
   "`+trace` necessita eixida DNS directa a Internet. En xarxes amb filtratge (com la de Conselleria) pot fallar; fes-lo des d'una instància d'AWS.")

mc("Non-authoritative answer",
   "Amb `nslookup` obtens:",
   [(True, "La resposta ve de la memòria cau d'un resolutor; pot ser perfectament correcta.",
     "Correcte. «Non-authoritative» indica qui respon, no si la dada és bona."),
    (False, "La dada és falsa.",
     "No. Només vol dir que el servidor que respon no és l'autoritatiu."),
    (False, "La delegació està mal feta.",
     "No. És el missatge normal en consultar un resolutor."),
    (False, "Cal reiniciar el servidor DNS.",
     "No.")],
   "Per a veure la dada de l'autoritatiu: `dig @IP_AUTORITATIU nom TXT +norecurse` (o `nslookup -type=TXT nom IP_AUTORITATIU`). Si la xarxa de l'aula intercepta les consultes amb servidor explícit, contrasta-les des d'una instància d'AWS.",
   code=NSLOOKUP, after="Què significa «Non-authoritative answer»?")

mc("Accents en TXT",
   "Canvies el TXT a «Se perdió en su propio museo» i `dig` mostra:",
   [(True, "És correcte: `\\195\\179` són els dos octets UTF-8 de la «ó» escrits en decimal.",
     "Correcte. `dig` mostra en decimal els octets que no són ASCII imprimible."),
    (False, "El text s'ha corromput en el servidor.",
     "No. Les dades són correctes; és la forma de mostrar-les."),
    (False, "Windows DNS no admet accents.",
     "No. El text s'ha emmagatzemat bé."),
    (False, "Cal escriure el TXT en base64.",
     "No.")],
   "Llig les eixides abans de concloure que hi ha un error. 0xC3 0xB3 = 195 179 = «ó» en UTF-8.",
   code=FAITH_AUT, after="Què vol dir `\\195\\179`?")

mc("dig -x",
   "Quin nom consulta realment `dig -x " + IP_PARE + "`?",
   [(True, "`10.113.0.203.in-addr.arpa.` de tipus PTR.",
     "Correcte. Els octets s'inverteixen i s'afig `in-addr.arpa.`"),
    (False, "`203.0.113.10.in-addr.arpa.` de tipus A.",
     "No. L'ordre s'inverteix i el tipus és PTR."),
    (False, "Busca tots els A que tenen eixa IP.",
     "No. DNS no pot fer cerques inverses sobre els A."),
    (False, "`" + IP_PARE + "` de tipus PTR en la teua zona.",
     "No. La resolució inversa usa l'arbre `in-addr.arpa`.")],
   "La zona inversa és independent de la directa. L'autoritat sobre `in-addr.arpa` d'una IP pública és del propietari de la xarxa (AWS), no teua.")

mc("Flag tc",
   "En una resposta UDP apareix el flag `tc`. Què vol dir?",
   [(True, "La resposta s'ha truncat perquè no cabia; el client hauria de repetir per TCP.",
     "Correcte. Per això cal TCP/53 obert."),
    (False, "La resposta és de confiança (trusted).",
     "No."),
    (False, "S'ha usat TCP.",
     "No. Indica que caldria usar-lo."),
    (False, "El TTL ha caducat.",
     "No.")],
   "Amb `+notcp +ignore` dig no reintenta per TCP i pots veure el `tc`. Sense `+ignore`, dig repeteix automàticament per TCP.")

mc("TTL que baixa",
   "Fas la mateixa consulta al resolutor amb 25 segons de diferència:",
   [(True, "La resposta ve de la memòria cau del resolutor; el TTL indica quants segons li queden a eixa còpia.",
     "Correcte. 3600 → 3575 en 25 s. No hi ha `aa`: no és l'autoritatiu."),
    (False, "L'autoritatiu ha canviat el TTL.",
     "No. L'autoritatiu sempre respon amb el TTL configurat (3600)."),
    (False, "El registre s'esborrarà en 3575 segons de l'autoritatiu.",
     "No. Només caduca la còpia del resolutor."),
    (False, "És un error del resolutor.",
     "No. És el funcionament normal de la memòria cau.")],
   "TTL constant + `aa` → autoritatiu. TTL que baixa sense `aa` → còpia en memòria cau d'un resolutor.",
   code=FAITH_RES1 + "\n\n" + FAITH_RES2, after="Quina interpretació és correcta?")

mc("+norecurse",
   "Per què s'usa `+norecurse` quan es consulta directament un servidor autoritatiu?",
   [(True, "Per a no demanar recursió i veure exactament el que respon el servidor amb les seues dades (resposta o referència).",
     "Correcte. A més, evita l'avís «recursion requested but not available»."),
    (False, "Per a buidar la memòria cau del servidor.",
     "No. Cap opció de dig buida memòries cau."),
    (False, "Per a forçar TCP.",
     "No. Això és `+tcp`."),
    (False, "Perquè sense ella el servidor no respon.",
     "No. Respon igualment, amb un avís.")],
   "Opcions clau: `+norecurse` (no demana recursió), `+tcp`/`+notcp` (transport), `+trace` (delegació), `+short` (només per a ús ràpid).")

# ===========================================================================
# 06. Memòria cau i TTL
# ===========================================================================
category("06 Memòria cau i TTL")

mc("Valor antic en el resolutor",
   "A les 10:00:27 consultes l'autoritatiu de `subwin` des d'una instància d'AWS (`dig @`) i, des de l'ordinador de l'aula, el resolutor de la xarxa (`dig` sense `@`):",
   [(True, "L'autoritatiu ja té el text nou; el resolutor manté la còpia antiga fins que caduque el seu TTL (uns 3573 s més).",
     "Correcte. El canvi està ben fet; només cal esperar o consultar l'autoritatiu."),
    (False, "El canvi no s'ha guardat a Windows DNS.",
     "No. L'autoritatiu ja respon el text nou amb `aa`."),
    (False, "Cal incrementar el serial perquè el resolutor actualitze.",
     "No. El resolutor no consulta el serial."),
    (False, "Cal reiniciar el servei DNS de Windows.",
     "No. L'autoritatiu ja respon bé; reiniciar-lo no afecta la memòria cau d'un altre servidor.")],
   "Compara sempre: `dig @AUTORITATIU nom +norecurse` (dada real) vs `dig nom` (dada en memòria cau). Si difereixen, mira el TTL del resolutor.",
   code=FAITH_AUT + "\n\n" + FAITH_RES3, after="Quina és la interpretació correcta?")

mc("ipconfig /flushdns",
   "En l'ordinador de l'aula (Windows) executes `ipconfig /flushdns` i continues veient el text antic. Per què?",
   [(True, "Has buidat la memòria cau local de l'equip, però no la del resolutor de la xarxa, que és qui guarda la còpia.",
     "Correcte. No pots buidar la memòria cau d'un resolutor que no administres."),
    (False, "L'ordre no funciona en Windows.",
     "No. Funciona, però només afecta la memòria cau del client."),
    (False, "Cal executar-la com a administrador en el servidor `subwin`.",
     "No. `subwin` és autoritatiu; no té la còpia antiga."),
    (False, "Perquè el TXT no es guarda en memòria cau.",
     "No. Tots els tipus de registre es poden guardar en memòria cau.")],
   "Capes de memòria cau: navegador/aplicació → sistema operatiu → resolutor de la xarxa → (reenviadors). Cada una té la seua.")

mc("TTL per defecte de Windows DNS",
   "Has creat el TXT en Windows DNS sense tocar el TTL. Quin TTL té?",
   [(True, "1 hora (3600 s), el TTL mínim per defecte de la zona en Windows DNS.",
     "Correcte. Per això un canvi pot tardar fins a una hora a veure's en un resolutor que ja tenia la dada."),
    (False, "300 s, igual que en BIND.",
     "No. Els 300 s són del `$TTL` que tu has posat en les zones BIND."),
    (False, "0 s, no es guarda en memòria cau.",
     "No."),
    (False, "24 hores.",
     "No en Windows DNS per defecte.")],
   "En Windows DNS el TTL per defecte està en les propietats del SOA de la zona (TTL mínim/predeterminat). Es pot canviar per registre en la vista avançada.")

mc("Memòria cau negativa",
   "Abans de crear `faith`, ja l'havies consultat des de l'aula i havies obtingut NXDOMAIN. Després el crees. Què pot passar?",
   [(True, "El resolutor pot continuar responent NXDOMAIN durant el TTL negatiu (mínim entre el TTL del SOA i el seu MINIMUM).",
     "Correcte. També es guarden les respostes negatives."),
    (False, "Res: les respostes negatives no es guarden.",
     "No. Es guarden (RFC 2308)."),
    (False, "El resolutor detecta el canvi immediatament perquè ha canviat el serial.",
     "No. El resolutor no compara serials."),
    (False, "El registre no es podrà resoldre mai més.",
     "No. Quan caduque la resposta negativa, tornarà a preguntar.")],
   "No consultes un nom abans de crear-lo si vols una prova neta. En `subwin` (Windows), el SOA té TTL i MINIMUM de 3600 s.",
   code=NX_NEG, after="Observa el SOA d'una resposta negativa real d'aquest resolutor.")

mc("Baixar el TTL després",
   "Després de canviar el TXT, baixes el TTL del registre a 60 s. Els clients de l'aula veuran el canvi abans?",
   [(True, "No: el resolutor ja guarda la còpia antiga amb el TTL antic; baixar-lo ara només afectarà les còpies futures.",
     "Correcte. El TTL s'ha de baixar abans del canvi, i esperar que caduque l'anterior."),
    (False, "Sí: el resolutor rep el nou TTL immediatament.",
     "No. El resolutor no torna a preguntar fins que caduca la seua còpia."),
    (False, "Sí, si a més incrementes el serial.",
     "No. El serial no afecta els resolutors."),
    (False, "No, perquè el TTL mínim permés és 3600.",
     "No. Es poden posar TTL més baixos.")],
   "Migració planificada: 1) baixa el TTL; 2) espera el TTL antic; 3) fes el canvi; 4) torna a pujar el TTL.")

mc("Càlcul de caducitat",
   "Un resolutor guarda `faith` a les 10:00 amb TTL 3600. Canvies el valor a les 10:05. Quan caduca la còpia, si el resolutor respecta el TTL?",
   [(True, "A les 11:00.", "Correcte. La còpia caduca 3600 s després de guardar-la, no després del canvi."),
    (False, "A les 11:05.", "No. El rellotge comença quan el resolutor guarda la dada, no quan tu la canvies."),
    (False, "A les 10:05.", "No. El resolutor no sap que has fet un canvi."),
    (False, "Al cap de 48 hores.", "No. No hi ha cap termini fix de propagació.")],
   "La caducitat no provoca necessàriament una consulta immediata: el resolutor pot esperar fins que un client torne a demanar el registre. Algunes polítiques de memòria cau poden modificar el temps efectiu.")

mc("Diferència de TTL en el resolutor",
   "Has configurat un TTL de 60 s al TXT, però el resolutor de l'aula mostra `faith ... 3540 IN TXT ...`. Què has de comprovar?",
   [(True, "El TTL que publica l'autoritatiu i si el resolutor conserva una còpia anterior; després investiga la seua política de memòria cau.",
     "Correcte. Un TTL major és una pista, però per si sol no identifica la causa."),
    (False, "Que el TTL de l'autoritatiu és 3600.",
     "Comprova-ho amb `dig @IP_SUBWIN ... +norecurse` des d'una instància d'AWS; si mostra 60, no és així."),
    (False, "Que el registre és autoritatiu.",
     "No es pot concloure només a partir del TTL: revisa també els flags i el servidor que respon."),
    (False, "Que la delegació està mal feta.",
     "No. La diferència de TTL no demostra una delegació incorrecta.")],
   "Compara la resposta autoritativa amb la del resolutor i comprova si existia una còpia anterior amb un TTL més alt. Una política de TTL mínim és una possible explicació, no l'única.")

mc("Comprovar que el canvi és bo",
   "Vols assegurar-te que el canvi del TXT està ben fet malgrat la memòria cau de l'aula. Quina és la millor prova?",
   [(True, "Des d'una instància d'AWS, `dig @" + IP_SUBWIN + " faith.subwin.nomcognom.netsx.es TXT +norecurse` i comprovar el text nou amb `aa`.",
     "Correcte. Consultar l'autoritatiu evita totes les memòries cau. Des de l'aula no es pot, perquè Conselleria intercepta les consultes amb `@`."),
    (False, "Recarregar el navegador amb Ctrl+F5.",
     "No. El navegador no intervé en una consulta TXT."),
    (False, "`dig faith.subwin.nomcognom.netsx.es TXT +short`",
     "No. Usa el resolutor de l'aula i amaga el TTL i els flags."),
    (False, "Reiniciar l'ordinador de l'aula.",
     "No. La còpia és en el resolutor de la xarxa.")],
   "Primer comprova la font (autoritatiu) des d'AWS. Després, si cal, compara amb el resolutor de l'aula (`dig nom` sense `@`).")

# ===========================================================================
# 07. Delegació i glue
# ===========================================================================
category("07 Delegació i glue")

mc("Per què cal glue",
   "Per què el pare necessita `dns1.sublin IN A " + IP_SUBLIN + "` a més de l'NS?",
   [(True, "Perquè el nom de l'NS és dins de la zona delegada: sense una IP inicial, per a trobar-lo caldria preguntar-li a ell mateix.",
     "Correcte. El glue trenca eixa dependència circular."),
    (False, "Perquè tots els NS necessiten glue sempre.",
     "No. Si l'NS fora `ns.proveidor.example` (fora de la zona), no caldria."),
    (False, "Perquè el glue és la IP del web de `sublin`.",
     "No. El glue és la IP del servidor DNS."),
    (False, "Perquè BIND no admet NS sense A en el mateix fitxer.",
     "És cert que BIND avisa, però el motiu és la resolució, no un caprici de BIND.")],
   "El glue ha de coincidir amb l'A de `dns1` en la zona filla i amb l'Elastic IP del fill. Si l'Elastic IP canvia, cal actualitzar-los tots dos.")

mc("Glue amb la IP equivocada",
   "En el pare poses `dns1.subwin IN A " + IP_PARE + "` (la IP del pare/web) en lloc de `" + IP_SUBWIN + "`. Què passarà?",
   [(True, "Els resolutors preguntaran per `subwin` al servidor pare, que no és autoritatiu per a eixa zona: la resolució fallarà.",
     "Correcte. És una delegació coixa (lame)."),
    (False, "Funcionarà perquè el pare reenviarà la consulta.",
     "No. El pare no té recursió ni reenviament."),
    (False, "Funcionarà perquè l'A de `dns1` en la zona filla té la IP bona.",
     "No. Per a llegir la zona filla primer cal arribar al servidor correcte."),
    (False, "BIND detectarà l'error amb `named-checkconf -z`.",
     "No. Per a BIND és una IP vàlida; no pot saber que no és la bona.")],
   "Comprova sempre que la IP del glue (ADDITIONAL en la referència del pare) coincideix amb l'Elastic IP del fill.")

mc("Delegació només en el fill",
   "Has configurat perfectament `sublin` en el seu servidor, però no has afegit res a la zona del pare. Què passa?",
   [(True, "Des d'Internet ningú no pot descobrir el servidor de `sublin`: el pare respon NXDOMAIN per a eixos noms.",
     "Correcte. La delegació necessita les dues parts: NS+glue en el pare i zona en el fill."),
    (False, "Funciona perquè el servidor de `sublin` és autoritatiu.",
     "No. Només funciona si li preguntes directament amb `@IP`."),
    (False, "El pare descobreix la subzona automàticament.",
     "No. DNS no té descobriment automàtic."),
    (False, "Funcionarà quan es propague.",
     "No. No hi ha res a propagar si el pare no publica la delegació.")],
   "`dig @IP_FILL` pot funcionar i la delegació no existir. Prova sempre la referència del pare i `+trace`.")

mc("Forward no és delegació",
   "Un company ha posat en el seu resolutor `zone \"sublin...\" { type forward; forwarders { " + IP_SUBLIN + "; }; };` i des d'allí resol bé. Ha demostrat la delegació?",
   [(True, "No. Només ha demostrat que eixe resolutor sap on preguntar; Internet no en sap res.",
     "Correcte. El reenviament és una ruta particular, no una publicació en la jerarquia."),
    (False, "Sí. És equivalent a la delegació.",
     "No. La delegació es publica amb NS i glue en el pare."),
    (False, "Sí, si a més incrementa el serial.",
     "No. El serial no té relació."),
    (False, "Sí, si fa la prova amb `+tcp`.",
     "No. El transport no canvia el que es prova.")],
   "Delegació (NS+glue en el pare) ≠ reenviament (`type forward`) ≠ zona secundària (`type secondary`).")

mc("Lame delegation",
   "Què és una delegació «coixa» (lame delegation)?",
   [(True, "Un NS de delegació que apunta a un servidor que no és autoritatiu per a la zona (no l'ha carregada o no és el seu).",
     "Correcte. El resolutor pregunta i rep una resposta no autoritativa, un REFUSED o un SERVFAIL."),
    (False, "Una delegació sense TTL.",
     "No."),
    (False, "Una delegació amb un sol NS.",
     "No. Pot ser poc robusta, però no és «lame»."),
    (False, "Una delegació per UDP però no per TCP.",
     "No. Seria un problema de filtratge.")],
   "Causes típiques en la pràctica: glue amb la IP equivocada, zona no carregada per un error de sintaxi o nom de zona mal escrit en el fill.")

mc("Canvis en el pare",
   "Després d'afegir NS i glue de `subwin` en el pare, què has de fer?",
   [(True, "Incrementar el serial, executar `named-checkconf -z` (o `named-checkzone`) i fer `systemctl reload named`.",
     "Correcte. Valida, recarrega i comprova amb `dig @IP_PARE ... +norecurse`."),
    (False, "Només guardar el fitxer: BIND el llig automàticament.",
     "No. BIND no rellig el fitxer fins que fas `reload`."),
    (False, "Reiniciar la instància EC2.",
     "No cal; i perdries temps."),
    (False, "Demanar al professorat que ho publique en `netsx.es`.",
     "No. La delegació de les subzones és en la teua zona, no en `netsx.es`.")],
   "Cicle de canvi: editar → serial+1 → validar → reload → comprovar amb dig.")

# ===========================================================================
# 08. Seguretat i transferències
# ===========================================================================
category("08 Seguretat, recursió i transferències")

mc("Per què recursion no",
   "Per què els DNS públics de la pràctica han de tindre `recursion no`?",
   [(True, "Per a no ser un resolutor obert que es puga usar en atacs d'amplificació o d'enverinament de memòria cau.",
     "Correcte. Un autoritatiu públic només ha de respondre per les seues zones."),
    (False, "Perquè així respon més ràpid.",
     "Pot ser un efecte secundari, però no és el motiu."),
    (False, "Perquè sense això no es poden fer transferències.",
     "No. Són opcions independents."),
    (False, "Perquè AWS ho exigeix.",
     "No. És una bona pràctica de seguretat.")],
   "Evidència: `dig @IP www.google.com A` → `status: REFUSED` i «recursion requested but not available».")

mc("allow-transfer global i de zona",
   "En `named.conf.options` tens `allow-transfer { none; };` i en la zona del pare `allow-transfer { " + IP_SUBLIN + "; };`. Qui pot fer AXFR de la zona del pare?",
   [(True, "Només " + IP_SUBLIN + ": l'opció de la zona té preferència sobre la global.",
     "Correcte. La global és el valor per defecte per a les zones que no en diuen res."),
    (False, "Ningú: `none` global mana sobre tot.",
     "No. L'opció dins de la zona la sobreescriu."),
    (False, "Tothom: les dues opcions s'anul·len.",
     "No."),
    (False, "Només localhost.",
     "No.")],
   "Patró de la pràctica: denegar globalment i autoritzar una IP concreta en cada zona.")

tf("AXFR per UDP",
   "Una transferència de zona AXFR es pot fer per UDP/53 si TCP/53 està tancat.",
   False,
   "No és cert. AXFR sempre usa TCP/53.",
   "Correcte. AXFR sempre va per TCP.",
   "Si l'AXFR permés falla amb temps esgotat, revisa TCP/53 en el SG i el tallafoc local.")

mc("AXFR i IP privada",
   "Autoritzes l'AXFR a l'Elastic IP de `sublin`, però des de `sublin` fas `dig @IP_PRIVADA_PARE nomcognom.netsx.es AXFR` i obtens «Transfer failed». Per què?",
   [(True, "Perquè dins de la VPC l'origen que veu el pare és la IP privada de `sublin`, no l'Elastic IP.",
     "Correcte. Fes la prova contra l'Elastic IP o autoritza la IP privada."),
    (False, "Perquè les IP privades no admeten TCP.",
     "No."),
    (False, "Perquè l'AXFR només funciona entre servidors Windows.",
     "No."),
    (False, "Perquè cal incrementar el serial abans.",
     "No. El serial no autoritza transferències.")],
   "En una ACL importa l'IP **d'origen** tal com la veu el servidor. Dins d'AWS pot ser la privada.")

mc("Windows DNS: recursió i transferències",
   "On es controlen, en Windows DNS, la recursió i les transferències de zona?",
   [(True, "Recursió: propietats del servidor → Opcions avançades → «Deshabilitar recursividad». Transferències: propietats de la zona → pestanya Transferències de zona → només als servidors indicats.",
     "Correcte."),
    (False, "Totes dues en el Firewall de Windows.",
     "No. El tallafoc controla ports, no el comportament del servei."),
    (False, "Totes dues en el registre SOA.",
     "No."),
    (False, "En el Security Group d'AWS.",
     "No. El SG filtra trànsit; no distingeix una consulta normal d'una recursiva.")],
   "BIND: `recursion no;` i `allow-transfer`. Windows: opcions avançades del servidor i pestanya de transferències de la zona.")

mc("Security Group i tallafoc local",
   "El SG permet UDP/53 i TCP/53, però les consultes des de fora tenen temps esgotat. BIND està actiu i escolta. Què revises?",
   [(True, "El tallafoc local (UFW o Windows Firewall): s'han de complir les dues condicions.",
     "Correcte. El SG i el tallafoc local són filtres independents."),
    (False, "El serial del SOA.",
     "No. No afecta la connectivitat."),
    (False, "El registre PTR de la IP.",
     "No."),
    (False, "Res: és la propagació.",
     "No. Una consulta directa a una IP no depén de cap propagació.")],
   "Ordre: servei actiu → escolta (`ss`) → tallafoc local → Security Group → origen de la prova.")

# ===========================================================================
# 09. Windows DNS
# ===========================================================================
category("09 Windows DNS")

mc("Serial a Windows",
   "Què passa amb el serial del SOA quan modifiques un registre en Windows DNS?",
   [(True, "Windows l'incrementa automàticament en cada canvi.",
     "Correcte. Comprova-ho des d'una instància d'AWS amb `dig @IP_SUBWIN subwin.nomcognom.netsx.es SOA +norecurse` abans i després."),
    (False, "S'ha d'incrementar manualment com en BIND.",
     "No. En Windows és automàtic."),
    (False, "Windows no usa serial.",
     "No. Tota zona DNS té SOA amb serial."),
    (False, "El serial només canvia en reiniciar el servei.",
     "No.")],
   "Que el serial canvie no fa que els resolutors actualitzen: això depén del TTL.")

mc("Actualitzacions dinàmiques",
   "Per què en la zona `subwin` no es permeten actualitzacions dinàmiques?",
   [(True, "Perquè és una zona pública en un servidor sense Active Directory: qualsevol podria intentar modificar registres.",
     "Correcte."),
    (False, "Perquè Windows Server 2022 no les admet.",
     "No. Les admet, especialment en zones integrades en AD."),
    (False, "Perquè fan que el serial no canvie.",
     "No."),
    (False, "Perquè són necessàries per a l'AXFR.",
     "No.")],
   "Zones públiques: actualitzacions dinàmiques desactivades, recursió desactivada i transferències restringides.")

mc("Coherència NS i glue amb Windows",
   "En la zona `subwin` (Windows) el registre `dns1` té la IP `" + IP_SUBWIN + "`, i en el pare el glue `dns1.subwin` té `" + IP_SUBLIN + "`. Quina afirmació és correcta?",
   [(True, "Hi ha una incoherència: els resolutors aniran a " + IP_SUBLIN + " (BIND de `sublin`), que no és autoritatiu per a `subwin`.",
     "Correcte. Cal corregir el glue en el pare i incrementar el serial."),
    (False, "És correcte: mana l'A de la zona filla.",
     "No. Per a arribar a la zona filla primer s'usa el glue del pare."),
    (False, "És correcte si hi ha AXFR entre `sublin` i `subwin`.",
     "No. L'AXFR no fa que `sublin` siga autoritatiu de `subwin`, llevat que el configures com a secundari."),
    (False, "Windows corregeix el glue del pare automàticament.",
     "No. Windows no pot modificar la zona del pare.")],
   "Comprova des d'AWS amb `dig @IP_PARE www.subwin... +norecurse` (ADDITIONAL) i compara amb `dig @IP_SUBWIN dns1.subwin... +norecurse`.")

# ===========================================================================
# 10. Certbot (reflexió, puntuació 0)
# ===========================================================================
category("10 Reflexió Certbot (puntuació 0)")

mc("Certbot i DNS",
   "[Reflexió, no puntua] Per què `certbot --apache -d www.nomcognom.netsx.es` falla si la delegació de `nomcognom.netsx.es` encara no està publicada?",
   [(True, "Perquè Let's Encrypt ha de resoldre el nom des d'Internet i connectar al port 80 de la IP que obtinga.",
     "Correcte. La validació HTTP-01 depén del DNS públic."),
    (False, "Perquè Certbot llig el fitxer `hosts` del servidor.",
     "No. La validació la fa Let's Encrypt des de fora."),
    (False, "Perquè Certbot necessita un registre MX.",
     "No."),
    (False, "Perquè Certbot només funciona amb Windows DNS.",
     "No.")],
   "Primer DNS públic correcte (`dig www.nomcognom.netsx.es A` des de fora), després HTTP pel port 80, i després el certificat.")

mc("Ports per a HTTP-01",
   "[Reflexió, no puntua] Quin port ha d'estar obert des d'Internet perquè funcione la validació HTTP-01?",
   [(True, "TCP/80.", "Correcte. Let's Encrypt descarrega el repte per HTTP."),
    (False, "Només TCP/443.", "No. El repte HTTP-01 va pel port 80."),
    (False, "UDP/53.", "No. Això és per al DNS."),
    (False, "TCP/22.", "No. Això és SSH.")],
   "La pràctica demana TCP/80 i TCP/443: el 80 per al repte i la redirecció, i el 443 per a HTTPS.")

mc("curl -k",
   "[Reflexió, no puntua] Per què `curl -k https://www.nomcognom.netsx.es` no prova que el certificat siga vàlid?",
   [(True, "Perquè `-k` ignora els errors de validació del certificat.",
     "Correcte. Usa `curl -I https://...` sense `-k`."),
    (False, "Perquè `-k` força HTTP.",
     "No."),
    (False, "Perquè `-k` no resol el DNS.",
     "No."),
    (False, "Sí que ho prova.",
     "No.")],
   "Una prova que ignora els errors no pot demostrar que no n'hi ha.")

mc("DNS-01 i TXT",
   "[Reflexió, no puntua] Quin registre DNS s'usa en el repte DNS-01 d'ACME?",
   [(True, "Un TXT en `_acme-challenge.www.nomcognom.netsx.es`.",
     "Correcte. Per això cal entendre bé els TXT i la memòria cau."),
    (False, "Un MX en `www`.", "No."),
    (False, "Un CNAME de `www` cap a `letsencrypt.org`.", "No."),
    (False, "Un PTR de l'Elastic IP.", "No.")],
   "DNS-01 permet certificats sense port 80 i certificats comodí, però exigeix poder crear TXT. Si un resolutor guarda un TXT antic, la validació pot fallar.")

mc("CAA",
   "[Reflexió, no puntua] Què fa un registre `CAA 0 issue \"letsencrypt.org\"`?",
   [(True, "Indica que només Let's Encrypt pot emetre certificats per al domini.",
     "Correcte."),
    (False, "Emet el certificat automàticament.", "No. CAA no emet res."),
    (False, "Instal·la el certificat en Apache.", "No."),
    (False, "Xifra les consultes DNS.", "No.")],
   "Si poses CAA, ha de ser coherent amb l'autoritat de certificació que uses; si no, Certbot fallarà.")

# ===========================================================================
# 11. Preguntes obertes
# ===========================================================================
category("11 Preguntes obertes (autodiagnòstic)")

faith_q = (
    "<p><strong>Experiment de memòria cau amb un TXT.</strong></p>"
    "<p>Treballa en la zona <code>subwin.nomcognom.netsx.es</code> (Windows DNS). <strong>No consultes el nom abans de crear-lo.</strong></p>"
    "<ol>"
    "<li>Crea el registre <code>faith</code> de tipus <strong>TXT</strong> amb el text <code>El significat de la vida es 42</code>. No canvies el TTL.</li>"
    "<li>Comprova l'autoritatiu <strong>des d'una instància d'AWS</strong> (per exemple, el pare o <code>sublin</code>): <code>dig @IP_SUBWIN faith.subwin.nomcognom.netsx.es TXT +norecurse</code>. "
    "En proves de l'aula s'ha observat que la xarxa pot interceptar consultes amb servidor explícit (<code>dig @</code>, <code>nslookup nom IP</code>); contrasta el resultat des d'AWS.</li>"
    "<li>Resol-lo des de l'amfitrió <strong>sense indicar servidor</strong>: <code>dig faith.subwin.nomcognom.netsx.es TXT</code> "
    "(o <code>nslookup -type=TXT faith.subwin.nomcognom.netsx.es</code>). Repeteix fins que resolga. Anota l'hora, el TTL i el servidor que respon.</li>"
    "<li>Canvia el text a <code>Se perdió en su propio museo</code>.</li>"
    "<li>Repeteix les dues consultes: l'autoritatiu des d'AWS i la consulta sense servidor des de l'amfitrió.</li>"
    "</ol>"
    "<p>Respon:</p>"
    "<ol type=\"a\">"
    "<li>Què obtens en cada consulta després del canvi? Copia les eixides rellevants (status, flags, TTL, SERVER, text).</li>"
    "<li>Si l'amfitrió no veu el text nou, qui podria guardar la dada antiga? Si ja el veu, què podria explicar-ho?</li>"
    "<li>Què demostren les proves sobre el teu servidor i la resposta del resolutor?</li>"
    "<li>Quant de temps creus que tardarà a veure's el canvi i per què? Coincideix amb el TTL que mostra el resolutor?</li>"
    "<li>Què <strong>no</strong> serveix per a solucionar-ho i per què (reiniciar el servei DNS, incrementar el serial, <code>ipconfig /flushdns</code>...)?</li>"
    "<li>Què hauries pogut fer abans del canvi perquè es veiera abans?</li>"
    "</ol>"
)
faith_fb = (
    "<p><strong>Resposta model (compara-la amb la teua):</strong></p>"
    "<ul>"
    "<li><strong>Autoritatiu</strong> (<code>dig @IP_SUBWIN ... +norecurse</code>): <code>status: NOERROR</code>, flags <code>qr aa</code>, TTL 3600 constant i el text nou. "
    "L'accent apareix com <code>Se perdi\\195\\179 ...</code>: són els octets UTF-8 de la «ó», no un error.</li>"
    "<li><strong>Resolutor de l'aula</strong> (<code>dig</code> sense <code>@</code>): pot retornar el text antic amb un TTL que baixa, però també el nou si la còpia ha caducat, s'ha renovat o la política de memòria cau és diferent. Anota els flags i el servidor que respon.</li>"
    "<li><strong>Interpretació</strong>: si l'autoritatiu ja retorna el valor nou i el resolutor encara l'antic, aquest pot conservar una còpia en memòria cau. Compara els TTL i considera possibles còpies anteriors i les polítiques del resolutor.</li>"
    "<li><strong>Proves</strong>: una resposta amb <code>aa</code> i el valor nou confirma què serveix eixe autoritatiu, però cal comprovar també la delegació i altres autoritatius. En l'aula s'ha observat possible interceptació; contrasta la consulta directa des d'AWS.</li>"
    "<li><strong>No serveix</strong>: reiniciar el DNS de Windows (l'autoritatiu ja respon bé), incrementar el serial (els resolutors no el miren), "
    "<code>ipconfig /flushdns</code> o <code>resolvectl flush-caches</code> (buiden la memòria cau local, no la del resolutor de la xarxa), baixar el TTL ara (la còpia ja està guardada).</li>"
    "<li><strong>Solució</strong>: esperar que caduque la còpia, o baixar el TTL <strong>abans</strong> del canvi i esperar el TTL antic. Per a provar ràpidament, consultar directament l'autoritatiu.</li>"
    "<li><strong>Compte amb la memòria cau negativa</strong>: si vas consultar <code>faith</code> abans de crear-lo, el resolutor va guardar l'NXDOMAIN durant el mínim entre el TTL del SOA i el MINIMUM (3600 s en Windows per defecte). Per això el primer pas també podia tardar.</li>"
    "</ul>"
    "<p>Si en la teua resposta has confós memòria cau amb serial, o has conclòs que el servidor estava mal sense consultar-lo directament, repassa «Resolució, transport i memòria cau» i «Consultes i diagnòstic DNS».</p>"
)
essay("Experiment de memòria cau: faith.subwin", faith_q, faith_fb)

rev_q = (
    "<p><strong>Zona inversa: prova-la i explica què resol i per què.</strong></p>"
    "<p>En el servidor BIND del pare (o en <code>sublin</code>), crea una zona inversa per a la xarxa de la teua Elastic IP. "
    "Per a una IP <code>a.b.c.d</code> la zona /24 seria <code>c.b.a.in-addr.arpa</code>. Afig un <code>PTR</code> per a la teua IP que apunte a <code>dns1.nomcognom.netsx.es.</code> "
    "Valida-la amb <code>named-checkconf -z</code> i recarrega BIND.</p>"
    "<p>Fes i copia aquestes proves:</p>"
    "<ol>"
    "<li><code>dig @IP_PARE -x LA_TEUA_IP +norecurse</code> des d'una instància d'AWS (en l'aula s'ha observat possible interceptació de consultes amb <code>@</code>)</li>"
    "<li><code>dig -x LA_TEUA_IP</code> (sense servidor) des de l'aula i des d'una instància d'AWS</li>"
    "<li><code>dig +trace -x LA_TEUA_IP</code> des d'AWS</li>"
    "</ol>"
    "<p>Respon:</p>"
    "<ol type=\"a\">"
    "<li>Quin nom retorna cada prova i amb quins flags?</li>"
    "<li>Per què la teua zona inversa respon quan li preguntes directament però no la usa la resta d'Internet?</li>"
    "<li>Qui té l'autoritat sobre la zona <code>in-addr.arpa</code> de la teua Elastic IP? Com ho has comprovat?</li>"
    "<li>Quin problema té declarar una zona /24 sencera si només tens una IP d'eixa xarxa?</li>"
    "<li>Crear un A crea també el PTR? Per què?</li>"
    "</ol>"
)
rev_fb = (
    "<p><strong>Resposta model (compara-la amb la teua):</strong></p>"
    "<ul>"
    "<li><strong>Consulta directa</strong> (<code>dig @IP_PARE -x IP +norecurse</code>): el teu BIND respon amb <code>aa</code> i el PTR que has posat. Només demostra que el teu servidor serveix eixa zona.</li>"
    "<li><strong>Consulta pública</strong> (<code>dig -x IP</code>): retorna el PTR d'AWS (del tipus <code>ec2-a-b-c-d.compute-1.amazonaws.com.</code> o el de la regió) o el que AWS tinga configurat, no el teu.</li>"
    "<li><strong>Per què</strong>: la jerarquia inversa (<code>arpa → in-addr.arpa → registre regional → AWS</code>) delega el bloc de la teua IP als servidors d'AWS, no al teu BIND. "
    "Ningú no et delega eixa zona, de la mateixa manera que, sense la delegació del professorat en <code>netsx.es</code>, ningú no trobaria la teua zona directa. "
    "<code>dig +trace -x</code> mostra els NS d'AWS en l'últim pas.</li>"
    "<li><strong>/24</strong>: les altres adreces del bloc són d'altres clients d'AWS. La teua zona seria autoritativa (localment) per a adreces que no són teues. "
    "Per a blocs menors de /24 existeix la tècnica del RFC 2317, però requereix la col·laboració del propietari de la xarxa.</li>"
    "<li><strong>A i PTR</strong>: són zones diferents i independents. Afegir un A no crea cap PTR; el PTR públic d'una Elastic IP es configura des d'AWS.</li>"
    "<li>En una xarxa privada (laboratori, VPC amb el teu propi resolutor) sí que pots ser l'autoritat de la zona inversa i fer que tots els clients la usen.</li>"
    "</ul>"
    "<p>Si has conclòs que «la zona inversa no funciona» sense distingir la consulta directa de la pública, repassa «Registres i fitxers de zona» (resolució inversa) i «Zones, delegació i glue».</p>"
)
essay("Zona inversa: què resol i per què", rev_q, rev_fb)

# ---------------------------------------------------------------------------
header = """// Bateria d'autodiagnòstic DNS (format GIFT per a Moodle)
// No avaluable. 100 preguntes: 98 tancades i 2 obertes (assaig).
// Eixides de named-checkconf i dig reals (BIND 9.18.39, Ubuntu 24.04) amb IP de documentació:
//   IP_PARE = 203.0.113.10, IP_SUBLIN = 203.0.113.20, IP_SUBWIN = 203.0.113.30,
//   resolutor de l'aula = 198.51.100.53
// La categoria «10 Reflexió Certbot» s'ha de posar amb puntuació 0 en el qüestionari.
// Fitxer generat: si l'edites a mà, recorda escapar ~ = # { } : amb barra invertida.

"""
text = header + "\n".join(OUT)
sys.stdout.write(text)
print(f"// Total: {COUNT['n']} preguntes", file=sys.stderr)
