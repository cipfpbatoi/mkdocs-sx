# Guies del repositori

## Este repositori i la seua estructura

- Este repositori és la font de veritat dels materials del mòdul **Serveis en
  Xarxa** (SX, codi 0227, 2n de SMX, CIPFP Batoi). El contingut s'edita en
  `content/` i la navegació es manté en `mkdocs.yml`.
- MkDocs amb el tema Material (configurat en valencià) compila des de
  `content/` i escriu l'eixida estàtica en `docs/` (ignorada per git) per a
  GitHub Pages. Mantín `requirements.txt` al dia amb esta pila.
- Els fitxers mantinguts a mà són `content/`, `mkdocs.yml`, `moodle/` i
  `.github/`.
- Les imatges van en `assets/` de cada espai; les pàgines les referencien amb
  HTML brut (`<figure><img src="../assets/...">`), per açò
  `use_directory_urls: false` ha de continuar així.
- Les icones del nav ixen del front matter `icon:` de cada pàgina.

## Currículum oficial i codis d'activitats

- La font oficial és la **programació didàctica** del mòdul (Servicis en
  xarxa, 0227, 233 hores, curs 2026/2027). L'enllaç oficial del centre
  descarrega la darrera programació aprovada:
  <https://pcompetencies.cipfpbatoi.es/public/syllabus/03012165-24-0227-presential>
- Els codis ixen d'ella:
  - `AF.x.y.x` — activitat formativa sense qualificació (exposició de
    continguts, desplegament guiat).
  - `PO-Q.x.y.x` — prova objectiva qualificable.
  - `AA-Q.x.y.x` — activitat d'aula qualificable.
  - `AP-Q.x.y.x` — pràctica qualificable.
  - `PI-Q.8.1.x` — projecte intermodular (SA8, xarxes sense fils).
  - `AR.x.y.x` — tasques de reforç; `AP.x.y` — documentació extra de
    profundització.
- Els RA (RA1–RA8) i els seus criteris (a, b, c…) es citen **literalment** de
  la programació i no s'han de canviar (per això els enunciats oficials diuen
  «servicis»).
- Els codis antics del repo (`ud00p01.`, `ud04.01.01.-`, sufix `R`,
  `UD05P01`…) són herència de cursos anteriors: es conserven tal com són; els
  codis nous es trauen de la programació.

## Situacions d'aprenentatge i estructura dels materials

- Les SA són les pestanyes del nav. Cada espai de `content/` sol tindre:
  `README.md` (entrada), `fonaments/` (teoria), `pindoles-formatives/` (guies
  pas a pas), `practiques/` i, si escau, `qualificables/` i `profunditzacio/`.
- Els fonaments comencen amb itinerari de lectura i «què s'ha de comprendre».
  Les píndoles guien la instal·lació i configuració pas a pas. Els
  qualificables són una única entrega individual amb rúbrica, evidències
  numerades (E01…) i, si escau, modificacions numerades (M01…).
- Els qualificables no repeteixen les comandes de les píndoles: demanen què
  modificar i què demostrar.
- Objectiu pedagògic: que cada tema tinga una bona teoria de fons, com la de
  DNS (model de referència, pendent de revisió).

## Llengua i estil de redacció

- Valencià normatiu amb la proximitat de la **variant alcoiana**: formes
  pròpies (puga, tinga, eixe, eixida, ací), veu activa, seccions curtes i
  tractament proper amb l'alumnat. Este estil fa que l'alumnat es trobe més
  còmode, com en casa.
- Davant d'un dubte lingüístic, prevaleix l'ús predominant del repo i la
  normativa; no castellanitzes.
- No inventes informació tècnica, referències ni continguts curriculars.
  Prioritza la documentació oficial i les fonts primàries (RFC, manuals,
  documentació del proveïdor).
- Diferencia clarament els errors objectius de les propostes de millora. Si
  detectes una ambigüitat important, consulta'm abans de prendre una decisió.
- No elimines ni simplifiques continguts existents sense autorització. No
  substituïsques decisions pedagògiques del professorat per criteris propis.
- No introduïsques canvis estètics o estructurals que no s'hagen sol·licitat.

## Entorns, versions i convencions tècniques

- Linux: **Ubuntu Server 24.04** i **LUbuntu 24.04**. Els enunciats antics
  deien 22.04/22.0; usa 24.04. No migres a la LTS més nova per ara (hi ha
  problemes amb els fitxers de BIND).
- Windows: **Windows Server 2022** és la base d'avaluació; anima l'alumnat a
  practicar també amb **Windows Server 2025**.
- VirtualBox per a les xarxes locals; AWS Academy per a la infraestructura
  pública (domini `netsx.es`, subzones `nomcognom.netsx.es`, certificats
  Let's Encrypt).
- Nomenclària de màquines: `sx-cli-`, `sx-srv-`, `sx-wincli-`, `sx-winsrv-` +
  nomcognom.
- Usa IP de documentació (203.0.113.x, 198.51.100.x, 192.0.2.x) i
  placeholders (`nomcognom`, `IP_PARE`, …); mai dades reals.

## Fitxers, front matter i nav

- Camins en kebab-case; els fitxers d'entrada es diuen `README.md`.
- Front matter: `icon:` (icona Material) en totes les pàgines i `description:`
  quan convinga.
- El nav s'edita a mà entre els marcadors `# BEGIN nav` / `# END nav` de
  `mkdocs.yml`; les pàgines publicades però fora del menú van en `not_in_nav`.
- Els diagrames van amb mermaid; les captures amb `<figure>`, i la classe
  `no-zoom` si no volen ampliació.

## Compilació i comprovacions

- `python -m pip install -r requirements.txt` — instal·la MkDocs, Material i
  plugins (page-to-pdf, print-site, glightbox).
- `mkdocs serve --strict` — previsualització en http://127.0.0.1:8000 amb
  comprovació d'enllaços i encapçalaments.
- `mkdocs build --strict` — compilació de producció a `docs/`; és la mateixa
  ordre que usa la CI abans de desplegar a Pages. **Executa-la abans de donar
  per bona qualsevol modificació.**
- Si toques el nav, confirma l'ordre en `mkdocs.yml` i que la cerca i les
  pestanyes funcionen bé amb `mkdocs serve`.
- Previsualitza els blocs mermaid localment per a verificar la sintaxi.
- Els GIFT de Moodle (`moodle/dns/`) són generats: edita `generate_gift.py`,
  no el fitxer `.gift`; valida amb `validate_gift.py` (recorda l'escapament de
  `~ = # { } :`).

## Commits i col·laboració

- **No facis commits ni push sense autorització expressa i detallada del
  professorat en la conversa.**
- Missatges curts i imperatius en valencià (el prefix `GITBOOK-##` és
  històric).
- Les PRs descriuen l'abast, on hi ha mitjans nous i les comprovacions fetes;
  preferix commits acotats.

## Seguretat i configuració

- No commites secrets, claus (`.pem`, `.ppk`), contrasenyes ni IP/hostname
  reals no anonimitzats; usa placeholders en els exemples.
- Mantín `site_url`, dades de contacte i URL externs correctes en `mkdocs.yml`.
- Les imatges es mantenen optimitzades; evita afegir binaris pesants fora de
  `assets/`.