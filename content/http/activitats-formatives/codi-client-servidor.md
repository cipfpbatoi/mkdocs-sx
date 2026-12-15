---
icon: material/hammer-wrench
---
# AF.5.2.4 — Codi client, codi servidor i mòduls

**Sense qualificació.** Parteix del primer lloc virtual configurat en Linux. Substitueix `/var/www/prova1/html` pel seu `DocumentRoot` real. El professorat explica primer on s'executa cada fragment.

## 1. JavaScript al navegador

Crea `client.html` al directori del lloc:

```html
<!doctype html>
<html lang="ca"><meta charset="utf-8"><title>Client</title>
<p id="resultat">Abans de l'execució</p>
<script>document.getElementById('resultat').textContent = 'Executat al navegador';</script>
</html>
```

Obri el fitxer per HTTP des de Linux i Windows. Compara el text visible amb el codi font de la pàgina i explica on canvia el text. `curl` descarrega el document, però no executa JavaScript.

## 2. PHP al servidor

En Ubuntu, instal·la PHP i el mòdul d'Apache disponibles en els repositoris de la instància:

```bash
sudo apt update
sudo apt install php libapache2-mod-php
sudo apache2ctl configtest
sudo systemctl restart apache2
```

Si la configuració existent utilitza PHP-FPM o un MPM incompatible amb el mòdul, consulta el professorat abans de canviar-la. Crea `servidor.php` al mateix directori:

```php
<?php
header('Content-Type: text/plain; charset=utf-8');
echo "Resposta generada al servidor";
```

Consulta'l amb el navegador i amb `curl http://NOM_DEL_LLOC/servidor.php`. Compara la resposta amb el fitxer del servidor. Si apareix el codi PHP literal, no continues publicant scripts: revisa la configuració del processador. No inclogues secrets en aquests fitxers.

## 3. Mòdul i comprovació

```bash
sudo a2enmod headers
sudo apache2ctl configtest
sudo systemctl restart apache2
sudo apache2ctl -M | grep headers
```

Dins del `VirtualHost` de prova, afegeix `Header set X-Practica "apache"`. Comprova la sintaxi i recarrega Apache. Amb `curl -I http://NOM_DEL_LLOC/` comprova la capçalera. Registra el mòdul, el canvi i les proves abans i després. Explica la diferència entre instal·lar un paquet i habilitar un mòdul ja instal·lat.
