#!/usr/bin/env python3
"""Erzeugt aus einer Schrittliste das BPMN-Modell und eine Seite mit dem Diagramm.

Aufruf:      python3 erstelle_modell.py SCHRITTLISTE.txt [--ordner ZIEL] [--ersetzen]
Ergebnis:    ZIEL/ADONIS_KO_[Prozessname].bpmn und .html
Exit-Code:   0 = erstellt, 1 = Fehler in der Schrittliste oder beim Schreiben

Aufbau der Schrittliste: references/schrittliste.md. Regeln und Layout entsprechen
assets/ko_werkzeug.html, Änderungen immer in beiden Dateien vornehmen.
Die Diagrammseite entsteht aus assets/vorschau.html oder, wenn das Skript allein
läuft, aus der eingebetteten VORLAGE. Liegt die Bibliothek bpmn-js in
assets/bpmn-js, zeichnet sie das Diagramm wie auf bpmn.io, sonst nutzt die Seite
ihre einfache Darstellung. Fehlt scripts/pruefe_bpmn.py neben dem Skript, läuft
nur eine Kurzprüfung, und das Skript nennt den Befehl für die vollständige.
"""
import argparse
import re
import sys
import uuid
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import escape

SKILL = Path(__file__).resolve().parent.parent
BOC = "http://www.boc-group.com"
OMG = "http://www.omg.org/spec/"
ARTEN = ("PROZESS", "KUNDE", "ORGANISATION", "START", "AUFGABE", "NACHRICHT", "WECHSEL", "ENDE")
# Inhalt von assets/vorschau.html, wird von skills/baue_agensi.py eingesetzt
VORLAGE = ""


class Listenfehler(Exception):
    pass


class Objekt:
    def __init__(self, **werte):
        self.id = str(uuid.uuid4())
        self.__dict__.update(werte)


def attr(text):
    return escape(text, {'"': "&quot;"})


