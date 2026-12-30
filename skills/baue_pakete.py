#!/usr/bin/env python3
"""Baut alle Pakete des Skills mit seiner Versionsnummer.

Aufruf:  python3 skills/baue_pakete.py ZIELORDNER

adonis-bpmn-ko-X.zip          vollständiger Skill mit bpmn-js, z. B. für Claude Chat
adonis-bpmn-ko-X-agensi.zip   Skill für Agensi, ohne bpmn-js
adonis-ko-typingmind-X.zip    Paket für TypingMind: Skill, beide Plugins, Anleitung

Bei Agensi läuft jedes Skript allein aus einer temporären Datei und kann keine
anderen Dateien des Pakets lesen. Deshalb wird assets/vorschau.html dort in
erstelle_modell.py eingebettet, und die Seite nutzt die einfache Darstellung.
Dieselbe leichte Fassung liegt im Paket für TypingMind.
"""
import io
import re
import runpy
import sys
import zipfile
from pathlib import Path

HIER = Path(__file__).resolve().parent
SKILL = HIER / "adonis-bpmn-ko"
PLUGINS = HIER.parent / "plugins" / "typingmind"
PLATZ = 'VORLAGE = ""\n'


def lies(pfad):
    return pfad.read_bytes().replace(b"\r\n", b"\n")


def packe(dateien):
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as paket:
        for name, inhalt in dateien.items():
            paket.writestr(name, inhalt)
    return puffer.getvalue()


def skill(leicht):
    dateien = {}
    for datei in sorted(SKILL.rglob("*")):
        teile = datei.relative_to(SKILL).parts
        if datei.is_file() and "__pycache__" not in teile and not (leicht and "bpmn-js" in teile):
            dateien["/".join((SKILL.name, *teile))] = lies(datei)
    if leicht:
        vorlage = lies(SKILL / "assets" / "vorschau.html").decode("utf-8")
        name = f"{SKILL.name}/scripts/erstelle_modell.py"
        text = dateien[name].decode("utf-8")
        if "'''" in vorlage or not vorlage.endswith("\n") or text.count(PLATZ) != 1:
            sys.exit("vorschau.html lässt sich nicht in erstelle_modell.py einbetten.")
        dateien[name] = text.replace(PLATZ, f"VORLAGE = r'''{vorlage}'''\n").encode("utf-8")
        name = f"{SKILL.name}/assets/ko_werkzeug.html"
        dateien[name] = re.sub(rb"<!--BPMN_JS-->.*?<!--/BPMN_JS-->\n", b"", dateien[name], flags=re.S)
    return packe(dateien)


def version():
    """Versionsnummer aus SKILL.md, muss in allen Dateien gleich sein."""
    nummer = re.search(r'version: "(.+?)"', lies(SKILL / "SKILL.md").decode("utf-8"))[1]
    for datei in ("SKILL.md", "assets/vorschau.html", "assets/ko_werkzeug.html", "scripts/erstelle_modell.py"):
        gefunden = set(re.findall(r'V(?:ersion|ERSION)(?: = ")? ?(\d+(?:\.\d+)+)', lies(SKILL / datei).decode("utf-8")))
        if gefunden != {nummer}:
            sys.exit(f"{datei}: Version {gefunden or 'fehlt'} statt {nummer}")
    return nummer


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ziel, v = Path(sys.argv[1]), version()
    runpy.run_path(str(PLUGINS / "baue_plugin.py"))
    ziel.mkdir(parents=True, exist_ok=True)
    anleitung = lies(HIER / "ANLEITUNG_TYPINGMIND.txt").decode("utf-8").replace("%%VERSION%%", v)
    leicht = skill(leicht=True)
    pakete = {
        f"adonis-bpmn-ko-{v}.zip": skill(leicht=False),
        f"adonis-bpmn-ko-{v}-agensi.zip": leicht,
        f"adonis-ko-typingmind-{v}.zip": packe({
            # Zeilenenden und BOM für den Windows-Editor
            "ANLEITUNG.txt": anleitung.replace("\n", "\r\n").encode("utf-8-sig"),
            f"adonis-bpmn-ko-{v}-leicht.zip": leicht,
            f"KO-Modell-{v}-bpmnio.json": lies(PLUGINS / "ko-modell-bpmnio.json"),
            f"KO-Modell-{v}-farbig.json": lies(PLUGINS / "ko-modell.json"),
        }),
    }
    for name, inhalt in pakete.items():
        (ziel / name).write_bytes(inhalt)
        print(f"{name}: {len(inhalt) // 1024} KB")


if __name__ == "__main__":
    main()
