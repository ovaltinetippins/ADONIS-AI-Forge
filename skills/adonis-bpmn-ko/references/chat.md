# Chat-Weg: Modell ohne Dateizugriff erstellen

Du schreibst nur eine kurze Schrittliste. Die Seite [assets/chat_seite.html](../assets/chat_seite.html) erzeugt daraus im Browser des Nutzers die BPMN-Datei mit IDs, Koordinaten und Namespaces und zeichnet das Diagramm.

**Nicht tun:** kein eigenes Skript schreiben oder ausführen, kein BPMN-XML von Hand schreiben, kein Mermaid ausgeben. Behaupte nicht, du hättest eine Datei erstellt oder geprüft. Die Datei entsteht erst auf der Seite.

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

Antworte in dieser Reihenfolge:

1. **Schrittliste** als Codeblock. So hat der Nutzer das Ergebnis auch dann, wenn die Anzeige scheitert.
2. **Seite:** Lies `assets/chat_seite.html` und gib sie vollständig und Zeichen für Zeichen unverändert aus. Ersetze nur die Zeile `%%SCHRITTE%%` durch die Schrittliste. Nutze die Canvas- oder Artefaktansicht (in TypingMind das Plugin Interactive Canvas), sonst einen `html`-Codeblock. Nichts kürzen und nichts zusammenfassen.
3. **Hinweise** in wenigen Sätzen:
   - "BPMN-Datei speichern" lädt die Datei für ADONIS herunter. Klappt das nicht, "BPMN-Text anzeigen", den Text kopieren und mit der Endung `.bpmn` speichern.
   - Import in ADONIS: **Datei → Importieren → BPMN 2.0 Import**.
   - deine Annahmen
   - Der Nutzer sollte nach dem Import prüfen, ob die Beschreibungen der Aufgaben angekommen sind.

## 3. Wenn etwas nicht klappt

- **Die Seite meldet einen Fehler:** Die Meldung nennt die Zeile der Schrittliste. Korrigiere die Liste und gib nur sie neu aus. Der Nutzer fügt sie unten in die Seite ein und klickt auf "Diagramm zeichnen".
- **Die Seite erscheint nicht:** Der Nutzer speichert den HTML-Code als `.html`-Datei und öffnet sie im Browser. Oder er öffnet `chat_seite.html` aus dem Skill-Paket und fügt die Schrittliste dort ein.
- **Änderungswünsche:** ebenfalls nur die neue Schrittliste ausgeben.