def lesen(text):
    pools, knoten, nachrichten = [], [], []
    titel, rechts, zeile = "", 54, 0

    def fehler(meldung):
        raise Listenfehler(f"Schrittliste, Zeile {zeile}: {meldung}")

    def pool_von(lane):
        return next((p for p in pools if any(l.name == lane for l in p.lanes)), None)

    def neu(typ, lane, name, doku="", unter=None):
        nonlocal rechts
        pool = pool_von(lane)
        if not pool:
            fehler(f'Lane "{lane}" ist nicht angelegt')
        if not name:
            fehler("Name fehlt")
        if typ == "task" and not doku:
            fehler("Beschreibung fehlt")
        l, vor = next(l for l in pool.lanes if l.name == lane), pool.letzter
        if vor and vor.typ == "endEvent":
            fehler(f"Im Pool {pool.name} steht schon ein ENDE")
        if vor and typ == "startEvent":
            fehler(f"Der Pool {pool.name} hat schon einen Start")
        if not vor and typ != "startEvent":
            fehler(f"Der Pool {pool.name} hat noch keinen Start")
        if vor and vor.lane is not l and typ == "task":
            fehler("Vor dem Lane-Wechsel fehlt eine Zeile WECHSEL")
        b, h = (151, 76) if typ == "task" else (36, 36)
        x = unter.mx - 18 if unter else rechts + 66
        k = Objekt(typ=typ, name=name, doku=doku, pool=pool, lane=l, vor=vor, nach=None, unter=unter,
                   b=b, h=h, x=x, mx=x + (76 if typ == "task" else 18), fluss=str(uuid.uuid4()), nachricht=False)
        rechts = max(rechts, x + b)
        if vor:
            vor.nach = k
        pool.letzter = k
        knoten.append(k)
        return k

    for roh in text.splitlines():
        zeile += 1
        if not roh.strip() or roh.strip().startswith("```"):
            continue
        teile = [t.strip() for t in roh.split("|")]
        art, a, b, rest = teile[0], *(teile[1:3] + ["", ""])[:2], teile[3:]
        c = " | ".join(rest)
        davor = knoten[-1] if knoten else None
        if art not in ARTEN:
            fehler(f'"{art}" ist unbekannt')
        if art == "PROZESS":
            titel = a
        elif art in ("KUNDE", "ORGANISATION"):
            namen = [n for n in [a, b, *rest] if n]
            if not namen:
                fehler("Lane fehlt")
            for i, n in enumerate(namen):
                if pool_von(n) or n in namen[:i]:
                    fehler(f'Lane "{n}" ist doppelt')
            pools.append(Objekt(name=art.capitalize(), letzter=None, lanes=[Objekt(name=n) for n in namen]))
        elif art == "START":
            neu("startEvent", a, b)
        elif art == "AUFGABE":
            neu("task", a, b, c)
        elif art == "ENDE":
            neu("endEvent", a, b)
        elif art == "WECHSEL":
            pool = pool_von(a)
            if not pool or pool.letzter is not davor or not davor or davor.lane.name == a:
                fehler("WECHSEL muss direkt auf ein Element einer anderen Lane im selben Pool folgen")
            neu("intermediateThrowEvent", a, b, unter=davor)
        else:  # NACHRICHT
            if not davor or davor.typ != "task":
                fehler("NACHRICHT muss direkt auf die sendende AUFGABE folgen")
            if not c:
                fehler("NACHRICHT braucht Lane, Ereignis und Inhalt")
            ziel = pool_von(a)
            if ziel is davor.pool:
                fehler("NACHRICHT muss in den anderen Pool gehen")
            erste = ziel and not ziel.letzter
            k = neu("startEvent" if erste else "intermediateCatchEvent", a, b, unter=davor)
            k.nachricht = True
            nachrichten.append(Objekt(von=davor, zu=k, name=c))

    zeile = "Ende"
    if not titel:
        fehler("PROZESS fehlt")
    if [p.name for p in pools] != ["Kunde", "Organisation"]:
        fehler("Erst KUNDE, dann ORGANISATION anlegen")
    if not knoten or knoten[0].pool is not pools[0]:
        fehler("Der Prozess muss beim Kunden beginnen")
    for p in pools:
        if not p.letzter or p.letzter.typ != "endEvent":
            fehler(f"Im Pool {p.name} fehlt ENDE")
    if not any(n.zu.pool is pools[0] for n in nachrichten):
        fehler("Es fehlt eine NACHRICHT an den Kunden")

    y = 0
    for p in pools:
        p.y = y
        for l in p.lanes:
            l.y, l.h = y, 190 if len(p.lanes) > 1 else 380
            y += l.h
        p.h = y - p.y
        y += 10
    for k in knoten:
        k.my = k.lane.y + k.lane.h // 2
        k.y = k.my - k.h // 2

    def senkrecht(v, z):
        return [(v.mx, v.y + v.h), (v.mx, z.y)] if v.my < z.my else [(v.mx, v.y), (v.mx, z.y + z.h)]

    fluesse = []
    for k in knoten:
        v = k.vor
        if not v:
            continue
        if v.lane is k.lane:
            p = [(v.x + v.b, k.my), (k.x, k.my)]
        elif k.unter is v:
            p = senkrecht(v, k)
        else:
            p = [(v.x + v.b, v.my), (k.x - 24, v.my), (k.x - 24, k.my), (k.x, k.my)]
        fluesse.append(Objekt(id=k.fluss, von=v, zu=k, p=p))
    for n in nachrichten:
        n.p = senkrecht(n.von, n.zu)
    return Objekt(titel=titel, pools=pools, knoten=knoten, nachrichten=nachrichten, fluesse=fluesse,
                  breite=max(1830, rechts + 90))


