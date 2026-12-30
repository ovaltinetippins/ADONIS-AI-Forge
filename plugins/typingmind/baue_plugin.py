#!/usr/bin/env python3
"""Erzeugt die Dateien für TypingMind aus ko_werkzeug.html. Nach jeder Änderung an der Seite ausführen.

ko-modell.json          Plugin mit einfacher Zeichnung
ko-modell-bpmnio.json   Plugin mit bpmn-js, Darstellung wie auf bpmn.io
ko_werkzeug_bpmnio.html eigenständige Seite mit bpmn-js
"""
import json
import re
from pathlib import Path

HIER = Path(__file__).resolve().parent
ASSETS = HIER.parents[1] / "skills" / "adonis-bpmn-ko" / "assets"
NAME = "ko_modell_anzeigen"
BLOCK = re.compile(r"<!--BPMN_JS-->.*?<!--/BPMN_JS-->\n", re.S)


def seite(mit_bpmn_js):
    """Werkzeugseite als eine Datei, die Bibliothek samt Lizenztext eingesetzt oder weggelassen."""
    html = (ASSETS / "ko_werkzeug.html").read_text(encoding="utf-8")
    ersatz = ""
    if mit_bpmn_js:
        code, stil, lizenz = ((ASSETS / "bpmn-js" / n).read_text(encoding="utf-8") for n in
                              ("bpmn-navigated-viewer.production.min.js", "bpmn-js.css", "LICENSE"))
        ersatz = f"<!--\nbpmn-js\n{lizenz}-->\n<style>\n{stil}</style>\n<script>\n{code}\n</script>\n"
    html, zahl = BLOCK.subn(lambda _: ersatz, html)
    if zahl != 1:
        raise SystemExit("Platz für bpmn-js in ko_werkzeug.html nicht gefunden.")
    return html


def schreibe_plugin(datei, titel, kennung, funktion, html):
    # "</" maskieren, damit der Code auch innerhalb eines script-Elements gültig bleibt
    text = json.dumps(html, ensure_ascii=False).replace("</", "<\\/")
    code = f"""function {NAME}(params) {{
  const seite = {text};
  const liste = String(params.schrittliste || "").replace(/<\\//g, "< /");
  return seite.replace("%%SCHRITTE%%", () => liste);
}}"""
    plugin = {
        "id": kennung,
        "uuid": kennung,
        "title": titel,
        "overviewMarkdown": "Zeichnet aus der Schrittliste des Skills adonis-bpmn-ko das Prozessmodell "
                            "und stellt es als BPMN-2.0-Datei für ADONIS bereit.",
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
                "description": "Zeigt ein KO-Prozessmodell (Kunde und Organisation) als Diagramm und stellt die "
                               "BPMN-Datei für ADONIS bereit. Aufrufen, sobald die Schrittliste nach dem Skill "
                               "adonis-bpmn-ko fertig ist.",
                "parameters": {
                    "type": "object",
                    "required": ["schrittliste"],
                    "properties": {"schrittliste": {
                        "type": "string",
                        "description": "Vollständige Schrittliste, eine Zeile je Element, Felder mit | getrennt, "
                                       "beginnend mit PROZESS, KUNDE und ORGANISATION.",
                    }},
                },
            },
            "code": code,
        }],
    }
    (HIER / datei).write_text(json.dumps(plugin, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


version = re.search(r'version: "(.+?)"', (ASSETS.parent / "SKILL.md").read_text(encoding="utf-8"))[1]
schreibe_plugin("ko-modell.json", f"KO-Modell {version} farbig",
                "5c0f7a52-3d0e-4b7c-9a41-7e2b8d16c3f0", "b3a9c1de-6f24-4c58-8e07-1d95f0a7e642", seite(False))
schreibe_plugin("ko-modell-bpmnio.json", f"KO-Modell {version} bpmn.io",
                "d27b4e90-81c6-4f3a-b5d2-06e9a7c41f58", "7e15d0b8-2a9c-4d67-93fe-c84b60a2f719", seite(True))
(HIER / "ko_werkzeug_bpmnio.html").write_text(seite(True), encoding="utf-8")
