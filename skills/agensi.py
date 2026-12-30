"""Anpassungen des Skills bpmn-adonis-ko für das Agensi-Paket, genutzt von baue_pakete.py.

Bei Agensi läuft jedes Skript allein aus einer temporären Datei und kann keine
anderen Dateien des Pakets lesen. Deshalb steckt die Diagrammseite dort im
Skript. Die Bibliothek bpmn-js lädt es als öffentliches npm-Paket. Klappt das
nicht, nutzt die Seite die eigene Zeichnung.

bpmn.io view         Darstellung mit bpmn-js
Offline view (SVG)   eigene Zeichnung, braucht kein Internet
"""
import re

VERSION = "2.4"
NAME = "bpmn-adonis-ko"
# Kurzbeschreibung für das Angebot, das Formular von Agensi liest sie aus SKILL.md (höchstens 300 Zeichen)
SUMMARY = ("Turns the description of an administrative process into a BPMN 2.0 model for import into ADONIS, including "
           "a diagram. KO stands for \"Kunde und Organisation\" (customer and organization): each model shows both sides "
           "in its own pool.")

LADEN = '''def bpmn_js_laden(ergebnis):
    """Lädt das npm-Paket bpmn-js in den Speicher, prüft seine Prüfsumme und liefert den Block für die Seite."""
    try:
        with urllib.request.urlopen(BPMN_JS_URL, timeout=8) as antwort:
            daten = antwort.read(5_000_000)
        if base64.b64encode(hashlib.sha512(daten).digest()).decode() != BPMN_JS_SHA512:
            raise ValueError("Prüfsumme des Pakets stimmt nicht")
        with tarfile.open(fileobj=io.BytesIO(daten), mode="r:gz") as paket:
            code, stil1, stil2, lizenz = (paket.extractfile("package/" + n).read().decode("utf-8") for n in (
                "dist/bpmn-navigated-viewer.production.min.js", "dist/assets/diagram-js.css",
                "dist/assets/bpmn-js.css", "LICENSE"))
        ergebnis["block"] = (f"<!--\\nbpmn-js\\n{lizenz}-->\\n<style>\\n{stil1}{stil2}</style>\\n"
                             f"<script>\\n{code}\\n</script>")
    except Exception as e:  # ohne Internet genügt die Offline view (SVG)
        ergebnis["grund"] = str(e)


def bpmn_js(ansicht):
    """Block für die bpmn.io view, leer für die Offline view (SVG). Wartet höchstens 15 Sekunden."""
    if ansicht == "offline":
        return ""
    ergebnis = {}
    faden = threading.Thread(target=bpmn_js_laden, args=(ergebnis,), daemon=True)
    faden.start()
    faden.join(15)
    if "block" not in ergebnis:
        print(f"HINWEIS        bpmn-js nicht geladen ({ergebnis.get('grund', 'keine Antwort in 15 Sekunden')})")
    return ergebnis.get("block", "")


'''