def bpmn(m):
    kollab = uuid.uuid4()
    z = ['<?xml version="1.0" encoding="utf-8"?>',
         f'<definitions xmlns="{OMG}BPMN/20100524/MODEL" xmlns:adonis="{BOC}" xmlns:bpmn="{OMG}BPMN/20100524/MODEL" '
         f'xmlns:bpmndi="{OMG}BPMN/20100524/DI" xmlns:omgdc="{OMG}DD/20100524/DC" xmlns:omgdi="{OMG}DD/20100524/DI" '
         f'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" id="definition__{uuid.uuid4()}" '
         f'typeLanguage="http://www.w3.org/2001/XMLSchema" '
         f'xsi:schemaLocation="{OMG}BPMN/20100524/MODEL {OMG}BPMN/2.0/20100501/BPMN20.xsd" targetNamespace="{BOC}">',
         f'<collaboration id="Collaboration_{kollab}" name="{attr(m.titel)}" isClosed="false">']

    def attribut(name, typ, wert, mehr=""):
        return (f'<adonis:attribute name="{name}" type="{typ}" notebook="1" sourcelang="" novalue="0"{mehr}>'
                f'<adonis:value>{wert}</adonis:value><adonis:metavalue/></adonis:attribute>')

    def form(ident, x, y, b, h, mehr="", innen=""):
        z.append(f'<bpmndi:BPMNShape bpmnElement="_{ident}"{mehr}><omgdc:Bounds x="{x}" y="{y}" width="{b}" '
                 f'height="{h}"/>{innen}</bpmndi:BPMNShape>')

    for p in m.pools:
        z.append(f'<participant processRef="process_{p.id}" name="{p.name}" id="_{p.id}"/>')
    for n in m.nachrichten:
        z.append(f'<messageFlow id="_{n.id}" name="{attr(n.name)}" sourceRef="_{n.von.id}" targetRef="_{n.zu.id}">'
                 '<extensionElements><adonis:connector>' + attribut("DISPLAY_DENOMNIATION", "BOOL", "true")
                 + attribut("REPRESENTATION_HAS_PROCESS", "ENUM", "automatisch", ' lang-independent="v0"')
                 + '</adonis:connector></extensionElements></messageFlow>')
    z.append('</collaboration>')
    for p in m.pools:
        z.append(f'<process name="{p.name}" id="process_{p.id}" isExecutable="false" isClosed="false" processType="None">')
        z.append(f'<laneSet id="laneSet_{p.id}">')
        for l in p.lanes:
            refs = "".join(f'<flowNodeRef>_{k.id}</flowNodeRef>' for k in m.knoten if k.lane is l)
            z.append(f'<lane name="{attr(l.name)}" id="_{l.id}">{refs}</lane>')
        z.append('</laneSet>')
        for k in (k for k in m.knoten if k.pool is p):
            innen = f'<documentation textFormat="text/plain">{escape(k.doku)}</documentation>' if k.doku else ""
            innen += f'<incoming>_{k.fluss}</incoming>' if k.vor else ""
            innen += f'<outgoing>_{k.nach.fluss}</outgoing>' if k.nach else ""
            innen += f'<messageEventDefinition id="messageEventDefinition_{k.id}"/>' if k.nachricht else ""
            mehr = ' isForCompensation="false"' if k.typ == "task" else ""
            z.append(f'<{k.typ} name="{attr(k.name)}" id="_{k.id}"{mehr}>{innen}</{k.typ}>')
        for f in (f for f in m.fluesse if f.zu.pool is p):
            z.append(f'<sequenceFlow sourceRef="_{f.von.id}" targetRef="_{f.zu.id}" id="_{f.id}"/>')
        z.append('</process>')
    z.append(f'<bpmndi:BPMNDiagram id="BPMNDiagram_{uuid.uuid4()}"><bpmndi:BPMNPlane bpmnElement="Collaboration_{kollab}">')
    for p in m.pools:
        form(p.id, 10, p.y, m.breite, p.h, ' isHorizontal="true"')
        for l in p.lanes:
            form(l.id, 40, l.y, m.breite - 30, l.h, ' isHorizontal="true"')
    for k in m.knoten:
        # Beschriftung über das Ereignis, wenn von unten eine Linie ankommt
        ly = k.y - 45 if k.unter and k.unter.my > k.my else k.y + 41
        form(k.id, k.x, k.y, k.b, k.h, "", "" if k.typ == "task" else
             f'<bpmndi:BPMNLabel><omgdc:Bounds x="{k.mx - 50}" y="{ly}" width="100" height="40"/></bpmndi:BPMNLabel>')
    for f in m.fluesse + m.nachrichten:
        punkte = "".join(f'<omgdi:waypoint x="{x}" y="{y}"/>' for x, y in f.p)
        z.append(f'<bpmndi:BPMNEdge bpmnElement="_{f.id}">{punkte}</bpmndi:BPMNEdge>')
    z += ['</bpmndi:BPMNPlane></bpmndi:BPMNDiagram>', '</definitions>', '']
    return "\n".join(z)


def bpmn_js():
    """Bibliothek samt Lizenztext zum Einsetzen in die Seite, leer wenn sie fehlt."""
    ordner = SKILL / "assets" / "bpmn-js"
    try:
        code, stil, lizenz = ((ordner / n).read_text(encoding="utf-8") for n in
                              ("bpmn-navigated-viewer.production.min.js", "bpmn-js.css", "LICENSE"))
    except OSError:
        return ""
    return f"<!--\nbpmn-js\n{lizenz}-->\n<style>\n{stil}</style>\n<script>\n{code}\n</script>"


