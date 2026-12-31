#!/usr/bin/env python3
"""Erzeugt die Dateien für TypingMind aus ko_werkzeug.html. Nach jeder Änderung an der Seite ausführen.

plugin-offline-view.json  Plugin mit eigener Zeichnung, Offline view (SVG)
plugin-bpmnio-view.json   Plugin mit bpmn-js, bpmn.io view
ko_werkzeug_bpmnio.html   eigenständige Seite mit bpmn-js

Die Dateien für KOI entstehen aus koi_werkzeug.html erst beim Bauen der Pakete mit skills/baue_pakete.py.
"""
import json
import re
import uuid
from pathlib import Path

HIER = Path(__file__).resolve().parent
ASSETS = HIER.parents[1] / "skills" / "bpmn-adonis-ko" / "assets"
KO = {
    "name": "ko_modell_anzeigen", "titel": "BPMN ADONIS KO", "kennung": "adonis-ko", "modell": "KO-Prozessmodell (Kunde und Organisation)",
    "liste": "beginnend mit PROZESS, KUNDE und ORGANISATION", "seite": ASSETS / "ko_werkzeug.html"}
KOI = {
    "name": "koi_modell_anzeigen", "titel": "BPMN ADONIS KOI", "kennung": "adonis-koi", "modell": "KOI-Prozessmodell (Kunde, IT und Organisation)",
    "liste": "beginnend mit PROZESS, KUNDE, IT und ORGANISATION", "seite": HIER / "koi_werkzeug.html"}
BLOCK = re.compile(r"<!--BPMN_JS-->.*?<!--/BPMN_JS-->\n", re.S)


def seite(art, mit_bpmn_js):
    """Werkzeugseite als eine Datei, die Bibliothek samt Lizenztext eingesetzt oder weggelassen."""
    html = art["seite"].read_text(encoding="utf-8")
    ersatz = ""
    if mit_bpmn_js:
        code, stil, lizenz = ((ASSETS / "bpmn-js" / n).read_text(encoding="utf-8") for n in
                              ("bpmn-navigated-viewer.production.min.js", "bpmn-js.css", "LICENSE"))
        ersatz = f"<!--\nbpmn-js\n{lizenz}-->\n<style>\n{stil}</style>\n<script>\n{code}\n</script>\n"
    html, zahl = BLOCK.subn(lambda _: ersatz, html)
    if zahl != 1:
        raise SystemExit("Platz für bpmn-js nicht gefunden: " + art["seite"].name)
    return html


def plugin_text(art, titel, html):
    """Plugin als JSON-Text für den Import in TypingMind."""
    # Eigene Kennung je Titel, damit sich verschiedene Versionen beim Import nicht vermischen
    kennung, funktion = (str(uuid.uuid5(uuid.NAMESPACE_URL, f"{art['kennung']}/{titel}/{teil}")) for teil in ("plugin", "funktion"))
    # "</" maskieren, damit der Code auch innerhalb eines script-Elements gültig bleibt
    text = json.dumps(html, ensure_ascii=False).replace("</", "<\\/")
    code = f"""function {art["name"]}(params) {{
  const seite = {text};
  const liste = String(params.schrittliste || "").replace(/<\\//g, "< /");
  return seite.replace("%%SCHRITTE%%", () => liste);
}}"""
    plugin = {
        "id": kennung,
        "uuid": kennung,
        "title": titel,
        "overviewMarkdown": f"Zeichnet aus der Schrittliste des Skills {art['titel']} das Prozessmodell "
                            "und stellt es als BPMN-2.0-Datei für ADONIS bereit.",
        "authenticationType": "AUTH_TYPE_NONE",
        "userSettings": [],
        "dynamicContextEndpoints": [],
        "pluginFunctions": [{
            "id": funktion,
            "name": art["name"],
            "implementationType": "javascript",
            "outputType": "render_html",
            "openaiSpec": {
                "name": art["name"],
                "description": f"Zeigt ein {art['modell']} als Diagramm und stellt die "
                               "BPMN-Datei für ADONIS bereit. Einziger Weg zum fertigen Modell, eigener Code ist "
                               f"dafür nicht nötig. Aufrufen, sobald die Schrittliste des Skills {art['titel']} fertig ist.",
                "parameters": {
                    "type": "object",
                    "required": ["schrittliste"],
                    "properties": {"schrittliste": {
                        "type": "string",
                        "description": "Vollständige Schrittliste, eine Zeile je Element, Felder mit | getrennt, "
                                       + art["liste"] + ".",
                    }},
                },
            },
            "code": code,
        }],
    }
    return json.dumps(plugin, ensure_ascii=False, indent=2) + "\n"


def erzeuge(art, version):
    """Beide Plugins und die eigenständige Seite als Texte."""
    return {
        "offline": plugin_text(art, f"Offline view (SVG) · {art['titel']} {version}", seite(art, False)),
        "bpmnio": plugin_text(art, f"bpmn.io view · {art['titel']} {version}", seite(art, True)),
        "seite": seite(art, True),
    }


def main():
    version = re.search(r'version: "(.+?)"', (ASSETS.parent / "SKILL.md").read_text(encoding="utf-8"))[1]
    namen = {"offline": "plugin-offline-view.json", "bpmnio": "plugin-bpmnio-view.json", "seite": "ko_werkzeug_bpmnio.html"}
    for teil, inhalt in erzeuge(KO, version).items():
        (HIER / namen[teil]).write_text(inhalt, encoding="utf-8")


if __name__ == "__main__":
    main()
