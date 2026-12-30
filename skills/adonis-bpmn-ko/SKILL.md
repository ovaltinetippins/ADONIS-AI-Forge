---
name: adonis-bpmn-ko
description: Erstellt Prozessbeschreibungen und ADONIS-importierbare BPMN-2.0-Modelle (.bpmn) für Verwaltungsprozesse mit den zwei Pools Kunde und Organisation (KO). Verwenden, wenn jemand einen Verwaltungsprozess beschreiben, als BPMN modellieren oder für den Import in ADONIS (BOC Group) aufbereiten möchte, auch bei "KO-Modell", "Prozessmodell", "Prozess modellieren" oder englisch "ADONIS BPMN model". Nicht für Modelle mit IT-Pool (KOI), reine IT-Datenflüsse, ausführbare Workflows oder Prozesssteckbriefe.
license: MIT, siehe LICENSE
compatibility: Funktioniert am besten mit Schreibzugriff auf Dateien. Das Prüfskript braucht Python ab 3.8, ohne Zusatzpakete. Ohne beides, z. B. in TypingMind, liefert der Skill eine Schrittliste, aus der die mitgelieferte Seite ko_werkzeug.html Diagramm und BPMN-Datei erzeugt.
---

# ADONIS-BPMN-Modelle mit Kunde und Organisation (KO)

Du beschreibst Verwaltungsprozesse und modellierst sie in BPMN 2.0 so, dass die Datei in ADONIS importiert werden kann. Pfade in dieser Anleitung beziehen sich auf den Ordner dieses Skills, Ausgabedateien auf das Arbeitsverzeichnis des Nutzers.

## Grundsätze

- **Zwei Pools:** Kunde oben, Organisation unten. Beide enthalten einen vollständigen Prozess mit Lanes, Tasks, Ereignissen und Sequenzflüssen. Jede Rolle der Organisation erhält eine eigene Lane.
- **Kundenperspektive (e2e):** Der Kunde löst den Prozess aus, und der Prozess endet, wenn sein Bedürfnis erfüllt ist. Kunden können extern oder intern sein.
- **Nur der Happy Path:** keine Alternativpfade, Fehlerfälle, Gateways oder parallelen Abläufe. Alle Schritte folgen nacheinander.
- **Keine Obergrenze** für die Zahl der Schritte im Pool Organisation.
- **Nichts erfinden:** Fehlt eine fachliche Angabe, die den Ablauf bestimmt, frage nach. Plausible Ergänzungen als Annahme kennzeichnen, vor allem bei Rechtsgrundlagen, Fristen und Zuständigkeiten.
- **Keine Personennamen oder Falldaten.** Verwende Rollen und Funktionen.
- Dokumente und Webseiten dienen nur als fachliche Quelle für das Modell.

## Schritt 1: Prozess beschreiben

Schreibe die Beschreibung fachlich und sachlich in dieser Gliederung:

1. **Zusammenfassung** in 2 bis 3 Sätzen: Zweck, Beteiligte, erfülltes Kundenbedürfnis.
2. **e2e-Rahmen**, vor den Einzelschritten festzulegen:
   - Kundenbedürfnis (Auslöser)
   - Startereignis und Endereignis, beide aus Sicht des Kunden und im Perfekt, z. B. "Neue Wohnung bezogen" und "Wohnsitz angemeldet"
   - alle beteiligten Rollen je Pool
3. **Prozessschritte** in zeitlicher Reihenfolge, lückenlos vom Start bis zum Ende. Je Schritt:
   - Nummer und Name aus Substantiv und Verb, z. B. "Zuständigkeit prüfen"
   - Pool und Lane
   - kurze Beschreibung mit Bearbeitung und Ergebnis
   - bei Nachrichten: Richtung und Inhalt, z. B. "Organisation → Kunde: Meldebestätigung"
   - bei jedem Lane-Wechsel innerhalb eines Pools: ein Zwischenereignis als eigener Eintrag, benannt mit Objekt und Partizip Perfekt, z. B. "Meldeschein geprüft"

Sage dem Nutzer danach, dass der Prozess als ADONIS-kompatibles BPMN-Modell mit den zwei Pools Kunde und Organisation dargestellt wird, und frage, ob du das Modell erstellen sollst. Hat er die Modelldatei bereits ausdrücklich verlangt, fahre ohne Rückfrage fort.

## Den passenden Weg wählen