def vorlage_lesen():
    try:
        return (SKILL / "assets" / "vorschau.html").read_text(encoding="utf-8")
    except OSError:
        return VORLAGE


def kurzpruefung(inhalt):
    """Prüft XML, IDs, Verweise und Diagrammdaten, falls pruefe_bpmn.py fehlt."""
    try:
        elemente = list(ET.fromstring(inhalt.encode("utf-8")).iter())
    except ET.ParseError as e:
        return [f"kein gültiges XML: {e}"]
    ids = [e.get("id") for e in elemente if e.get("id")]
    bekannt, fehler = set(ids), []
    if len(ids) != len(bekannt):
        fehler.append("IDs sind doppelt vergeben")
    for e in elemente:
        art = e.tag.rsplit("}", 1)[-1]
        ziele = [e.get(k) for k in ("sourceRef", "targetRef", "processRef", "bpmnElement") if e.get(k)]
        if art == "flowNodeRef":
            ziele.append((e.text or "").strip())
        fehler += [f"{art}: Verweis {z} zeigt ins Leere" for z in ziele if z not in bekannt]
    gezeichnet = {e.get("bpmnElement") for e in elemente if e.get("bpmnElement")}
    for e in elemente:
        art = e.tag.rsplit("}", 1)[-1]
        if (art in ("participant", "lane", "task", "sequenceFlow", "messageFlow") or art.endswith("Event")) \
                and e.get("id") not in gezeichnet:
            fehler.append(f"{art} {e.get('name') or e.get('id')} fehlt im Diagramm")
    return fehler


def dateiname(titel):
    for a, b in zip("äöüÄÖÜß", ("ae", "oe", "ue", "Ae", "Oe", "Ue", "ss")):
        titel = titel.replace(a, b)
    return "ADONIS_KO_" + (re.sub(r"[^A-Za-z0-9]+", "_", titel).strip("_") or "Modell")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("liste", type=Path)
    parser.add_argument("--ordner", type=Path, default=Path("Create_BPMN"), help="Zielordner, Standard: Create_BPMN")
    parser.add_argument("--ersetzen", action="store_true", help="vorhandene Dateien überschreiben")
    args = parser.parse_args()
    try:
        modell = lesen(args.liste.read_text(encoding="utf-8-sig"))
        ziel = args.ordner / (dateiname(modell.titel) + ".bpmn")
        seite = ziel.with_suffix(".html")
        for datei in (ziel, seite):
            if datei.exists() and not args.ersetzen:
                sys.exit(f"{datei} gibt es schon. Mit --ersetzen überschreiben oder anderen Ordner wählen.")
        inhalt = bpmn(modell)
        args.ordner.mkdir(parents=True, exist_ok=True)
        ziel.write_text(inhalt, encoding="utf-8")
        print(f"BPMN-Datei:    {ziel.resolve()}")
        vorlage = vorlage_lesen()
        if vorlage:
            bibliothek = bpmn_js()
            html = vorlage.replace("%%BPMN%%", inhalt)
            seite.write_text(html.replace("<!--%%BPMN_JS%%-->", bibliothek), encoding="utf-8")
            print(f"Diagrammseite: {seite.resolve()}")
            print("Darstellung:   " + ("bpmn-js (bpmn.io)" if bibliothek else "einfach"))
        else:
            print("Diagrammseite nicht erstellt: assets/vorschau.html fehlt.")
    except (Listenfehler, OSError, UnicodeDecodeError) as e:
        sys.exit(str(e))

    if (Path(__file__).resolve().parent / "pruefe_bpmn.py").is_file():
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        import pruefe_bpmn
        return pruefe_bpmn.main([str(ziel)])
    fehler = kurzpruefung(inhalt)
    for f in fehler:
        print(f"  FEHLER   {f}")
    print(f"Kurzprüfung:   {len(fehler)} Fehler")
    print(f'Noch nötig:    vollständige Prüfung mit scripts/pruefe_bpmn.py "{ziel.resolve()}"')
    return 1 if fehler else 0


if __name__ == "__main__":
    for strom in (sys.stdout, sys.stderr):
        if hasattr(strom, "reconfigure"):
            strom.reconfigure(encoding="utf-8")
    sys.exit(main())
