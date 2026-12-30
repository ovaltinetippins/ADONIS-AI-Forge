# Chat-Weg: Modell ohne Dateizugriff erstellen

Du schreibst eine kurze Schrittliste. Das fertige KO-Werkzeug erzeugt daraus die BPMN-Datei mit IDs, Koordinaten und Namespaces und zeichnet das Diagramm. Das Werkzeug gibt es in zwei Formen:

- **Plugin:** die Funktion `ko_modell_anzeigen`, falls sie dir zur Verfügung steht
- **Seite:** `ko_werkzeug.html` aus dem Ordner `assets` dieses Skills, die der Nutzer in seinem Browser öffnet

## 1. Schrittliste schreiben

Eine Zeile je Element, streng in zeitlicher Reihenfolge über beide Pools hinweg. Felder mit ` | ` trennen.

| Zeile | Bedeutung |
|---|---|
| `PROZESS \| Name` | Name des Prozesses, erste Zeile |
| `KUNDE \| Lane` | Pool Kunde mit seiner Rolle |
| `ORGANISATION \| Lane \| Lane` | Pool Organisation, je Rolle eine Lane, die erste oben |
| `START \| Lane \| Ereignis` | Startereignis, nur einmal und beim Kunden |
| `AUFGABE \| Lane \| Name \| Beschreibung` | Task mit Pflichtbeschreibung: Bearbeitung und Ergebnis in 1 bis 3 Sätzen |
| `NACHRICHT \| Empfängerlane \| Ereignis \| Inhalt` | Nachricht der direkt davor stehenden AUFGABE an den anderen Pool. Das Empfangsereignis entsteht automatisch, beim ersten Mal als Start der Organisation |
| `WECHSEL \| Neue Lane \| Ereignis` | Übergabe an eine andere Lane im selben Pool, direkt nach dem letzten Element der alten Lane |
| `ENDE \| Lane \| Ereignis` | Endereignis, genau eines je Pool |

Regeln:

- Lane-Namen überall genau gleich schreiben. Jeder Name kommt nur einmal vor.
- Aufgaben mit Substantiv und Verb benennen ("Antrag prüfen"), Ereignisse mit Objekt und Partizip Perfekt ("Antrag geprüft").
- Jeder Pool macht dort weiter, wo er zuletzt war. Nach einer NACHRICHT kann der sendende Pool weiterarbeiten oder enden.
- Mindestens eine NACHRICHT in jede Richtung.
- Keine Verzweigungen, keine leeren Felder, jede Zeile ohne Umbruch.

Beispiel:

```
PROZESS | Parkausweis beantragen
KUNDE | Anwohner
ORGANISATION | Bürgerservice | Sachbearbeitung Verkehr
START | Anwohner | Parkausweis benötigt
AUFGABE | Anwohner | Antrag einreichen | Der Anwohner reicht den Antrag mit Nachweisen ein. Ergebnis ist der eingereichte Antrag.
NACHRICHT | Bürgerservice | Antrag eingegangen | Antrag mit Nachweisen
AUFGABE | Bürgerservice | Antrag erfassen | Der Bürgerservice erfasst den Antrag im Fachverfahren. Ergebnis ist der erfasste Antrag.
WECHSEL | Sachbearbeitung Verkehr | Antrag erfasst
AUFGABE | Sachbearbeitung Verkehr | Anspruch prüfen | Die Sachbearbeitung prüft Wohnsitz und Fahrzeug. Ergebnis ist der bestätigte Anspruch.
AUFGABE | Sachbearbeitung Verkehr | Parkausweis versenden | Die Sachbearbeitung stellt den Parkausweis aus und versendet ihn. Ergebnis ist der versandte Parkausweis.
NACHRICHT | Anwohner | Parkausweis erhalten | Parkausweis
ENDE | Sachbearbeitung Verkehr | Antrag abgeschlossen
ENDE | Anwohner | Parkberechtigung erhalten
```

## 2. Ausgeben

**Mit der Funktion `ko_modell_anzeigen`:** Rufe sie mit der vollständigen Schrittliste auf. Diagramm und BPMN-Datei erscheinen dann im Chat.

**Ohne diese Funktion:** Gib die Schrittliste als einen Codeblock aus und dazu diese Anleitung:

1. `ko_werkzeug.html` im Browser öffnen. Die Datei liegt im Skill-Paket im Ordner `assets` und lässt sich immer wieder verwenden.
2. Die Schrittliste einfügen und auf "Diagramm zeichnen" klicken.
3. Auf "BPMN-Datei speichern" klicken.

Die Schrittliste genügt als Ergebnis. Baue das Werkzeug nicht in Canvas, HTML oder Code nach: Ein Nachbau erzeugt keine gültige BPMN-Datei. Auch Mermaid, eigene Skripte und handgeschriebenes BPMN-XML sind auf diesem Weg nicht nötig.

Ergänze in beiden Fällen kurz:

- deine Annahmen
- den Import in ADONIS: **Datei → Importieren → BPMN 2.0 Import**
- den Rat, nach dem Import zu prüfen, ob die Beschreibungen der Aufgaben angekommen sind

Die Datei entsteht erst im Werkzeug. Sage deshalb nicht, sie sei schon erstellt oder geprüft.

## 3. Korrigieren und ändern

Meldet das Werkzeug einen Fehler, nennt es die Zeile der Schrittliste. Korrigiere sie und gib die vollständige Liste neu aus oder rufe die Funktion erneut auf. Bei Änderungswünschen gehst du genauso vor.
