#!/usr/bin/env python3
"""Baut alle Pakete der Skills mit ihrer Versionsnummer.

Aufruf:  python3 skills/baue_pakete.py ZIELORDNER

bpmn-adonis-ko-X-claude.zip       vollständiger Skill mit bpmn-js, z. B. für Claude Chat
bpmn-adonis-co-Y-agensi.zip       Skill für Agensi mit eigenem Namen und eigener Version, siehe agensi.py
bpmn-adonis-ko-X-typingmind.zip   Paket für TypingMind: Skill, beide Plugins, Anleitung
bpmn-adonis-koi-Z-claude.zip      vollständiger Skill mit den Pools Kunde, IT und Organisation, für Claude
bpmn-adonis-koi-Z-typingmind.zip  derselbe Skill für TypingMind, aufgebaut wie das Paket für KO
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


def skill_typingmind(v):
    name = SKILL.name
    liste = lies(SKILL / "references" / "schrittliste.md").decode("utf-8").replace("# Schrittliste", "## Schrittliste", 1)
    text = lies(PLUGINS / "skill" / "SKILL.md").decode("utf-8")
    text = text.replace("%%SCHRITTLISTE%%", liste.strip()).replace("%%VERSION%%", v)
    return packe({f"{name}/SKILL.md": text.encode("utf-8"), f"{name}/LICENSE": lies(SKILL / "LICENSE")})


def typingmind_weitere(art, kurz, vorlage, ordner, v, beispiel, dauer=""):
    """Paket für TypingMind mit Skill, beiden Plugins, Seite und Anleitung, für die Varianten neben KO."""
    def tiefer(text):  # Überschriften eine Ebene tiefer, dort steht die Liste in der SKILL.md
        return re.sub(r"^#", "##", text, flags=re.M)

    liste = lies(ordner / "references" / "schrittliste.md").decode("utf-8")
    liste = re.sub(r"^Inhalt: .*\n\n", "", tiefer(liste), flags=re.M).replace("das Skript", "das Werkzeug").replace("Das Skript", "Das Werkzeug")
    text = lies(vorlage).decode("utf-8")
    seitenname = f"{kurz.replace('-', '_')}_werkzeug"
    for marke, inhalt in (("UEBERGEBEN", lies(PLUGINS / "uebergeben.md").decode("utf-8").strip()), ("SCHRITTLISTE", liste.strip()), ("VERSION", v)):
        text = text.replace(f"%%{marke}%%", inhalt)
    anleitung = lies(PLUGINS / "ANLEITUNG_weitere.txt").decode("utf-8")
    for marke, inhalt in (("TITEL", art["titel"]), ("STRICH", "=" * len(f"{art['titel']} {v} für TypingMind")), ("SKILL", ordner.name), ("KURZ", kurz),
                          ("SEITE", seitenname), ("BEISPIEL", beispiel), ("DAUER", dauer), ("VERSION", v)):
        anleitung = anleitung.replace(f"%%{marke}%%", inhalt)
    teile = {k: t.encode("utf-8") for k, t in baue_plugin.erzeuge(art, v).items()}
    if f"{art['titel']}, Version {v}<".encode() not in teile["seite"]:
        sys.exit(f"{art['seite'].name}: Version passt nicht zu {v}")
    return packe({
        "ANLEITUNG.txt": anleitung.replace("\n", "\r\n").encode("utf-8-sig"),
        f"1-Skill-{ordner.name}-{v}.zip": packe({f"{ordner.name}/SKILL.md": text.encode("utf-8"), f"{ordner.name}/LICENSE": lies(ordner / "LICENSE")}),
        f"2-Plugin-{kurz}-bpmnio-view-{v}.json": teile["bpmnio"],
        f"2-Plugin-{kurz}-offline-view-{v}.json": teile["offline"],
        f"{seitenname}-{v}.html": teile["seite"],
    })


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
    anleitung = lies(PLUGINS / "ANLEITUNG.txt").decode("utf-8").replace("%%VERSION%%", v)
    pakete = {
        f"bpmn-adonis-ko-{v}-claude.zip": skill(),
        f"bpmn-adonis-koi-{v_koi}-claude.zip": skill(ordner=SKILL_KOI),
        f"bpmn-adonis-koi-{v_koi}-typingmind.zip": typingmind_weitere(
            baue_plugin.KOI, "koi", PLUGINS / "skill-koi" / "SKILL.md", SKILL_KOI, v_koi, "Bewohnerparkausweis online beantragen"),
        f"moritz-{version(SKILL_MORITZ)}-claude.zip": skill(ordner=SKILL_MORITZ),
        f"{agensi.NAME_AGENSI}-{agensi.VERSION}-agensi.zip": skill(fuer_agensi=True),
        f"bpmn-adonis-ko-{v}-typingmind.zip": packe({
            # Zeilenenden und BOM für den Windows-Editor
            "ANLEITUNG.txt": anleitung.replace("\n", "\r\n").encode("utf-8-sig"),
            f"1-Skill-bpmn-adonis-ko-{v}.zip": skill_typingmind(v),
            f"2-Plugin-bpmnio-view-{v}.json": lies(PLUGINS / "plugin-bpmnio-view.json"),
            f"2-Plugin-offline-view-{v}.json": lies(PLUGINS / "plugin-offline-view.json"),
            f"ko_werkzeug-{v}.html": lies(PLUGINS / "ko_werkzeug_bpmnio.html"),
        }),
    }
    for name, inhalt in pakete.items():
        (ziel / name).write_bytes(inhalt)
        print(f"{name}: {len(inhalt) // 1024} KB")


if __name__ == "__main__":
    main()
