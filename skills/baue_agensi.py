#!/usr/bin/env python3
"""Baut die ZIP-Datei des Skills für Agensi.

Aufruf:  python3 skills/baue_agensi.py ZIEL.zip

Bei Agensi läuft jedes Skript allein aus einer temporären Datei und kann keine
anderen Dateien des Pakets lesen. Deshalb wird assets/vorschau.html in
erstelle_modell.py eingebettet. assets/bpmn-js entfällt, die Seite nutzt dort die
einfache Darstellung.
"""
import re
import sys
import zipfile
from pathlib import Path

SKILL = Path(__file__).resolve().parent / "adonis-bpmn-ko"
PLATZ = 'VORLAGE = ""\n'


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    vorlage = (SKILL / "assets" / "vorschau.html").read_text(encoding="utf-8")
    if "'''" in vorlage or not vorlage.endswith("\n"):
        sys.exit("vorschau.html lässt sich so nicht einbetten.")
    with zipfile.ZipFile(sys.argv[1], "w", zipfile.ZIP_DEFLATED) as paket:
        for datei in sorted(SKILL.rglob("*")):
            pfad = datei.relative_to(SKILL)
            if not datei.is_file() or "bpmn-js" in pfad.parts or "__pycache__" in pfad.parts:
                continue
            inhalt = datei.read_bytes().replace(b"\r\n", b"\n")
            if datei.name == "erstelle_modell.py":
                text = inhalt.decode("utf-8")
                if text.count(PLATZ) != 1:
                    sys.exit("Platz für die Vorlage in erstelle_modell.py nicht gefunden.")
                inhalt = text.replace(PLATZ, f"VORLAGE = r'''{vorlage}'''\n").encode("utf-8")
            if datei.name == "ko_werkzeug.html":
                inhalt = re.sub(rb"<!--BPMN_JS-->.*?<!--/BPMN_JS-->\n", b"", inhalt, flags=re.S)
            paket.writestr(f"{SKILL.name}/{pfad.as_posix()}", inhalt)


if __name__ == "__main__":
    main()