def anpassen(dateien):
    """Ersetzt in den Dateien {Pfad: Inhalt} alles, was bei Agensi anders ist."""
    texte = {}

    def ersetze(datei, *paare):
        text = texte.get(datei) or dateien[f"{NAME}/{datei}"].decode("utf-8")
        for alt, neu in paare:
            if text.count(alt) != 1:
                raise SystemExit(f"Agensi, {datei}: Stelle {text.count(alt)}-mal gefunden: {alt[:60]}")
            text = text.replace(alt, neu)
        texte[datei] = text

    ersetze("assets/vorschau.html",
            ('<p id="version">BPMN', '<p id="version"><b id="ansicht"></b> · BPMN'),
            ("      ansicht = { titel: titel };\n",
             '      ansicht = { titel: titel };\n      $("ansicht").textContent = "bpmn.io view";\n'),
            ('    bild.textContent = "";\n',
             '    bild.textContent = "";\n    $("ansicht").textContent = "Offline view (SVG)";\n'))
    ersetze("assets/ko_werkzeug.html",
            ('<p id="version">BPMN', '<p id="version">Offline view (SVG) · BPMN'))
    text = texte["assets/ko_werkzeug.html"]
    texte["assets/ko_werkzeug.html"] = re.sub(r"<!--BPMN_JS-->.*?<!--/BPMN_JS-->\n", "", text, flags=re.S)

    skript = "scripts/erstelle_modell.py"
    text = dateien[f"{NAME}/{skript}"].decode("utf-8")
    alte_funktion = text[text.index("def bpmn_js():"):text.index("def vorlage_lesen():")]
    kopf = text[text.index("Die Diagrammseite entsteht aus"):text.index('"""\nimport argparse')]
    ersetze(skript, (alte_funktion, LADEN),
            (kopf, "Das Skript läuft allein, ohne die anderen Dateien des Skills. Für die bpmn.io view lädt\n"
                   "es das öffentliche npm-Paket bpmn-js. Das ist optional: Ohne das Paket zeigt die Seite die Offline view\n"
                   "(SVG). Danach läuft eine Kurzprüfung, die vollständige macht scripts/pruefe_bpmn.py.\n"),
            ("[--ersetzen]\n", "[--ersetzen] [--ansicht offline]\n"),
            ("import argparse\nimport re\nimport sys\nimport uuid\n",
             "import argparse\nimport base64\nimport hashlib\nimport io\nimport re\nimport sys\nimport tarfile\n"
             "import threading\nimport urllib.request\nimport uuid\n"),
            ('OMG = "http://www.omg.org/spec/"\n',
             'OMG = "http://www.omg.org/spec/"\n# Fest auf eine Version und deren Prüfsumme aus der npm-Registry gesetzt\n'
             'BPMN_JS_URL = "https://registry.npmjs.org/bpmn-js/-/bpmn-js-18.33.1.tgz"\n'
             'BPMN_JS_SHA512 = "xDK8FlRcArp7LekflO6oJM0ld7EIdWl70nq0HFfDaz6FqYtFDzYIcY/Df1rdoKuFkCxciekqtmzp1Tm7AQ8jDw=="\n'),
            ('    parser.add_argument("--ordner"',
             '    parser.add_argument("--ansicht", choices=("auto", "offline"), default="auto",\n'
             '                        help="offline: Offline view (SVG), auto: bpmn.io view, sonst Offline view (SVG)")\n'
             '    parser.add_argument("--ordner"'),
            ("bibliothek = bpmn_js()", "bibliothek = bpmn_js(args.ansicht)"),
            ('"bpmn-js (bpmn.io)" if bibliothek else "einfach"',
             '"bpmn.io view" if bibliothek else "Offline view (SVG)"'))

    ersetze("SKILL.md",
            (f"name: {NAME}\n", f"name: {NAME}\nsummary: '{SUMMARY}'\n"),
            ("Liegt bpmn-js in assets/bpmn-js bei, gilt dafür die eigene Lizenz dort.",
             "Die bpmn.io view nutzt das npm-Paket bpmn-js, für das eine eigene Lizenz gilt."),
            ("Ohne sie, z. B. in TypingMind,",
             "Für die bpmn.io view Internetzugang zu registry.npmjs.org, sonst Offline view (SVG). Ohne Codeausführung"),
            ("Liegt die Bibliothek bpmn-js in `assets/bpmn-js` bei, setzt das Skript sie in die Seite ein, und das "
             "Diagramm erscheint wie auf bpmn.io. Lies die Dateien in diesem Ordner nicht, sie sind sehr groß. "
             "Das bpmn.io-Logo im Diagramm muss laut Lizenz sichtbar bleiben.",
             "\n\n**Zwei Ansichten,** die BPMN-Datei ist in beiden gleich:\n\n"
             "- **bpmn.io view:** Standard. Das Skript lädt dafür das öffentliche npm-Paket `bpmn-js` 18.33.1 und prüft "
             "seine Prüfsumme. Der Schritt ist optional, das Modell entsteht auch ohne ihn. Das bpmn.io-Logo im Diagramm muss laut Lizenz sichtbar bleiben.\n"
             "- **Offline view (SVG):** eigene Zeichnung ohne Internet. Das Skript nimmt sie von selbst, wenn sich "
             "`bpmn-js` nicht laden lässt. Wünscht der Nutzer sie direkt, ergänze `--ansicht offline`.\n\n"
             "Das Skript nennt die Ansicht in der Zeile „Darstellung“, sie steht auch unten auf der Seite. Nenne sie "
             "dem Nutzer genau mit diesem Namen. Die Offline view (SVG) ist ein vollständiges Ergebnis, `bpmn-js` "
             "musst du dafür nicht selbst installieren."))

    # Nummer des Agensi-Pakets, es wird unabhängig von den anderen weitergezählt
    for datei in ("SKILL.md", "assets/vorschau.html", "assets/ko_werkzeug.html", skript):
        texte[datei] = re.sub(r'(V(?:ersion|ERSION)(?: = "| )|version: ")\d+\.\d+', r"\g<1>" + VERSION, texte[datei])
    vorlage = texte["assets/vorschau.html"]
    if "'''" in vorlage or not vorlage.endswith("\n"):
        raise SystemExit("vorschau.html lässt sich nicht in erstelle_modell.py einbetten.")
    ersetze(skript, ('VORLAGE = ""\n', f"VORLAGE = r'''{vorlage}'''\n"))
    for datei, text in texte.items():
        dateien[f"{NAME}/{datei}"] = text.encode("utf-8")
    return dateien