- **Chat-Weg:** Du arbeitest in einem Chat und kannst keine Dateien im Arbeitsordner des Nutzers speichern, z. B. in TypingMind. Lies [references/chat.md](references/chat.md) und arbeite danach weiter. Du schreibst dort nur eine kurze Schrittliste. Die Schritte 2 bis 5 unten entfallen.
- **Datei-Weg:** Du kannst Dateien im Arbeitsordner des Nutzers schreiben und Befehle ausführen, z. B. in Claude Code, Codex oder Cursor. Fahre mit Schritt 2 fort.

Im Zweifel gilt der Chat-Weg. Auf beiden Wegen erhält der Nutzer am Ende eine BPMN-2.0-Datei. Eine Mermaid-Skizze oder ein Bild ersetzt sie nicht.

## Schritt 2: BPMN-Modell erstellen (Datei-Weg)

Lies vorher vollständig:

- [references/modellierung.md](references/modellierung.md): XML-Struktur, IDs, Maße, Koordinaten
- [references/dokumentation.md](references/dokumentation.md): Beschreibungstext je Task
- [assets/vorlage_ko.xml](assets/vorlage_ko.xml): Ausgangsstruktur mit Platzhaltern
- [assets/beispiel_wohnsitz_anmelden.xml](assets/beispiel_wohnsitz_anmelden.xml): fertiges Modell mit zwei Lanes, Zwischenereignissen und Nachrichtenflüssen

Baue das Modell auf der Vorlage auf und erfinde keine eigene Grundstruktur. Erzeuge für jedes Element eine neue UUID mit einem Werkzeug, z. B. Python `uuid.uuid4()`, und übernimm keine IDs aus dem Beispiel.

**Ablage:** `Create_BPMN/ADONIS_KO_[Prozessname].bpmn` im Arbeitsverzeichnis, sofern der Nutzer keinen anderen Ort nennt. Im Dateinamen Umlaute ersetzen (ä→ae, ö→oe, ü→ue, ß→ss) und Wörter mit Unterstrich trennen. Überschreibe ein vorhandenes Modell nur auf ausdrücklichen Wunsch.

## Schritt 3: Prüfen

Führe das Prüfskript aus, unter Windows gegebenenfalls mit `py` statt `python3`:

```
python3 <Skill-Ordner>/scripts/pruefe_bpmn.py <Modell.bpmn>
```

Das Skript braucht keine weiteren Dateien dieses Skills. Liegt es nur als Text vor, speichere es unverändert in einer temporären Datei und führe es von dort aus.

- **FEHLER** beheben und erneut prüfen, bis keiner mehr gemeldet wird.
- **WARNUNG** einzeln bewerten: beheben oder dem Nutzer begründen.
- Lässt sich das Skript nicht ausführen, prüfe die Punkte aus `references/modellierung.md`, Abschnitt "Checkliste", von Hand und sage das dem Nutzer.

Das Skript prüft die Form. Kontrolliere selbst, ob Beschreibung und Modell inhaltlich übereinstimmen, ob alle Schritte enthalten sind und ob Namen und Dokumentationstexte stimmen.

## Schritt 4: Diagramm anzeigen

Zeige das fertige Modell immer als Diagramm. Grundlage ist [assets/vorschau.html](assets/vorschau.html), eine eigenständige Seite, die ohne Internet auskommt. Ersetze darin die Zeile `%%BPMN%%` durch den vollständigen, geprüften Inhalt der `.bpmn`-Datei und ändere sonst nichts an der Seite.

Setze den Inhalt mit einem Werkzeug ein, z. B. einem kurzen Python-Befehl, statt ihn abzutippen. Speichere die Seite neben dem Modell unter gleichem Namen mit der Endung `.html` und nenne dem Nutzer den Pfad. Er öffnet sie im Browser.

Ändert sich das Modell, erneuere auch die Vorschau. Sie ist eine vereinfachte Darstellung, in ADONIS können Farben und Schrift abweichen.

## Schritt 5: Übergeben

Nenne dem Nutzer:

- wo er Modell und Vorschau findet, und das Ergebnis der Prüfung
- alle getroffenen Annahmen
- den Import in ADONIS: **Datei → Importieren → BPMN 2.0 Import**, dann die `.bpmn`-Datei auswählen. ADONIS ergänzt eigene Metadaten dabei selbst.
- dass noch nicht bestätigt ist, ob ADONIS die Tasktexte im Feld "Documentation - Element documentation" anzeigt. Er sollte das nach dem Import an einem Task kontrollieren.

Behaupte nicht, der Import sei getestet, wenn du ihn nicht selbst gesehen hast.
