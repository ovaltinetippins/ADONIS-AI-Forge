#!/usr/bin/env python3
"""Baut alle Pakete der Skills mit ihrer Versionsnummer.

Aufruf:  python3 skills/baue_pakete.py ZIELORDNER

bpmn-adonis-ko-X-claude.zip       vollständiger Skill mit bpmn-js, z. B. für Claude Chat
bpmn-adonis-co-Y-agensi.zip       Skill für Agensi mit eigenem Namen und eigener Version, siehe agensi.py
bpmn-adonis-ko-X-typingmind-skill.zip   Skill KO für TypingMind
bpmn-adonis-koi-Z-claude.zip      vollständiger Skill mit den Pools Kunde, IT und Organisation, für Claude
bpmn-adonis-koi-Z-typingmind-skill.zip  Skill KOI für TypingMind
bpmn-adonis-plugin-P-....json     ein Plugin für alle Skills in TypingMind, als bpmn.io view oder Offline view (SVG)
moritz-M-claude.zip               Interview zur Prozessaufnahme, übergibt an die anderen Skills

TypingMind erhält eigene kurze Skills ohne Skripte und XML-Vorlagen aus
plugins/typingmind/skill und skill-koi, dort zeichnet immer das Plugin.
"""
import io
import re
import sys
import zipfile
from pathlib import Path

import agensi

sys.path.append(str(Path(__file__).resolve().parents[1] / "plugins" / "typingmind"))
import baue_plugin

HIER = Path(__file__).resolve().parent
SKILL = HIER / "bpmn-adonis-ko"
SKILL_KOI = HIER / "bpmn-adonis-koi"
SKILL_MORITZ = HIER / "moritz"
PLUGINS = HIER.parent / "plugins" / "typingmind"


def lies(pfad):
    return pfad.read_bytes().replace(b"\r\n", b"\n")


def packe(dateien):
    puffer = io.BytesIO()
    with zipfile.ZipFile(puffer, "w", zipfile.ZIP_DEFLATED) as paket:
        for name, inhalt in dateien.items():
            paket.writestr(name, inhalt)
    return puffer.getvalue()


def skill(fuer_agensi=False, ordner=SKILL):
    dateien = {}
    for datei in sorted(ordner.rglob("*")):
        teile = datei.relative_to(ordner).parts
        if datei.is_file() and "__pycache__" not in teile and not (fuer_agensi and "bpmn-js" in teile):
            dateien["/".join((ordner.name, *teile))] = lies(datei)
    return packe(agensi.anpassen(dateien, version()) if fuer_agensi else dateien)


def typingmind(vorlage, ordner):
    """Skill für TypingMind: eine SKILL.md mit der Schrittliste darin. Er zeichnet über das gemeinsame Plugin."""
    # Überschriften eine Ebene tiefer, weil die Liste Teil der SKILL.md wird
    liste = re.sub(r"^#", "##", lies(ordner / "references" / "schrittliste.md").decode("utf-8"), flags=re.M)
    liste = re.sub(r"^Inhalt: .*\n\n", "", liste, flags=re.M).replace("das Skript", "das Werkzeug").replace("Das Skript", "Das Werkzeug")
    text = lies(vorlage).decode("utf-8")
    for marke, inhalt in (("UEBERGEBEN", lies(PLUGINS / "uebergeben.md").decode("utf-8").strip()), ("SCHRITTLISTE", liste.strip()),
                          ("VERSION", re.search(r'version: "(.+?)"', lies(ordner / "SKILL.md").decode("utf-8"))[1])):
        text = text.replace(f"%%{marke}%%", inhalt)
    return packe({f"{ordner.name}/SKILL.md": text.encode("utf-8"), f"{ordner.name}/LICENSE": lies(ordner / "LICENSE")})


def plugins(arten):
    """Beide gemeinsamen Plugins für TypingMind, gebraucht wird nur eines davon."""
    return {f"bpmn-adonis-plugin-{baue_plugin.VERSION}-{name}.json": baue_plugin.plugin(arten, mit).encode("utf-8")
            for name, mit in (("bpmnio-view", True), ("offline-view", False))}


def version(ordner=SKILL):
    """Versionsnummer aus SKILL.md, muss in allen Dateien gleich sein."""
    nummer = re.search(r'version: "(.+?)"', lies(ordner / "SKILL.md").decode("utf-8"))[1]
    for datei in ("SKILL.md", "assets/vorschau.html", "assets/ko_werkzeug.html", "scripts/erstelle_modell.py"):
        if not (ordner / datei).is_file() and ordner != SKILL:  # KOI hat kein Werkzeug für Chats ohne Codeausführung, Moritz besteht nur aus Text
            continue
        gefunden = set(re.findall(r'V(?:ersion|ERSION)(?: = ")? ?(\d+(?:\.\d+)+)', lies(ordner / datei).decode("utf-8")))
        if gefunden != {nummer}:
            sys.exit(f"{datei}: Version {gefunden or 'fehlt'} statt {nummer}")
    return nummer


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    ziel, v, v_koi = Path(sys.argv[1]), version(), version(SKILL_KOI)
    baue_plugin.main()
    ziel.mkdir(parents=True, exist_ok=True)
    pakete = {
        f"bpmn-adonis-ko-{v}-claude.zip": skill(),
        f"bpmn-adonis-koi-{v_koi}-claude.zip": skill(ordner=SKILL_KOI),
        f"bpmn-adonis-koi-{v_koi}-typingmind-skill.zip": typingmind(PLUGINS / "skill-koi" / "SKILL.md", SKILL_KOI),
        f"moritz-{version(SKILL_MORITZ)}-claude.zip": skill(ordner=SKILL_MORITZ),
        f"{agensi.NAME_AGENSI}-{agensi.VERSION}-agensi.zip": skill(fuer_agensi=True),
        f"bpmn-adonis-ko-{v}-typingmind-skill.zip": typingmind(PLUGINS / "skill" / "SKILL.md", SKILL),
        **plugins([baue_plugin.KO, baue_plugin.KOI]),
    }
    for name, inhalt in pakete.items():
        (ziel / name).write_bytes(inhalt)
        print(f"{name}: {len(inhalt) // 1024} KB")


if __name__ == "__main__":
    main()
