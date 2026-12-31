#!/usr/bin/env python3
"""Prüft die Form eines Prozesssteckbriefs ab Process Profile 2.1. Ändert nichts.

Aufruf:  python3 pruefe_steckbrief.py STECKBRIEF.md

FEHLER   muss behoben werden, Rückgabewert 1
WARNUNG  beheben oder begründen
Kapitel, Spalten und Felder liest das Skript aus ../assets/Steckbrief_Template.md.
Braucht Python ab 3.8, keine Zusatzpakete.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

VORLAGE = Path(__file__).resolve().parent.parent / "assets" / "Steckbrief_Template.md"
PFLICHT = {"2.1", "2.2", "3.1", "6.1", "6.2", "6.5", "6.8", "7.1", "7.2", "7.3", "7.7", "9", "11.1", "11.4"}

# Präfix -> Tabellen, die IDs dieser Art vergeben
VERGABE = {"ROL": ["3.1"], "KAN": ["3.2"], "SYS": ["3.3"], "D": ["4.1"], "R": ["5.1"], "GB": ["5.2"], "FR": ["5.3"], "K": ["6.6"],
           "EV": ["7.1", "7.5", "7.7"], "S": ["7.2"], "G": ["7.4"], "MF": ["7.6"], "SST": ["8.2"], "O": ["9"],
           "KPI": ["10.1"], "Q": ["11.1"]}
ID = re.compile(r"\b(?:" + "|".join(sorted(VERGABE, key=len, reverse=True)) + r")\d{2,3}\b")
KNOTEN = re.compile(r"\b(?:EV|S|G)\d{2,3}\b")
DATEN = re.compile(r"\b(D\d{2,3})\b(?: \(([^)]*)\))?")
MARKEN = {"Annahme", "Widerspruch"}
SPLITS = {"XOR", "AND", "OR", "ereignisbasiert"}
JANEIN = {"ja", "nein"}
STAND = {"erfüllt", "offen", "nicht erforderlich"}
BEDARF = {"normal", "hoch", "sehr hoch"}

# (Tabelle, Spalte) -> erlaubte Werte
WERTE = {
    ("2.3", "Art"): {"vorgelagert", "nachgelagert", "aufgerufen"},
    ("3.1", "Seite"): {"Kunde", "Organisation"},
    ("3.1", "Intern oder extern"): {"intern", "extern"},
    ("5.1", "Typ"): {"Gesetz", "Verordnung", "Satzung", "Richtlinie", "Arbeitsanweisung", "Norm", "Geschäftsregel"},
    ("6.1", "Personenbezug"): JANEIN,
    ("6.1", "Besonders sensibel"): JANEIN | {"–"},
    ("6.2", "Stand"): STAND,
    ("6.3", "Vertraulichkeit"): BEDARF,
    ("6.3", "Integrität"): BEDARF,
    ("6.3", "Verfügbarkeit"): BEDARF,
    ("6.6", "Art"): {"Kontrolle", "Freigabe"},
    ("6.6", "Vier-Augen-Prinzip"): JANEIN,
    ("6.7", "Darf entscheiden"): {"Mensch", "System nach festen Regeln", "KI mit Prüfung durch Mensch", "KI allein"},
    ("6.8", "Stand"): STAND,
    ("7.1", "Seite"): {"Kunde", "Organisation", "IT"},
    ("7.1", "Auslöserart"): {"ohne", "Nachricht", "Zeit", "Bedingung", "Signal"},
    ("7.2", "Aufgabentyp"): {"Benutzer", "Manuell", "Service", "Geschäftsregel", "Skript", "Senden", "Empfangen"},
    ("7.4", "Typ"): SPLITS | {"AND-Join", "OR-Join"},
    ("7.5", "Art"): {"Zeit", "Nachricht", "Fehler", "Eskalation", "Abbruch"},
    ("7.5", "Unterbricht"): JANEIN | {"–"},
    ("7.7", "Seite"): {"Kunde", "Organisation", "IT"},
    ("7.7", "Art"): {"Erfolg", "Ablehnung", "Abbruch", "Fehler"},
    ("8.1", "Zugriff über"): {"Benutzeroberfläche", "Schnittstelle", "Datei", "E-Mail", "intern"},
    ("8.4", "Datentyp"): {"Text", "Ganzzahl", "Dezimalzahl", "Wahrheitswert", "Datum", "Zeitpunkt", "Auswahl", "Liste", "Datei"},
    ("8.4", "Pflicht"): JANEIN,
    ("9", "Kategorie"): {"Fachfrage", "Rechtsfrage", "Abgrenzung", "Technik", "Daten", "Datenschutz", "Sicherheit", "Governance"},
    ("9", "Wirkung"): {"blockierend", "blockierend für Workflow", "nicht blockierend"},
    ("9", "Status"): {"offen", "beantwortet", "zurückgestellt"},
    ("10.2", "Art"): {"Schwachstelle", "Medienbruch", "fehlende Kontrolle", "Verbesserung"},
    ("11.1", "Typ"): {"Chat", "Dokument", "URL", "Plugin", "Interview", "Prozessmodell"},
    ("11.1", "Status"): {"ausgewertet", "nicht abrufbar", "nicht lesbar"},
}
FELDER = {
    "Prozesstyp": {"Managementprozess", "Kernprozess", "Unterstützungsprozess"},
    "Ebene": {"Hauptprozess", "Teilprozess", "Detailprozess"},
    "Ist oder Soll": {"Ist-Prozess", "Soll-Prozess"},
    "Verwendung": {"Prozessmodell", "technischer Workflow", "beides"},
}
# Spalten, die nur IDs dieser Art enthalten dürfen (sonst nn oder –)
VERWEISE = {("3.2", "System"): "SYS", ("3.3", "Zugeordnete Rolle"): "ROL", ("7.2", "Input"): "D", ("7.2", "Output"): "D",
            ("7.6", "Inhalt"): "D", ("7.6", "Kanal"): "KAN", ("8.1", "Schritt"): "S", ("8.1", "System"): "SYS",
            ("8.1", "Liest"): "D", ("8.1", "Schreibt"): "D", ("8.2", "Von"): "SYS", ("8.2", "An"): "SYS",
            ("8.2", "Daten"): "D", ("8.2", "Auslösender Schritt"): "S", ("8.3", "Schritt"): "S", ("8.4", "Daten"): "D",
            ("8.5", "Verzweigung"): "G", ("6.1", "Daten"): "D", ("6.1", "Rechtsgrundlage"): "R", ("6.4", "Rolle"): "ROL", ("6.4", "Daten"): "D",
            ("6.5", "Verantwortet"): "ROL", ("6.6", "Schritt"): "S", ("6.6", "Erinnerung"): "FR", ("6.7", "Mensch greift ein"): "ROL",
            ("6.7", "Rechtsgrundlage"): "R", ("7.7", "Ergebnis"): "D"}
DATENSCHUTZ = [
    ("eine E-Mail-Adresse", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("eine IBAN", re.compile(r"\b[A-Z]{2}\d{2}(?: ?\d{4}){3,}")),
    ("eine Telefonnummer", re.compile(r"(?<![\w/.-])(?:\+49|0\d{2,4})[ /-]\d[\d /-]{4,}\d")),
    ("eine IP-Adresse", re.compile(r"(?<![\d.])(?:\d{1,3}\.){3}\d{1,3}(?![\d.])")),
    ("Zugangsdaten in einer URL", re.compile(r"[?&](?:token|key|apikey|api_key|session|sessionid|sid|password)=", re.I)),
]


def rein(text):
    """Zelle ohne Markierungen."""
    return re.sub(r"\s*\[(?:Annahme|Widerspruch)\]", "", text or "").replace("**", "").strip()


def daten(text):
    return {d for d, _ in DATEN.findall(text or "")}


def lies(text):
    """Abschnitte einer Datei: Nummer -> {titel, text, kopf, zeilen}."""
    teile, nummer = {}, None
    for nr, zeile in enumerate(text.split("\n"), 1):
        treffer = re.match(r"#{1,2} (\d+(?:\.\d+)?) (.+)", zeile)
        if treffer:
            nummer = treffer[1]
            teile.setdefault(nummer, {"titel": treffer[2].strip(), "text": "", "kopf": None, "zeilen": [], "fehler": []})
            continue
        if nummer is None or zeile.startswith(">"):
            continue
        teil = teile[nummer]
        teil["text"] += zeile + "\n"
        if not zeile.startswith("|"):
            continue
        werte = [z.strip().replace("\\|", "|") for z in re.split(r"(?<!\\)\|", zeile.strip())[1:-1]]
        if teil["kopf"] is None:
            teil["kopf"] = werte
        elif all(re.fullmatch(r":?-+:?", z) for z in werte):
            continue
        elif len(werte) != len(teil["kopf"]):
            teil["fehler"].append(f"Zeile {nr}: {len(werte)} Zellen, die Tabelle {nummer} hat {len(teil['kopf'])} Spalten")
        else:
            teil["zeilen"].append({**dict(zip(teil["kopf"], werte)), "_nr": nr})
    return teile


class Pruefung:
    def __init__(self, text, vorlage):
        self.zeilen = text.split("\n")
        self.teile, self.soll = lies(text), lies(vorlage)
        self.fehler, self.warnungen = [], []

    def f(self, text):
        if text not in self.fehler:
            self.fehler.append(text)

    def w(self, text):
        if text not in self.warnungen:
            self.warnungen.append(text)

    def tab(self, nummer):
        return self.teile.get(nummer, {}).get("zeilen", [])

    def aufbau(self):
        if [n for n in self.teile if n in self.soll] != [n for n in self.soll if n in self.teile]:
            self.f("Die Abschnitte stehen nicht in der Reihenfolge der Vorlage")
        for n, soll in self.soll.items():
            teil = self.teile.get(n)
            if teil is None:
                self.f(f"Abschnitt {n} {soll['titel']} fehlt")
                continue
            self.fehler += teil["fehler"]
            if not soll["kopf"]:
                continue
            if teil["kopf"] is None or not teil["zeilen"]:
                if n in PFLICHT:
                    self.f(f"{n} {soll['titel']} ist Pflicht, die Tabelle fehlt oder ist leer")
                elif teil["kopf"] or teil["text"].strip() not in ("entfällt", "nn"):
                    self.f(f'{n}: ohne Tabelle nur "entfällt" oder "nn" eintragen')
            elif teil["kopf"] != soll["kopf"]:
                self.f(f"{n}: Spalten weichen von der Vorlage ab, vorgesehen: {' | '.join(soll['kopf'])}")
            for z in teil["zeilen"]:
                for spalte, wert in z.items():
                    if wert == "":
                        self.f(f'Zeile {z["_nr"]}: Zelle "{spalte}" ist leer, stattdessen "nn" oder "–"')
        for n in ("2.1", "2.2"):
            if [rein(z.get("Feld")) for z in self.tab(n)] != [z["Feld"] for z in self.soll[n]["zeilen"]]:
                self.f(f"{n}: Felder weichen von der Vorlage ab: {', '.join(z['Feld'] for z in self.soll[n]['zeilen'])}")
        for n in ("6.2", "6.8"):
            if [rein(z.get("Thema")) for z in self.tab(n)][:len(self.soll[n]["zeilen"])] != [z["Thema"] for z in self.soll[n]["zeilen"]]:
                self.f(f"{n}: vorgegebene Themen fehlen: {', '.join(z['Thema'] for z in self.soll[n]['zeilen'])}")
        for n in set(self.teile) - set(self.soll):
            self.f(f"Abschnitt {n} gibt es in der Vorlage nicht")
        if self.teile.get("1.2", {}).get("text", "").split() != self.soll["1.2"]["text"].split():
            self.f("1.2: Leseregeln nicht unverändert aus der Vorlage übernommen")
        kurz = self.teile.get("1.1", {}).get("text", "")
        if len(kurz.split()) < 40:
            self.f("1.1: Zusammenfassung fehlt oder ist zu kurz, 5 bis 8 Sätze")
        for zeile in ("Blockierende Fragen:", "Nur für Workflows blockierend:"):
            if zeile not in kurz:
                self.f(f'1.1: Zeile "{zeile}" fehlt')
        for nr, zeile in enumerate(self.zeilen, 1):
            if zeile.startswith(">"):
                self.f(f"Zeile {nr}: Ausfüllregel nicht gelöscht")
            for inhalt in re.findall(r"\[([^\[\]]*)\](?!\()", zeile):
                if inhalt not in MARKEN:
                    self.f(f"Zeile {nr}: Platzhalter [{inhalt}] nicht ersetzt")
            for art, muster in DATENSCHUTZ:
                if muster.search(zeile):
                    self.f(f"Zeile {nr}: enthält vermutlich {art}")
            if re.search(r"\bADONIS\b|ADONIS_", zeile):
                self.w(f"Zeile {nr}: nennt ADONIS, der Steckbrief soll neutral bleiben")

    def werte(self):
        def pruefe(z, name, wert, erlaubt):
            if wert not in erlaubt | {"nn", ""}:
                self.f(f'Zeile {z["_nr"]}: {name} "{wert}" ist nicht erlaubt, möglich: {", ".join(sorted(erlaubt))}')

        for (n, spalte), erlaubt in WERTE.items():
            for z in self.tab(n):
                pruefe(z, spalte, rein(z.get(spalte)), erlaubt)
        self.feld = {}
        for n in ("2.1", "2.2"):
            for z in self.tab(n):
                name, wert = rein(z.get("Feld")), rein(z.get("Wert"))
                self.feld[name] = wert
                if name in FELDER:
                    pruefe(z, name, wert, FELDER[name])
                if name in ("Prozesseigner", "Prozessmanager") and not re.fullmatch(r"ROL\d{2,3}|nn", wert):
                    self.f(f'Zeile {z["_nr"]}: {name} als ROL-ID oder "nn" angeben')
        for z in self.tab("6.4"):
            for teil in rein(z.get("Rechte")).split(";"):
                pruefe(z, "Rechte", teil.strip(), {"lesen", "ändern", "löschen"})
        for (n, spalte), praefix in VERWEISE.items():
            for z in self.tab(n):
                for teil in rein(z.get(spalte)).split(";"):
                    if not re.fullmatch(praefix + r"\d{2,3}(?: \([^)]*\))?|nn|–", teil.strip()):
                        self.f(f'Zeile {z["_nr"]}: {spalte} enthält "{teil.strip()}", erlaubt sind nur {praefix}-IDs, "nn" oder "–"')

    def ids(self):
        self.vergeben = {}
        for praefix, orte in VERGABE.items():
            for z in (z for n in orte for z in self.tab(n)):
                i = z.get("ID", "")
                if not re.fullmatch(praefix + r"\d{2,3}", i):
                    self.f(f'Zeile {z["_nr"]}: ID "{i}" passt nicht zum Schema {praefix}01')
                elif i in self.vergeben:
                    self.f(f'Zeile {z["_nr"]}: {i} ist doppelt vergeben, zuerst in Zeile {self.vergeben[i]}')
                else:
                    self.vergeben[i] = z["_nr"]
        genutzt = defaultdict(set)
        fest = set(self.soll["1.2"]["text"].split("\n"))
        for nr, zeile in enumerate(self.zeilen, 1):
            if zeile not in fest or not zeile:
                for i in ID.findall(re.sub(r"https?://[^\s|)]+", "", zeile)):
                    genutzt[i].add(nr)
        for i, stellen in sorted(genutzt.items()):
            if i not in self.vergeben:
                self.f(f"{i} wird in Zeile {min(stellen)} verwendet, ist aber nirgends definiert")
        for i, nr in self.vergeben.items():
            if re.match(r"(Q|D|SYS|KAN|FR)\d", i) and genutzt[i] <= {nr}:
                self.w(f"{i} ist definiert, wird aber nirgends verwendet")
        status = {z.get("ID"): z.get("Status") for z in self.tab("11.1")}
        for n, teil in self.teile.items():
            for z in teil["zeilen"]:
                quelle = z.get("Quelle")
                if quelle is None:
                    continue
                qs = re.findall(r"\bQ\d{2,3}\b", quelle)
                for q in qs:
                    if status.get(q, "ausgewertet") != "ausgewertet":
                        self.f(f'Zeile {z["_nr"]}: Quelle {q} hat den Status "{status[q]}" und darf nicht verwendet werden')
                rest = " ".join(str(v) for k, v in z.items() if k not in ("Quelle", "_nr"))
                if not qs and n != "9" and rein(z.get("Feld")) not in ("Version", "Datum", "Status") and not re.search(r"\bnn\b", rest):
                    self.f(f'Zeile {z["_nr"]}: Quelle fehlt, Q-ID eintragen')

    def ablauf(self):
        rolle = {z.get("ID"): rein(z.get("Seite")) for z in self.tab("3.1")}
        schritte = {z.get("ID"): z for z in self.tab("7.2")}
        gates = {z.get("ID"): z for z in self.tab("7.4")}
        mitten = {z.get("ID"): z for z in self.tab("7.5")}
        starts = {z.get("ID"): rein(z.get("Seite")) for z in self.tab("7.1")}
        enden = {z.get("ID"): rein(z.get("Seite")) for z in self.tab("7.7")}
        self.schritte, self.system = schritte, {}
        seite = {**starts, **enden}
        for i, z in schritte.items():
            wer = rein(z.get("Ausführung durch"))
            if re.fullmatch(r"SYS\d{2,3}", wer):
                seite[i], self.system[i] = "IT", wer
                if rein(z.get("Aufgabentyp")) in ("Benutzer", "Manuell"):
                    self.f(f"{i}: Aufgabentyp {z['Aufgabentyp']} passt nicht zu einem System")
            elif wer in rolle:
                seite[i] = rolle[wer]
                if rein(z.get("Aufgabentyp")) in ("Service", "Geschäftsregel", "Skript"):
                    self.f(f"{i}: Aufgabentyp {z['Aufgabentyp']} führt ein System aus, bei \"Ausführung durch\" die SYS-ID eintragen")
            else:
                self.f(f'{i}: "Ausführung durch" braucht genau eine ROL-ID oder SYS-ID')
        if [z.get("ID") for z in self.tab("7.2")] != [z.get("ID") for z in self.tab("7.3")]:
            self.f("7.2 und 7.3 enthalten nicht dieselben IDs in derselben Reihenfolge")

        kanten = set()
        for i, z in [*((z.get("ID"), z) for z in self.tab("7.1")), *schritte.items(), *mitten.items()]:
            ziele = KNOTEN.findall(z.get("Weiter mit", ""))
            if len(ziele) != 1:
                self.f(f'{i}: "Weiter mit" braucht genau eine ID aus S, G oder EV')
            kanten |= {(i, n) for n in ziele}
        for i, z in mitten.items():
            ort = rein(z.get("Position"))
            treffer = re.fullmatch(r"an (S\d{2,3})", ort)
            if treffer:
                kanten.add((treffer[1], i))
                if rein(z.get("Unterbricht")) == "–":
                    self.f(f'{i}: Unterbricht "ja" oder "nein" angeben')
            elif ort != "im Ablauf":
                self.f(f'{i}: Position muss "an S01" oder "im Ablauf" sein')
            if rein(z.get("Art")) == "Zeit" and not re.search(r"\bFR\d{2,3}\b|\bnn\b", z.get("Bedingung", "")):
                self.f(f"{i}: Bedingung braucht die FR-ID der Frist aus 5.3")
        for i, z in gates.items():
            kanten |= {(i, n) for w in self.ausgaenge(z) for n in KNOTEN.findall(w.split("→")[-1])}
        self.verzweigungen(gates, kanten)
        for _ in range(len(gates) + len(mitten) + 1):
            for a, b in kanten:
                if a in seite and b not in seite:
                    seite[b] = seite[a]
        self.seite = seite
        for a, b in sorted(kanten):
            if seite.get(a) and seite.get(b) and seite[a] != seite[b]:
                self.f(f"{a} ({seite[a]}) führt zu {b} ({seite[b]}), zwischen den Seiten eine Nachricht verwenden")
            if b in starts:
                self.f(f"{a} führt zum Startereignis {b}")

        self.nach = {i: self.erreichbar({i}, kanten) for i in seite}
        vom_start = self.erreichbar(set(starts), kanten)
        zum_ende = self.erreichbar(set(enden), {(b, a) for a, b in kanten})
        for i in [*schritte, *gates, *mitten, *enden]:
            if i not in vom_start:
                self.f(f"{i} ist von keinem Startereignis aus erreichbar")
        for i in [*starts, *schritte, *gates, *mitten]:
            if i not in zum_ende:
                self.f(f"Von {i} aus wird kein Prozessende erreicht")

        self.kanten, self.gates = kanten, gates
        self.nachrichten(schritte, starts, mitten)
        self.datenfluss(schritte)

    @staticmethod
    def erreichbar(von, kanten):
        nachbarn, offen, gesehen = defaultdict(set), list(von), set(von)
        for a, b in kanten:
            nachbarn[a].add(b)
        while offen:
            for n in nachbarn[offen.pop()] - gesehen:
                gesehen.add(n)
                offen.append(n)
        return gesehen

    @staticmethod
    def ausgaenge(z):
        return [a.strip() for a in rein(z.get("Ausgänge")).split(";") if a.strip()]

    def verzweigungen(self, gates, kanten):
        for i, z in gates.items():
            typ, wege = rein(z.get("Typ")), self.ausgaenge(z)
            for w in wege:
                if not re.fullmatch(r".+ → (?:EV|S|G)\d{2,3}", w):
                    self.f(f'{i}: Ausgang "{w}" braucht das Format "Bedingung → ID"')
            namen = [w.split("→")[0].strip() for w in wege]
            ziele = [w.split("→")[-1].strip() for w in wege]
            if len(set(ziele)) < len(ziele):
                self.f(f"{i}: mehrere Ausgänge führen zum selben Element")
            if typ in SPLITS and len(wege) < 2:
                self.f(f"{i}: {typ} braucht mindestens zwei Ausgänge")
            if typ.endswith("-Join"):
                if len(wege) != 1:
                    self.f(f"{i}: {typ} braucht genau einen Ausgang")
                if len({a for a, b in kanten if b == i}) < 2:
                    self.f(f"{i}: {typ} führt weniger als zwei Wege zusammen")
            if typ in ("XOR", "OR") and not rein(z.get("Frage")).endswith("?"):
                self.f(f'{i}: Frage muss mit "?" enden')
            standard = rein(z.get("Standardausgang"))
            if typ in ("XOR", "OR", "ereignisbasiert") and standard not in namen and standard != "nn":
                self.f(f"{i}: Standardausgang muss einer der Ausgänge oder \"nn\" sein: {', '.join(namen)}")
            if typ in ("AND", "OR") and rein(gates.get(rein(z.get("Zusammenführung")), {}).get("Typ")) != typ + "-Join":
                self.f(f"{i}: Zusammenführung muss auf ein {typ}-Join zeigen")

    def nachrichten(self, schritte, starts, mitten):
        self.eingang = defaultdict(set)
        sender = set()
        empfang = {i for i, z in schritte.items() if rein(z.get("Aufgabentyp")) == "Empfangen"}
        empfang |= {z.get("ID") for z in self.tab("7.1") if rein(z.get("Auslöserart")) == "Nachricht"}
        empfang |= {i for i, z in mitten.items() if rein(z.get("Art")) == "Nachricht"}
        for z in self.tab("7.6"):
            i, von, an = z.get("ID"), rein(z.get("Von")), rein(z.get("An"))
            aussen = {"Kunde", "Organisation", "IT"} - set(self.seite.values())
            a, b = self.seite.get(von, von), self.seite.get(an, an)
            if von not in schritte and von not in aussen:
                self.f(f'{i}: Von muss ein Schritt sein, nicht "{von}"')
            if an not in empfang and an not in aussen:
                self.f(f'{i}: An muss ein Nachrichten-Start, ein Empfangen-Schritt oder ein Ereignis der Art Nachricht sein, nicht "{an}"')
            if a == b:
                self.f(f"{i}: {von} und {an} liegen auf derselben Seite")
            sender.add(von)
            inhalt = daten(z.get("Inhalt"))
            self.eingang[an] |= inhalt
            if von in schritte:
                fehlt = inhalt - daten(schritte[von].get("Output"))
                if fehlt:
                    self.f(f"{i} überträgt {', '.join(sorted(fehlt))}, das ist kein Output von {von}")
            if an in schritte:
                fehlt = inhalt - daten(schritte[an].get("Input"))
                if fehlt:
                    self.f(f"{i} überträgt {', '.join(sorted(fehlt))}, das ist kein Input von {an}")
        for i in sorted(empfang - set(self.eingang), key=str):
            self.f(f"{i} wartet auf eine Nachricht, in 7.6 kommt aber keine an")
        for i, z in schritte.items():
            if rein(z.get("Aufgabentyp")) == "Senden" and i not in sender:
                self.f(f"{i}: Aufgabentyp Senden, aber in 7.6 geht keine Nachricht davon aus")

    def datenfluss(self, schritte):
        status = {z.get("ID"): {s.strip() for s in rein(z.get("Statuswerte")).split(";")} for z in self.tab("4.1")}
        gelesen, geschrieben = defaultdict(set), defaultdict(set)
        for z in self.tab("8.1"):
            s = rein(z.get("Schritt"))
            gelesen[s] |= daten(z.get("Liest"))
            geschrieben[s] |= daten(z.get("Schreibt"))
            for spalte, ziel in (("Liest", "Input"), ("Schreibt", "Output")):
                fehlt = daten(z.get(spalte)) - daten(schritte.get(s, {}).get(ziel))
                if s in schritte and fehlt:
                    self.f(f"8.1: {s} {spalte.lower()} {', '.join(sorted(fehlt))}, das ist kein {ziel} von {s}")
        for i, z in schritte.items():
            for d, stand in DATEN.findall(z.get("Input", "") + "; " + z.get("Output", "")):
                if stand and stand not in status.get(d, {stand}):
                    self.f(f'{i}: Status "{stand}" steht bei {d} nicht in 4.1')
            for d in daten(z.get("Input")) - gelesen[i]:
                frueher = any(d in daten(p.get("Output")) and i in self.nach.get(k, ()) and k != i for k, p in schritte.items())
                nachricht = any(d in inhalt and i in self.nach.get(k, ()) for k, inhalt in self.eingang.items())
                if not frueher and not nachricht:
                    self.w(f"{i} braucht {d}, vorher entsteht es auf dieser Seite nicht und kommt mit keiner Nachricht")
        gebraucht = set().union(*(daten(z.get("Input")) for z in schritte.values()), *(daten(z.get("Ergebnis")) for z in self.tab("7.7")),
                                *(daten(z.get("Inhalt")) for z in self.tab("7.6")), set())
        for i, z in schritte.items():
            for d in sorted(daten(z.get("Output")) - gebraucht):
                self.w(f"{i} erzeugt {d}, danach wird es nirgends gebraucht")

    def governance(self):
        objekte = [z.get("ID") for z in self.tab("4.1")]
        zeilen = [rein(z.get("Daten")) for z in self.tab("6.1")]
        for d in objekte:
            if zeilen.count(d) != 1:
                self.f(f"6.1: {d} braucht genau eine Zeile")
        for i in [z.get("ID") for z in self.tab("3.3")]:
            if i not in {rein(z.get("Gegenstand")) for z in self.tab("6.3")}:
                self.f(f"6.3: Schutzbedarf für {i} fehlt, notfalls \"nn\"")

        # Rechte passen zu den Schritten der Organisation
        rechte = defaultdict(set)
        for z in self.tab("6.4"):
            for d in daten(z.get("Daten")):
                rechte[rein(z.get("Rolle")), d] |= {r.strip() for r in rein(z.get("Rechte")).split(";")}
        for i, z in self.schritte.items():
            r = rein(z.get("Ausführung durch"))
            if self.seite.get(i) != "Organisation":
                continue
            for spalte, recht in (("Input", "lesen"), ("Output", "ändern")):
                fehlt = [d for d in sorted(daten(z.get(spalte))) if not rechte[r, d] & {recht, "nn"}]
                if fehlt:
                    self.f(f'6.4: {r} braucht für {i} das Recht "{recht}" auf {", ".join(fehlt)}')

        # Verantwortung und Entscheidungen
        bezug = [rein(z.get("Bezug")) for z in self.tab("6.5")]
        if bezug.count("Gesamtprozess") != 1:
            self.f('6.5: genau eine Zeile "Gesamtprozess" nötig')
        for z in self.tab("6.5"):
            if not re.fullmatch(r"ROL\d{2,3}|nn", rein(z.get("Verantwortet"))):
                self.f(f'Zeile {z["_nr"]}: Verantwortet braucht genau eine ROL-ID oder "nn"')
        entschieden = {rein(z.get("Bezug")) for z in self.tab("6.7")}
        for g, z in self.gates.items():
            if rein(z.get("Typ")) not in ("XOR", "OR") or self.seite.get(g) == "Kunde":
                continue
            if g not in entschieden:
                self.f(f"6.7: {g} fehlt, wer darf entscheiden?")
            for a, b in sorted(self.kanten):
                if b == g and a in self.schritte and self.seite.get(a) == "Organisation" and a not in bezug:
                    self.f(f"6.5: {a} steht direkt vor der Entscheidung {g}, die Verantwortung fehlt")
        for z in self.tab("6.7"):
            wer = rein(z.get("Darf entscheiden"))
            if wer == "KI mit Prüfung durch Mensch" and not re.search(r"ROL\d", z.get("Mensch greift ein", "")):
                self.f(f'6.7: {rein(z.get("Bezug"))} braucht unter "Mensch greift ein" eine Rolle')
            if wer == "KI allein":
                self.w(f'6.7: {rein(z.get("Bezug"))} entscheidet eine KI allein, bitte beim Nutzer rückfragen')
        for z in self.tab("6.6"):
            s = rein(z.get("Schritt"))
            if rein(z.get("Art")) == "Freigabe" and self.seite.get(s) == "IT":
                self.f(f'{z.get("ID")}: Freigabe in {s}, diesen Schritt führt ein System aus')

        # Datenschutzlücken brauchen eine offene Frage
        fragen = [z for z in self.tab("9") if rein(z.get("Status")) == "offen" and rein(z.get("Kategorie")) == "Datenschutz"]
        bezuege = " ".join(z.get("Bezug", "") for z in fragen)
        for z in fragen:
            if rein(z.get("Wirkung")) == "nicht blockierend":
                self.f(f'{z.get("ID")}: Lücke beim Datenschutz, Wirkung mindestens "blockierend für Workflow"')
        for n, spalte in (("6.1", "Daten"), ("6.2", "Thema")):
            for z in self.tab(n):
                offen = [k for k, v in z.items() if k not in ("Quelle", "_nr") and re.search(r"\bnn\b", str(v))]
                if rein(z.get("Stand")) == "offen" or offen:
                    if not re.search(r"(?<![\d.])" + re.escape(n) + r"(?![\d.]*\d)", bezuege) and not (n == "6.1" and rein(z.get(spalte)) in bezuege):
                        self.f(f'{n}: "{rein(z.get(spalte))}" hat Lücken, dazu fehlt in Kapitel 9 eine offene Frage der Kategorie Datenschutz')

    def technik(self):
        in_71 = {(rein(z.get("Schritt")), rein(z.get("System"))) for z in self.tab("8.1")}
        in_73 = {rein(z.get("Schritt")) for z in self.tab("8.3")}
        for s, system in self.system.items():
            if (s, system) not in in_71:
                self.f(f"{s} wird von {system} ausgeführt, der Zugriff fehlt in 8.1")
            if s not in in_73:
                self.f(f"{s} wird von {system} ausgeführt, die Zeile in 8.3 fehlt")
        for s in sorted(in_73 - set(self.system)):
            self.f(f"8.3 nennt {s}, diesen Schritt führt kein System aus")
        orte = {z.get("ID"): rein(z.get("Seite")) for z in self.tab("3.1")}
        for z in self.tab("3.3"):
            r = rein(z.get("Zugeordnete Rolle"))
            if r != "nn" and orte.get(r) != "Organisation":
                self.f(f'{z.get("ID")}: Zugeordnete Rolle muss eine Rolle der Organisation sein')
        felder = {f"{rein(z.get('Daten'))}.{rein(z.get('Feld'))}" for z in self.tab("8.4")}
        for z in self.tab("8.4"):
            if not re.fullmatch(r"[a-z][a-z0-9_]*", rein(z.get("Feld"))):
                self.f(f'Zeile {z["_nr"]}: Feld "{z.get("Feld")}" nur mit a-z, 0-9 und Unterstrich schreiben')
        gates = {z.get("ID"): z for z in self.tab("7.4")}
        belegt = set()
        for z in self.tab("8.5"):
            g, weg = rein(z.get("Verzweigung")), rein(z.get("Ausgang"))
            belegt.add((g, weg))
            if g in gates and weg not in [w.split("→")[0].strip() for w in self.ausgaenge(gates[g])]:
                self.f(f'8.5: {g} hat keinen Ausgang "{weg}"')
            for name in re.findall(r"\bD\d{2,3}\.\w+", z.get("Ausdruck", "")):
                if name not in felder:
                    self.f(f"8.5: Feld {name} fehlt in 8.4")
        for g, z in gates.items():
            if rein(z.get("Typ")) in ("XOR", "OR"):
                for weg in [w.split("→")[0].strip() for w in self.ausgaenge(z)]:
                    if (g, weg) not in belegt:
                        self.f(f'8.5: Bedingung für {g}, Ausgang "{weg}" fehlt, notfalls "nn"')

    def rest(self):
        kpis = self.tab("10.1")
        if kpis:
            if not 3 <= len(kpis) <= 8:
                self.w(f"10.1 enthält {len(kpis)} Kennzahlen, vorgesehen sind 3 bis 8")
            namen = " ".join(z.get("Kennzahl", "") for z in kpis).lower()
            for name in ("durchlaufzeit", "fallzahl", "fehlerquote"):
                if name not in namen:
                    self.w(f"10.1: Kennzahl {name.capitalize()} fehlt")
        status = self.feld.get("Status", "")
        if status not in ("Entwurf", "In Abstimmung", "Freigegeben"):
            self.f(f'2.1: Status "{status}" ist nicht erlaubt')
        self.block = [z for z in self.tab("9") if rein(z.get("Wirkung")) == "blockierend" and rein(z.get("Status")) == "offen"]
        self.workflow = [z for z in self.tab("9") if rein(z.get("Wirkung")) == "blockierend für Workflow" and rein(z.get("Status")) == "offen"]
        if status == "Freigegeben" and (self.block or self.workflow and self.feld.get("Verwendung") != "Prozessmodell"):
            self.f("Status Freigegeben, obwohl blockierende Fragen offen sind")
        for name, fragen in (("Blockierende Fragen:", self.block), ("Nur für Workflows blockierend:", self.workflow)):
            zeile = re.search(name + "(.*)", self.teile.get("1.1", {}).get("text", ""))
            if zeile and set(re.findall(r"\bO\d{2,3}\b", zeile[1])) != {z.get("ID") for z in fragen}:
                self.f(f'1.1: "{name}" stimmt nicht mit Kapitel 9 überein')
        for z in self.tab("9"):
            if (rein(z.get("Status")) == "beantwortet") == (rein(z.get("Antwort")) == "nn"):
                self.f(f'{z.get("ID")}: Status und Antwort passen nicht zusammen')

    def bericht(self):
        fehlt = [n for n in self.soll if n not in self.teile]
        if len(fehlt) > 10:
            print("FEHLER   Der Steckbrief folgt nicht der Vorlage von Process Profile 2.1, viele Abschnitte fehlen")
            return 1
        for schritt in (self.aufbau, self.werte, self.ids, self.ablauf, self.governance, self.technik, self.rest):
            schritt()
        for text in self.fehler:
            print("FEHLER  ", text)
        for text in self.warnungen:
            print("WARNUNG ", text)
        inhalt = "\n".join(z for z in self.zeilen if z.startswith("|"))
        print(f"\nErgebnis: {len(self.fehler)} Fehler, {len(self.warnungen)} Warnungen")
        print(f'Offen: {len(re.findall(r"(?<![a-zäöüß])nn(?![a-zäöüß])", inhalt))} Angaben "nn", {inhalt.count("[Annahme]")} Annahmen, '
              f'{inhalt.count("[Widerspruch]")} Widersprüche, {len(self.block)} blockierende Fragen, {len(self.workflow)} nur für Workflows')
        for z in self.block + self.workflow:
            print(f'  {z.get("ID")}: {z.get("Frage")}')
        return 1 if self.fehler else 0


def main():
    for strom in (sys.stdout, sys.stderr):
        if hasattr(strom, "reconfigure"):
            strom.reconfigure(encoding="utf-8")
    if len(sys.argv) != 2 or sys.argv[1] in ("-h", "--help"):
        sys.exit(__doc__)
    try:
        text, vorlage = (Path(p).read_text(encoding="utf-8-sig") for p in (sys.argv[1], VORLAGE))
    except (OSError, UnicodeDecodeError) as grund:
        sys.exit(f"Datei nicht lesbar: {grund}")
    sys.exit(Pruefung(text, vorlage).bericht())


if __name__ == "__main__":
    main()
