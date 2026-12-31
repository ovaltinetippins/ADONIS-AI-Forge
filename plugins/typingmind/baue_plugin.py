#!/usr/bin/env python3
"""Erzeugt die Dateien für TypingMind. Nach jeder Änderung an ko_werkzeug.html oder koi_werkzeug.html ausführen.

plugin-bpmnio-view.json   Plugin für alle BPMN-ADONIS-Skills mit bpmn-js, bpmn.io view
plugin-offline-view.json  dasselbe Plugin mit eigener Zeichnung, Offline view (SVG)
ko_werkzeug_bpmnio.html   eigenständige Seite für KO mit bpmn-js
"""
import json
import re
import uuid
from pathlib import Path

HIER = Path(__file__).resolve().parent
SKILLS = HIER.parents[1] / "skills"
ASSETS = SKILLS / "bpmn-adonis-ko" / "assets"
VERSION = "1.1"  # Version des Plugins, erhöhen bei jeder Änderung an einer der Seiten
NAME = "bpmn_modell_anzeigen"
KO = {"art": "KO", "inhalt": "Kunde und Organisation", "seite": ASSETS / "ko_werkzeug.html"}
KOI = {"art": "KOI", "inhalt": "Kunde, IT und Organisation", "muster": r"^\W*(?:[a-z]{0,2}\d+\W+)?IT\W*\|", "seite": HIER / "koi_werkzeug.html"}
BLOCK = re.compile(r"<!--BPMN_JS-->.*?<!--/BPMN_JS-->\n", re.S)


def bibliothek():
    """bpmn-js samt Lizenztext zum Einsetzen in eine Seite."""
    code, stil, lizenz = ((ASSETS / "bpmn-js" / n).read_text(encoding="utf-8") for n in
                          ("bpmn-navigated-viewer.production.min.js", "bpmn-js.css", "LICENSE"))
    return f"<!--\nbpmn-js\n{lizenz}-->\n<style>\n{stil}</style>\n<script>\n{code}\n</script>\n"


def seite(art, ersatz):
    """Werkzeugseite als eine Datei, mit ersatz an der Stelle von bpmn-js."""
    html, zahl = BLOCK.subn(lambda _: ersatz, art["seite"].read_text(encoding="utf-8"))
    if zahl != 1:
        raise SystemExit("Platz für bpmn-js nicht gefunden: " + art["seite"].name)
    return html


def plugin(arten, mit_bpmn_js):
    """Plugin als JSON-Text für den Import in TypingMind. Es wählt die Seite passend zur Schrittliste."""
    titel = f"BPMN ADONIS {VERSION} · " + ("bpmn.io view" if mit_bpmn_js else "Offline view (SVG)")
    namen = [a["art"] for a in arten]
    # Eigene Kennung je Titel und Umfang, damit sich verschiedene Fassungen beim Import nicht vermischen
    kennung, funktion = (str(uuid.uuid5(uuid.NAMESPACE_URL, f"bpmn-adonis/{'+'.join(namen)}/{titel}/{teil}")) for teil in ("plugin", "funktion"))

    def js(wert):  # "</" maskieren, damit der Code auch innerhalb eines script-Elements gültig bleibt
        return json.dumps(wert, ensure_ascii=False).replace("</", "<\\/")

    seiten = {}
    for a in arten:
        html = seite(a, "<!--BPMN_JS-->\n")
        fuss = re.search(r"Version [\d.]+(?=</p>)", html)[0]
        seiten[a["art"]] = html.replace(fuss + "</p>", f"{fuss} · Plugin {VERSION}</p>")
    muster = {a["art"]: a["muster"] for a in arten if "muster" in a}
    ohne = [a["art"] for a in arten if not a.get("kuerzel")]
    code = f"""function {NAME}(params) {{
  const bibliothek = {js(bibliothek() if mit_bpmn_js else "")};
  const seiten = {js(seiten)};
  const muster = {js(muster)};
  const liste = String(params.schrittliste || "").replace(/<\\//g, "< /");
  const zeilen = liste.includes("\\n") ? liste : liste.replace(/\\\\n/g, "\\n");
  // Die Schreibweise der Liste zählt mehr als die Angabe der KI
  const kurz = s => String(s || "").toLowerCase().replace(/[^a-z]/g, "");
  const art = Object.keys(muster).find(a => new RegExp(muster[a], "m").test(zeilen))
    || Object.keys(seiten).find(a => kurz(a) === kurz(params.modellart)) || "KO";
  // Ein Kürzel wie "k1" vor der Zeilenart ist in den Listen ohne Kürzel ohne Bedeutung, Trennzeilen von Tabellen auch
  const klar = {js(ohne)}.includes(art) ? zeilen.replace(/^[ \\t|:-]*---[ \\t|:-]*$/gm, "")
    .replace(/^([^\\w\\n]*)[a-z]{{0,2}}\\d+[^\\w\\n]*\\|[^\\w\\n]*(?=(?:[A-Z]{{4,}}|IT)\\W*\\|)/gm, "$1") : liste;
  return seiten[art].replace("<!--BPMN_JS-->", () => bibliothek).replace("%%SCHRITTE%%", () => klar);
}}"""
    inhalt = {
        "id": kennung,
        "uuid": kennung,
        "title": titel,
        "overviewMarkdown": f"Zeichnet Prozessmodelle aus den Schrittlisten der BPMN-ADONIS-Skills ({', '.join(namen)}) "
                            "und stellt sie als BPMN-2.0-Datei für ADONIS bereit.",
        "authenticationType": "AUTH_TYPE_NONE",
        "userSettings": [],
        "dynamicContextEndpoints": [],
        "pluginFunctions": [{
            "id": funktion,
            "name": NAME,
            "implementationType": "javascript",
            "outputType": "render_html",
            "openaiSpec": {
                "name": NAME,
                "description": "Zeigt ein Prozessmodell als Diagramm und stellt die BPMN-Datei für ADONIS bereit. Einziger Weg zum "
                               "fertigen Modell, eigener Code ist dafür nicht nötig. Aufrufen, sobald die Schrittliste eines "
                               "BPMN-ADONIS-Skills fertig ist.",
                "parameters": {
                    "type": "object",
                    "required": ["modellart", "schrittliste"],
                    "properties": {
                        "modellart": {
                            "type": "string",
                            "enum": namen,
                            "description": "Skill, aus dem die Schrittliste stammt: " + ", ".join(f"{a['art']} ({a['inhalt']})" for a in arten),
                        },
                        "schrittliste": {
                            "type": "string",
                            "description": "Vollständige Schrittliste nach den Regeln dieses Skills, eine Zeile je Element, "
                                           "Felder mit | getrennt, beginnend mit PROZESS.",
                        },
                    },
                },
            },
            "code": code,
        }],
    }
    return json.dumps(inhalt, ensure_ascii=False, indent=2) + "\n"


def main():
    (HIER / "plugin-bpmnio-view.json").write_text(plugin([KO, KOI], True), encoding="utf-8")
    (HIER / "plugin-offline-view.json").write_text(plugin([KO, KOI], False), encoding="utf-8")
    (HIER / "ko_werkzeug_bpmnio.html").write_text(seite(KO, bibliothek()), encoding="utf-8")


if __name__ == "__main__":
    main()
