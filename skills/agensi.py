"""Anpassungen des Skills bpmn-adonis-ko für das Agensi-Paket, genutzt von baue_pakete.py.

Bei Agensi läuft jedes Skript allein aus einer temporären Datei und kann keine
anderen Dateien des Pakets lesen. Deshalb steckt die Diagrammseite dort im
Skript. Die Bibliothek bpmn-js lädt es als öffentliches npm-Paket. Klappt das
nicht, nutzt die Seite die eigene Zeichnung.

bpmn.io view         Darstellung mit bpmn-js
Offline view (SVG)   eigene Zeichnung, braucht kein Internet
"""
import re

NAME = "bpmn-adonis-ko"
# Bei Agensi heißt der Skill anders und hat eine eigene Versionsnummer. CO: Customer/Organisation
NAME_AGENSI = "bpmn-adonis-co"
TITEL = "BPMN Diagram for ADONIS (Customer/Organisation)"
VERSION = "4.3"
HINWEIS = "Independent skill, not a product of BOC Group, the maker of ADONIS."
# Kurzbeschreibung für das Angebot, das Formular von Agensi liest sie aus SKILL.md (höchstens 300 Zeichen)
SUMMARY = ("Turns the description of an administrative process into a BPMN 2.0 model for import into ADONIS, including "
           "a diagram. CO: customer and organisation each get their own pool. " + HINWEIS)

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


# Speichern und Textansicht der Diagrammseite. Im Claude-Paket fehlen sie, weil dort die BPMN-Datei
# selbst im Chat liegt. Jeder Teil steht vor der genannten Stelle in vorschau.html.
SPEICHERN = (
    ('</header>\n',
     r'''  <button id="laden">BPMN-Datei speichern</button>
  <button id="zeigen">BPMN-Text anzeigen</button>
'''),
    ('<p id="version">',
     r'''<textarea id="text" readonly hidden aria-label="BPMN-Text"></textarea>
'''),
    ('#version { flex',
     r'''#text { display: block; box-sizing: border-box; width: calc(100% - 28px); height: 260px; margin: 0 14px 14px; font: 12px/1.4 Consolas, monospace; }
'''),
    ('</style>\n<!--%%BPMN_JS',
     r'''.bpmnio #text { flex: none; }
'''),
    ('  // Darstellung mit bpmn-js, falls',
     r'''  function dateiname(titel) {
    var u = { "ä": "ae", "ö": "oe", "ü": "ue", "Ä": "Ae", "Ö": "Oe", "Ü": "Ue", "ß": "ss" };
    return "ADONIS_KO_" + titel.replace(/[äöüÄÖÜß]/g, function (z) { return u[z]; }).replace(/[^A-Za-z0-9]+/g, "_").replace(/^_|_$/g, "") + ".bpmn";
  }

'''),
    ('  if (window.BpmnJS) {',
     r'''  $("zeigen").onclick = function () {
    var t = $("text");
    t.value = xml;
    t.hidden = !t.hidden;
    $("zeigen").textContent = t.hidden ? "BPMN-Text anzeigen" : "BPMN-Text ausblenden";
    window.dispatchEvent(new Event("resize"));
    if (!t.hidden) { t.focus(); t.select(); }
  };
  $("laden").onclick = function () {
    var a = document.createElement("a");
    a.href = URL.createObjectURL(new Blob([xml], { type: "application/xml" }));
    a.download = dateiname(ansicht ? ansicht.titel : "Modell");
    document.body.appendChild(a);
    a.click();
    a.remove();
  };
'''),
)


def umbenennen(text, version):
    """Name, Abkürzung CO statt KO und Versionsnummer. Die Funktion ko_modell_anzeigen behält ihren Namen."""
    for alt, neu in (
            ("BPMN ADONIS KO", TITEL), ("ADONIS_KO_", "ADONIS_CO_"), (NAME, NAME_AGENSI),
            ("ko_werkzeug", "co_werkzeug"), ("vorlage_ko", "vorlage_co"),
            ("KO-Modell", "CO-Modell"), ("KO-Werkzeug", "CO-Werkzeug"),
            (f"Version {version}", f"Version {VERSION}"), (f'version: "{version}"', f'version: "{VERSION}"'),
            (f'VERSION = "{version}"', f'VERSION = "{VERSION}"')):
        text = text.replace(alt, neu)
    if re.search(r"\bKO\b", text):
        raise SystemExit("Agensi: Die Abkürzung KO steht noch im Paket.")
    return text


