#!/usr/bin/env python3
"""Erzeugt ko-modell.json aus ko_werkzeug.html. Nach jeder Änderung an der Seite ausführen."""
import json
from pathlib import Path

HIER = Path(__file__).resolve().parent
SEITE = HIER.parents[1] / "skills" / "adonis-bpmn-ko" / "assets" / "ko_werkzeug.html"
NAME = "ko_modell_anzeigen"
KENNUNG = "5c0f7a52-3d0e-4b7c-9a41-7e2b8d16c3f0"

# "</" maskieren, damit der Code auch innerhalb eines script-Elements gültig bleibt
seite = json.dumps(SEITE.read_text(encoding="utf-8"), ensure_ascii=False).replace("</", "<\\/")
code = f"""function {NAME}(params) {{
  const seite = {seite};
  const liste = String(params.schrittliste || "").replace(/<\\//g, "< /");
  return seite.replace("%%SCHRITTE%%", () => liste);
}}"""

plugin = {
    "id": KENNUNG,
    "uuid": KENNUNG,
    "title": "KO-Modell für ADONIS",
    "overviewMarkdown": "Zeichnet aus der Schrittliste des Skills adonis-bpmn-ko das Prozessmodell "
                        "und stellt es als BPMN-2.0-Datei für ADONIS bereit.",
    "authenticationType": "AUTH_TYPE_NONE",
    "userSettings": [],
    "dynamicContextEndpoints": [],
    "pluginFunctions": [{
        "id": "b3a9c1de-6f24-4c58-8e07-1d95f0a7e642",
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
(HIER / "ko-modell.json").write_text(json.dumps(plugin, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
