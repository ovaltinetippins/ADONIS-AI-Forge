#!/usr/bin/env python3
"""Prüft die Form eines Prozesssteckbriefs. Ändert nichts.

Aufruf:  python3 pruefe_steckbrief.py STECKBRIEF.md

FEHLER   muss behoben werden, Rückgabewert 1
WARNUNG  beheben oder begründen
Braucht Python ab 3.8, keine Zusatzpakete.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

PFLICHT = "QABCDEFHIO"
OPTIONAL = "GJKLMNP"
POOLS = {"Kunde", "Organisation", "IT"}
ID = re.compile(r"\b(?:EV|MF|SYS|KPI|S|G|D|R|O|Q)\d{2,3}\b")
KNOTEN = re.compile(r"\b(?:EV|S|G)\d{2,3}\b")
MARKEN = {"Annahme", "Widerspruch", "Mehrfachinstanz", "PFLICHT", "OPTIONAL", "x", "X", " "}
SPLITS = {"XOR", "AND", "OR", "ereignisbasiert"}

# Block, Unterblock, Spalte -> erlaubte Werte
WERTE = {
    ("Q", "", "Typ"): {"Chat", "Dokument", "URL", "Plugin", "Interview", "BPMN-Datei"},
    ("Q", "", "Status"): {"ausgewertet", "nicht abrufbar", "nicht lesbar"},
    ("C", "C1", "Typ"): {"blanko", "Nachricht", "Timer", "Signal", "Bedingung"},
    ("C", "C1", "Pool"): POOLS,
    ("C", "C3", "Pool"): POOLS,
    ("D", "", "Pool"): POOLS,
    ("D", "", "Blackbox"): {"ja", "nein"},
    ("E", "E1", "Pool"): POOLS,
    ("E", "E1", "Aufgabentyp"): {"Manuell", "Benutzer", "Service", "Skript", "Geschäftsregel", "Senden", "Empfangen"},
    ("F", "", "Typ"): SPLITS | {"AND-Join", "OR-Join", "XOR-Join"},
    ("G", "", "Art"): {"Timer", "Nachricht", "Fehler", "Eskalation", "Abbruch", "Kompensation"},
    ("I", "I2", "Aktiver Teilnehmer"): {"ja", "nein"},
    ("I", "I4", "Zugriff"): {"liest", "schreibt", "liest und schreibt", "löst aus", "übermittelt"},
    ("J", "", "Typ"): {"Geschäftsregel", "Gesetz", "Norm", "Compliance", "Richtlinie", "Arbeitsanweisung", "Checkliste"},
    ("K", "", "Art"): {"vorgelagert", "nachgelagert", "aufgerufen"},
    ("L", "L2", "Art"): {"Schwachstelle", "Medienbruch", "Risiko", "Verbesserungspotenzial"},
    ("O", "", "Kategorie"): {"Fachfrage", "Rechtsfrage", "Scope", "Technische Umsetzung", "Daten", "Darstellung"},
    ("O", "", "Wirkung"): {"blockierend", "nicht blockierend"},
    ("O", "", "Status"): {"offen", "beantwortet", "zurückgestellt"},
}

# Präfix -> Tabellen, die IDs dieser Art vergeben
VERGABE = {
    "Q": [("Q", "")], "EV": [("C", "C1"), ("C", "C3"), ("G", "")], "S": [("E", "E1")], "G": [("F", "")],
    "MF": [("H", "")], "D": [("I", "I1")], "SYS": [("I", "I2")], "R": [("J", "")],
    "KPI": [("L", "L1")], "O": [("O", "")],
}

DATENSCHUTZ = [
    ("E-Mail-Adresse", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?\d{4}){3,}")),
    ("Telefonnummer", re.compile(r"(?<![\w/.-])(?:\+49|0\d{2,4})[ /-]\d[\d /-]{4,}\d")),
    ("IP-Adresse", re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")),
    ("Zugangsdaten in einer URL", re.compile(r"[?&](?:token|key|apikey|api_key|session|sessionid|sid|password)=", re.I)),
]


def ohne_marken(text):
    return re.sub(r"\s*\[(?:Annahme|Widerspruch)\]", "", text).replace("**", "").strip()


def zellen(zeile):
    return [z.strip().replace("\\|", "|") for z in re.split(r"(?<!\\)\|", zeile.strip())[1:-1]]


class Steckbrief:
    def __init__(self, text):
        self.fehler, self.warnungen = [], []
        self.zeilen = text.split("\n")
        self.bloecke = {}                  # Buchstabe -> Text
        self.tabellen = defaultdict(list)  # (Block, Unterblock) -> Zeilen als dict
        self.lies()

    def f(self, text):
        if text not in self.fehler:
            self.fehler.append(text)

    def w(self, text):
        if text not in self.warnungen:
            self.warnungen.append(text)

    def lies(self):
        block = unter = ""
        kopf = None
        for nr, zeile in enumerate(self.zeilen, 1):
            if re.match(r"#{1,2} ", zeile):
                treffer = re.match(r"## ([A-Z]) ", zeile)
                block, unter, kopf = (treffer[1] if treffer else ""), "", None
                if treffer:
                    if block in self.bloecke:
                        self.f(f"Zeile {nr}: Block {block} kommt doppelt vor")
                    self.bloecke.setdefault(block, "")
                continue
            treffer = re.match(r"### ([A-Z]\d) ", zeile)
            if treffer:
                unter, kopf = treffer[1], None
                continue
            if block:
                self.bloecke[block] += zeile + "\n"
            if not zeile.strip().startswith("|"):
                kopf = None
                continue
            werte = zellen(zeile)
            if kopf is None:
                kopf = werte
                continue
            if all(re.fullmatch(r":?-+:?", z) for z in werte):
                continue
            if len(werte) != len(kopf):
                self.f(f"Zeile {nr}: {len(werte)} Zellen, die Tabelle hat {len(kopf)} Spalten")
                continue
            for spalte, wert in zip(kopf, werte):
                if not wert:
                    self.f(f'Zeile {nr}: Zelle "{spalte}" ist leer, stattdessen "nn" oder "–"')
            self.tabellen[block, unter].append({**dict(zip(kopf, werte)), "_nr": nr})

    def tab(self, block, unter=""):
        return self.tabellen.get((block, unter), [])

    # ---------------------------------------------------------------- Aufbau

    def pruefe_aufbau(self):
        for b in PFLICHT:
            if b not in self.bloecke:
                self.f(f"Pflichtblock {b} fehlt")
            elif not any(self.tab(*k) for k in self.tabellen if k[0] == b):
                self.f(f"Pflichtblock {b} enthält keine ausgefüllte Tabelle")
        for b in OPTIONAL:
            if b not in self.bloecke:
                self.w(f'Block {b} fehlt, ohne Inhalt "entfällt" eintragen')
            elif not any(k[0] == b for k in self.tabellen) and "entfällt" not in self.bloecke[b]:
                self.w(f'Block {b} ist leer, "entfällt" eintragen')
        for teil in ("C1", "C2", "C3", "E1", "E2", "I1", "I2", "I3"):
            if teil[0] in self.bloecke and not self.tab(teil[0], teil):
                (self.w if teil in ("C2", "I1", "I2") else self.f)(f"Tabelle {teil} fehlt oder ist leer")
        if not any("Qualitäts-Checkliste" in z for z in self.zeilen):
            self.f("Die Qualitäts-Checkliste fehlt")
        for nr, zeile in enumerate(self.zeilen, 1):
            if zeile.startswith(">"):
                self.f(f"Zeile {nr}: Hinweis der Vorlage nicht gelöscht")
            if zeile.startswith("## Ausfüllregeln"):
                self.f(f'Zeile {nr}: Abschnitt "Ausfüllregeln" nicht gelöscht')
            for inhalt in re.findall(r"\[([^\[\]]*)\](?!\()", zeile):
                if inhalt not in MARKEN:
                    self.f(f"Zeile {nr}: Platzhalter [{inhalt}] nicht ersetzt")
            for art, muster in DATENSCHUTZ:
                if muster.search(zeile):
                    self.f(f"Zeile {nr}: enthält vermutlich eine {art}" if art != "Zugangsdaten in einer URL"
                           else f"Zeile {nr}: enthält vermutlich {art}")
        for (b, u, spalte), erlaubt in WERTE.items():
            for z in self.tab(b, u):
                wert = ohne_marken(z.get(spalte, ""))
                if spalte not in z:
                    self.f(f'Block {u or b}: Spalte "{spalte}" fehlt')
                    break
                if wert and wert != "nn" and wert not in erlaubt:
                    self.f(f'Zeile {z["_nr"]}: {spalte} "{wert}" ist nicht erlaubt, möglich: {", ".join(sorted(erlaubt))}')

    # ------------------------------------------------------------ IDs, Quellen

    def pruefe_ids(self):
        self.vergeben = {}
        for praefix, orte in VERGABE.items():
            for b, u in orte:
                for z in self.tab(b, u):
                    i = z.get("ID", "")
                    if not re.fullmatch(praefix + r"\d{2,3}", i):
                        self.f(f'Zeile {z["_nr"]}: ID "{i}" passt nicht zum Schema {praefix}01')
                    elif i in self.vergeben:
                        self.f(f'Zeile {z["_nr"]}: {i} ist doppelt vergeben, zuerst in Zeile {self.vergeben[i]}')
                    else:
                        self.vergeben[i] = z["_nr"]
        genutzt = defaultdict(set)
        for nr, zeile in enumerate(self.zeilen, 1):
            for i in ID.findall(re.sub(r"https?://[^\s|)]+", "", zeile)):
                genutzt[i].add(nr)
        for i, stellen in sorted(genutzt.items()):
            if i not in self.vergeben:
                self.f(f"{i} wird in Zeile {min(stellen)} verwendet, ist aber nirgends definiert")
        for i, nr in self.vergeben.items():
            if re.match(r"(Q|D|SYS)\d", i) and genutzt[i] <= {nr}:
                self.w(f"{i} ist definiert, wird aber nirgends verwendet")

        status = {z["ID"]: z.get("Status") for z in self.tab("Q") if "ID" in z}
        for (b, u), zeilen in self.tabellen.items():
            if b == "Q":
                continue
            for z in zeilen:
                quelle = z.get("Quelle")
                if quelle is None:
                    continue
                ids = re.findall(r"\bQ\d{2,3}\b", quelle)
                for q in ids:
                    if status.get(q, "ausgewertet") != "ausgewertet":
                        self.f(f'Zeile {z["_nr"]}: Quelle {q} hat den Status "{status[q]}" und darf nicht verwendet werden')
                rest = " ".join(str(v) for k, v in z.items() if k not in ("Quelle", "_nr"))
                verwaltung = b == "A" and ohne_marken(z.get("Feld", "")) in ("Ersteller", "Datum", "Version", "Status")
                if not ids and not verwaltung and not re.search(r"\bnn\b", rest) and b not in ("O", "M"):
                    self.f(f'Zeile {z["_nr"]}: Quelle fehlt, Q-ID eintragen')

    # ---------------------------------------------------------------- Ablauf

    def pruefe_ablauf(self):
        pool = {}
        for b, u in (("C", "C1"), ("C", "C3"), ("E", "E1")):
            for z in self.tab(b, u):
                pool[z.get("ID")] = ohne_marken(z.get("Pool", ""))
        self.pool = pool
        starts = {z.get("ID") for z in self.tab("C", "C1")}
        enden = {z.get("ID") for z in self.tab("C", "C3")}
        schritte = {z.get("ID"): z for z in self.tab("E", "E1")}
        gateways = {z.get("ID"): z for z in self.tab("F")}
        mitten = {z.get("ID"): z for z in self.tab("G")}

        lanes = {(ohne_marken(z.get("Pool", "")), ohne_marken(z.get("Lane", ""))) for z in self.tab("D")}
        for i, z in schritte.items():
            if (pool[i], ohne_marken(z.get("Lane", ""))) not in lanes:
                self.f(f'{i}: Lane "{z.get("Lane")}" im Pool {pool[i]} steht nicht in Block D')
            for spalte in ("Vorgänger", "Nachfolger"):
                if not KNOTEN.search(z.get(spalte, "")):
                    self.f(f"{i}: {spalte} fehlt")
        if [z.get("ID") for z in self.tab("E", "E1")] != [z.get("ID") for z in self.tab("E", "E2")]:
            self.f("E1 und E2 enthalten nicht dieselben IDs in derselben Reihenfolge")

        # Kanten aus Sicht des Vorgängers (raus) und des Nachfolgers (rein)
        raus, rein = set(), set()
        for i, z in schritte.items():
            raus |= {(i, n) for n in KNOTEN.findall(z.get("Nachfolger", ""))}
            rein |= {(v, i) for v in KNOTEN.findall(z.get("Vorgänger", ""))}
        for i, z in gateways.items():
            rein |= {(v, i) for v in KNOTEN.findall(z.get("Nach Schritt", ""))}
            for weg in self.ausgaenge(z):
                raus |= {(i, n) for n in KNOTEN.findall(weg.split("→")[-1])}
        fuer_g = set()
        for i, z in mitten.items():
            orte = KNOTEN.findall(z.get("Position", ""))
            ziele = KNOTEN.findall(z.get("Reaktion → Ziel-ID", "").split("→")[-1])
            fuer_g |= {(orte[0], i)} if orte else set()
            fuer_g |= {(i, n) for n in ziele}
            if "angeheftet" not in z.get("Position", "") and len(orte) > 1:
                fuer_g.add((i, orte[1]))
            if not orte:
                self.f(f"{i}: Position nennt keine Schritt-ID")
            if not ziele and "zwischen" not in z.get("Position", ""):
                self.f(f"{i}: Reaktion nennt keine Ziel-ID")

        for a, b in sorted(raus - rein):
            if b in schritte or b in gateways:
                self.f(f"{a} führt zu {b}, aber {b} nennt {a} nicht als Vorgänger")
            elif b in starts:
                self.f(f"{a} führt zum Startereignis {b}")
        for a, b in sorted(rein - raus):
            if a in schritte or a in gateways:
                self.f(f"{b} nennt {a} als Vorgänger, aber {a} führt nicht zu {b}")
            elif a in enden:
                self.f(f"{b} nennt das Endereignis {a} als Vorgänger")
            elif a in mitten and (a, b) not in fuer_g:
                self.f(f"{b} nennt {a} als Vorgänger, aber {a} führt nicht zu {b}")
        for a, b in sorted(fuer_g):
            if a in mitten and (b in schritte or b in gateways) and (a, b) not in rein:
                self.f(f"{a} führt zu {b}, aber {b} nennt {a} nicht als Vorgänger")

        kanten = raus | rein | fuer_g
        # Pool der Gateways und Zwischenereignisse aus den Nachbarn ableiten
        for _ in range(len(gateways) + len(mitten) + 1):
            for a, b in kanten:
                if a in pool and b not in pool and b in self.vergeben:
                    pool[b] = pool[a]
                elif b in pool and a not in pool and a in self.vergeben:
                    pool[a] = pool[b]
        for a, b in sorted(kanten):
            if pool.get(a) and pool.get(b) and pool[a] != pool[b]:
                self.f(f"{a} ({pool[a]}) und {b} ({pool[b]}) liegen in verschiedenen Pools, dafür einen Nachrichtenfluss verwenden")

        def erreichbar(von, paare):
            offen, gesehen = list(von), set(von)
            nachbarn = defaultdict(set)
            for a, b in paare:
                nachbarn[a].add(b)
            while offen:
                for n in nachbarn[offen.pop()] - gesehen:
                    gesehen.add(n)
                    offen.append(n)
            return gesehen

        vom_start = erreichbar(starts, kanten)
        zum_ende = erreichbar(enden, {(b, a) for a, b in kanten})
        for i in [*schritte, *gateways, *mitten, *sorted(enden, key=str)]:
            if i not in vom_start:
                self.f(f"{i} ist von keinem Startereignis aus erreichbar")
        for i in [*sorted(starts, key=str), *schritte, *gateways, *mitten]:
            if i not in zum_ende:
                self.f(f"Von {i} aus wird kein Endereignis erreicht")

        for i in schritte:
            if len({a for a, b in rein if b == i}) > 1:
                self.w(f"{i} hat mehrere Vorgänger, davor ein XOR-Join einfügen (oder AND-Join, wenn die Wege parallel laufen)")
            if len({b for a, b in raus if a == i}) > 1:
                self.w(f"{i} hat mehrere Nachfolger, danach ein Gateway einfügen")
        self.pruefe_gateways(gateways)

        blackbox = {ohne_marken(z.get("Pool", "")) for z in self.tab("D") if ohne_marken(z.get("Blackbox", "")) == "ja"}
        for p in ("Kunde", "Organisation"):
            if p in blackbox and p == "Kunde":
                continue
            for name, menge in (("Startereignis", starts), ("Endereignis", enden)):
                if not any(pool.get(i) == p for i in menge):
                    self.f(f"Pool {p} hat kein {name}")
        for p, lane in sorted(lanes):
            if p == "Organisation" and not any((pool[i], ohne_marken(z.get("Lane", ""))) == (p, lane) for i, z in schritte.items()):
                self.w(f'Lane "{lane}" der Organisation hat keinen Schritt')
        self.pruefe_nachrichten(schritte, blackbox)

    @staticmethod
    def ausgaenge(z):
        return [a for a in z.get("Ausgänge (Bedingung → Ziel-ID)", "").split(";") if a.strip()]

    def pruefe_gateways(self, gateways):
        for i, z in gateways.items():
            typ, wege = ohne_marken(z.get("Typ", "")), self.ausgaenge(z)
            for weg in wege:
                if "→" not in weg or not KNOTEN.search(weg.split("→")[-1]):
                    self.f(f'{i}: Ausgang "{weg.strip()}" braucht das Format "Bedingung → Ziel-ID"')
            if typ in SPLITS and len(wege) < 2:
                self.f(f"{i}: {typ} braucht mindestens zwei Ausgänge")
            if typ.endswith("-Join"):
                if len(wege) != 1:
                    self.f(f"{i}: {typ} braucht genau einen Ausgang")
                if len(KNOTEN.findall(z.get("Nach Schritt", ""))) < 2:
                    self.f(f"{i}: {typ} führt weniger als zwei Wege zusammen")
            if typ in ("XOR", "OR"):
                if not ohne_marken(z.get("Fragestellung", "")).endswith("?"):
                    self.f(f'{i}: Fragestellung muss mit "?" enden')
                bedingungen = [w.split("→")[0].strip() for w in wege]
                if ohne_marken(z.get("Standardpfad", "")) not in bedingungen:
                    self.f(f"{i}: Standardpfad muss einer der Ausgänge sein: {', '.join(bedingungen)}")
            if typ in ("AND", "OR"):
                join = ohne_marken(z.get("Join-ID", ""))
                if ohne_marken(gateways.get(join, {}).get("Typ", "")) != typ + "-Join":
                    self.f(f"{i}: Join-ID muss auf ein {typ}-Join zeigen")

    def pruefe_nachrichten(self, schritte, blackbox):
        quellen, ziele = set(), set()
        for z in self.tab("H"):
            i, seiten = z.get("ID"), []
            for spalte, menge in (("Von", quellen), ("An", ziele)):
                p, _, element = ohne_marken(z.get(spalte, "")).partition(":")
                p, element = p.strip(), element.strip()
                seiten.append(p)
                if p not in POOLS:
                    self.f(f'{i}: {spalte} braucht das Format "Pool: Element-ID"')
                elif not element:
                    if p not in blackbox:
                        self.f(f"{i}: {spalte} nennt kein Element, das geht nur bei einem Blackbox-Pool")
                elif element in self.pool and self.pool[element] != p:
                    self.f(f"{i}: {element} liegt im Pool {self.pool[element]}, nicht im Pool {p}")
                menge.add(element)
            if seiten[0] == seiten[1]:
                self.f(f"{i}: Von und An liegen im selben Pool")
        for z in self.tab("C", "C1"):
            if ohne_marken(z.get("Typ", "")) == "Nachricht" and z.get("ID") not in ziele:
                self.f(f'{z.get("ID")}: Nachrichten-Start ohne eingehenden Nachrichtenfluss in Block H')
        for i, z in schritte.items():
            typ = ohne_marken(z.get("Aufgabentyp", ""))
            if typ == "Senden" and i not in quellen:
                self.w(f"{i}: Aufgabentyp Senden, aber kein Nachrichtenfluss geht von hier aus")
            if typ == "Empfangen" and i not in ziele:
                self.w(f"{i}: Aufgabentyp Empfangen, aber kein Nachrichtenfluss kommt hier an")

    # ------------------------------------------------- IT, Kennzahlen, Freigabe

    def pruefe_rest(self):
        aktiv = {z.get("ID"): ohne_marken(z.get("System", "")) for z in self.tab("I", "I2")
                 if ohne_marken(z.get("Aktiver Teilnehmer", "")) == "ja"}
        i3 = {z.get("SYS-ID") for z in self.tab("I", "I3") if "SYS-ID" in z}
        for i, name in aktiv.items():
            if i not in i3:
                self.f(f"{i} ({name}) ist aktiv, fehlt aber in I3")
        org_lanes = {ohne_marken(z.get("Lane", "")) for z in self.tab("D") if ohne_marken(z.get("Pool", "")) == "Organisation"}
        for z in self.tab("I", "I3"):
            if "SYS-ID" not in z:
                continue
            lane = ohne_marken(z.get("Lane im KO-Modell", ""))
            if lane != "nn" and lane not in org_lanes:
                self.f(f'I3, {z["SYS-ID"]}: "Lane im KO-Modell" muss eine Lane der Organisation aus Block D sein')
        in_e2 = {(z.get("ID"), s) for z in self.tab("E", "E2") for s in re.findall(r"\bSYS\d{2,3}\b", z.get("System (SYS-ID)", ""))}
        in_i4 = {(z.get("Schritt (S-ID)"), z.get("SYS-ID")) for z in self.tab("I", "I4")}
        for s, system in sorted(in_e2 - in_i4):
            self.f(f"{s} nutzt {system}, der Zugriff fehlt in I4")
        for s, system in sorted(in_i4 - in_e2, key=str):
            self.f(f"I4 nennt {s} mit {system}, in E2 steht dieses System bei {s} nicht")
        darstellung = [ohne_marken(z.get("Wert", "")) for z in self.tab("I", "I3")
                       if ohne_marken(z.get("Feld", "")) == "Darstellung Pool IT"]
        if not darstellung or darstellung[0] not in ("Pool mit Lanes", "Blackbox"):
            self.f('I3: "Darstellung Pool IT" muss "Pool mit Lanes" oder "Blackbox" sein')
        elif darstellung[0] == "Pool mit Lanes":
            it_lanes = [z for z in self.tab("D") if ohne_marken(z.get("Pool", "")) == "IT"]
            if len(it_lanes) != len(aktiv):
                self.f(f"Block D hat {len(it_lanes)} Lanes im Pool IT, aktive Systeme in I2: {len(aktiv)}")

        verantwortlich = sum("A" in re.split(r"[^A-Z]+", ohne_marken(z.get("RACI", ""))) for z in self.tab("D"))
        if verantwortlich != 1:
            self.w(f"Block D: RACI A muss genau einmal vorkommen, gefunden: {verantwortlich}")

        kpis = self.tab("L", "L1")
        if kpis:
            if not 3 <= len(kpis) <= 8:
                self.w(f"L1 enthält {len(kpis)} Kennzahlen, vorgesehen sind 3 bis 8")
            namen = " ".join(z.get("Kennzahl", "") for z in kpis).lower()
            for name in ("durchlaufzeit", "fallzahl", "fehlerquote"):
                if name not in namen:
                    self.w(f"L1: Kennzahl {name.capitalize()} fehlt")

        a = {ohne_marken(z.get("Feld", "")): ohne_marken(z.get("Wert", "")) for z in self.tab("A")}
        status = a.get("Status", "")
        if status not in ("Entwurf", "In Abstimmung", "Freigegeben"):
            self.f(f'Block A: Status "{status}" ist nicht erlaubt')
        self.blockierend = [z for z in self.tab("O") if ohne_marken(z.get("Wirkung", "")) == "blockierend"
                            and ohne_marken(z.get("Status", "")) == "offen"]
        if status == "Freigegeben" and self.blockierend:
            self.f("Status Freigegeben, obwohl blockierende Fragen offen sind")

        in_liste = False
        punkte = 0
        for nr, zeile in enumerate(self.zeilen, 1):
            if zeile.startswith("# "):
                in_liste = "Qualitäts-Checkliste" in zeile
            treffer = in_liste and re.match(r"- \[([ xX])\] (.*)", zeile)
            if not treffer:
                continue
            punkte += 1
            text = treffer[2].rstrip()
            # Die Vorlage enthält selbst Klammern wie "(E1)." am Satzende, der Grund folgt nach dem Punkt.
            if treffer[1] == " " and not re.search(r"[.)] \(.{8,}\)\.?$", text):
                self.f(f"Zeile {nr}: Checklistenpunkt nicht erfüllt, Grund in Klammern fehlt")
            if treffer[1] != " " and status != "Freigegeben" and "Steckbrief freigegeben" in text:
                self.f(f"Zeile {nr}: Freigabe abgehakt, Status ist aber {status}")
        if in_liste and not punkte:
            self.f("Die Qualitäts-Checkliste enthält keine Punkte")

    def bericht(self):
        fehlend = [b for b in PFLICHT if b not in self.bloecke]
        if len(fehlend) > 5:
            print("FEHLER   Der Steckbrief folgt nicht der Vorlage, es fehlen die Blöcke " + ", ".join(fehlend))
            return 1
        self.pruefe_aufbau()
        self.pruefe_ids()
        self.pruefe_ablauf()
        self.pruefe_rest()
        for text in self.fehler:
            print("FEHLER  ", text)
        for text in self.warnungen:
            print("WARNUNG ", text)
        inhalt = "\n".join(z for z in self.zeilen if z.startswith("|"))
        print(f"\nErgebnis: {len(self.fehler)} Fehler, {len(self.warnungen)} Warnungen")
        print(f'Offen: {len(re.findall(r"(?<![a-zäöüß])nn(?![a-zäöüß])", inhalt))} Angaben "nn", '
              f'{inhalt.count("[Annahme]")} Annahmen, {inhalt.count("[Widerspruch]")} Widersprüche, '
              f"{len(self.blockierend)} blockierende Fragen")
        for z in self.blockierend:
            print(f'  {z.get("ID")}: {z.get("Offene Frage oder Annahme")}')
        return 1 if self.fehler else 0


def main():
    for strom in (sys.stdout, sys.stderr):
        if hasattr(strom, "reconfigure"):
            strom.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    try:
        text = Path(sys.argv[1]).read_text(encoding="utf-8-sig")
    except (OSError, UnicodeDecodeError) as grund:
        sys.exit(f"Datei nicht lesbar: {grund}")
    sys.exit(Steckbrief(text).bericht())


if __name__ == "__main__":
    main()