def anpassen(dateien, version):
    """Ersetzt in den Dateien {Pfad: Inhalt} alles, was bei Agensi anders ist."""
    texte = {}

    def ersetze(datei, *paare):
        text = texte.get(datei) or dateien[f"{NAME}/{datei}"].decode("utf-8")
        for alt, neu in paare:
            if text.count(alt) != 1:
                raise SystemExit(f"Agensi, {datei}: Stelle {text.count(alt)}-mal gefunden: {alt[:60]}")
            text = text.replace(alt, neu)
        texte[datei] = text

    text = dateien[f"{NAME}/assets/ko_werkzeug.html"].decode("utf-8")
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
            # Die Übergabe-Hinweise gelten nur für Claude Chat
            (text[text.index("def uebergabe("):text.index("def main():")], ""),
            ("        code = pruefe_bpmn.main([str(ziel)])\n        if code == 0:\n            uebergabe(ziel, seite)\n        return code\n",
             "        return pruefe_bpmn.main([str(ziel)])\n"))

    ersetze("SKILL.md",
            ("# BPMN ADONIS KO: Modelle mit Kunde und Organisation\n", f"# {TITEL}\n\n{HINWEIS}\n"),
            (f"Dieser Skill heißt BPMN ADONIS KO, Version {version}.",
             "CO steht für Customer/Organisation, im Modell heißen die Pools Kunde und Organisation. "
             f"Dieser Skill heißt {TITEL}, Version {version}."),
            ("Pools Kunde und Organisation (KO),", "Pools Kunde und Organisation (Customer/Organisation, CO),"),
            ("für Modelle mit IT-Pool (KOI)", "für Modelle mit IT-Pool"),
            (f"name: {NAME}\n", f"name: {NAME}\nsummary: '{SUMMARY}'\n"),
            ("Liegt bpmn-js in assets/bpmn-js bei, gilt dafür die eigene Lizenz dort.",
             "Die bpmn.io view nutzt das npm-Paket bpmn-js, für das eine eigene Lizenz gilt."),
            ("Ohne sie, z. B. in TypingMind,",
             "Für die bpmn.io view Internetzugang zu registry.npmjs.org, sonst Offline view (SVG). Ohne Codeausführung"),
            ("Liegt die Bibliothek bpmn-js in `assets/bpmn-js` bei, setzt das Skript sie in die Seite ein, und die Seite "
             "zeigt die „bpmn.io view“, sonst die eigene Zeichnung „Offline view (SVG)“. Lies die Dateien in diesem Ordner nicht, sie sind sehr groß. "
             "Das bpmn.io-Logo im Diagramm muss laut Lizenz sichtbar bleiben.",
             "\n\n**Zwei Ansichten,** die BPMN-Datei ist in beiden gleich:\n\n"
             "- **bpmn.io view:** Standard. Das Skript lädt dafür das öffentliche npm-Paket `bpmn-js` 18.33.1 und prüft "
             "seine Prüfsumme. Der Schritt ist optional, das Modell entsteht auch ohne ihn. Das bpmn.io-Logo im Diagramm muss laut Lizenz sichtbar bleiben.\n"
             "- **Offline view (SVG):** eigene Zeichnung ohne Internet. Das Skript nimmt sie von selbst, wenn sich "
             "`bpmn-js` nicht laden lässt. Wünscht der Nutzer sie direkt, ergänze `--ansicht offline`.\n\n"
             "Das Skript nennt die Ansicht in der Zeile „Darstellung“, sie steht auch unten auf der Seite. Nenne sie "
             "dem Nutzer genau mit diesem Namen. Die Offline view (SVG) ist ein vollständiges Ergebnis, `bpmn-js` "
             "musst du dafür nicht selbst installieren."))

    fuss = f"Version {version}</p>"
    fuss_neu = f'Version {version}<br><span lang="en">{HINWEIS}</span></p>'
    ersetze("assets/ko_werkzeug.html", (fuss, fuss_neu))
    ersetze("assets/vorschau.html", (fuss, fuss_neu), *((stelle, teil + stelle) for stelle, teil in SPEICHERN))
    vorlage = texte["assets/vorschau.html"]
    if "'''" in vorlage or not vorlage.endswith("\n"):
        raise SystemExit("vorschau.html lässt sich nicht in erstelle_modell.py einbetten.")
    ersetze(skript, ('VORLAGE = ""\n', f"VORLAGE = r'''{vorlage}'''\n"))
    for datei, text in texte.items():
        dateien[f"{NAME}/{datei}"] = text.encode("utf-8")
    return {umbenennen(pfad, version): umbenennen(inhalt.decode("utf-8"), version).encode("utf-8")
            for pfad, inhalt in dateien.items()}
