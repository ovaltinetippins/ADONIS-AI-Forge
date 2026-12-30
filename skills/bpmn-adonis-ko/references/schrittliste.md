# Schrittliste

Die Schrittliste beschreibt den ganzen Prozess in Kurzform. IDs, Koordinaten, Namespaces und Empfangsereignisse ergänzt das Werkzeug.

Eine Zeile je Element, streng in zeitlicher Reihenfolge über beide Pools hinweg. Felder mit ` | ` trennen.

| Zeile | Bedeutung |
|---|---|
| `PROZESS \| Name` | Name des Prozesses, erste Zeile |
| `KUNDE \| Lane` | Pool Kunde mit seiner Rolle |
| `ORGANISATION \| Lane \| Lane` | Pool Organisation, je Rolle eine Lane, die erste oben |
| `START \| Lane \| Ereignis` | Startereignis, nur einmal und beim Kunden |
| `AUFGABE \| Lane \| Name \| Beschreibung` | Task mit Pflichtbeschreibung: Bearbeitung und Ergebnis in 1 bis 3 Sätzen |
| `NACHRICHT \| Empfängerlane \| Ereignis \| Inhalt` | Nachricht an den anderen Pool, direkt nach der sendenden AUFGABE. Das Empfangsereignis entsteht automatisch, beim ersten Mal als Start der Organisation |
| `WECHSEL \| Neue Lane \| Ereignis` | Übergabe an eine andere Lane im selben Pool. Sendet die Aufgabe davor eine NACHRICHT, steht WECHSEL danach |
| `ENDE \| Lane \| Ereignis` | Endereignis des ganzen Pools, genau eines je Pool, nach dem letzten Schritt seiner letzten Lane |

Regeln:

- Lane-Namen überall genau gleich schreiben. Jeder Name kommt nur einmal vor.
- Aufgaben mit Substantiv und Verb benennen ("Antrag prüfen"), Ereignisse mit Objekt und Partizip Perfekt ("Antrag geprüft").
- Jeder Pool macht dort weiter, wo er zuletzt war. Nach einer NACHRICHT kann der sendende Pool weiterarbeiten oder enden.
- Nur eine AUFGABE sendet Nachrichten, höchstens drei. Antwortet ein Pool auf eine empfangene Nachricht, braucht er dafür zuerst eine eigene AUFGABE.
- ENDE steht nicht am Ende jeder Lane. Arbeitet im selben Pool danach noch eine andere Lane, steht dort immer WECHSEL. Beispiel: Nach der Sachbearbeitung zahlt die Zahlstelle aus, also `WECHSEL | Zahlstelle | Zahlung veranlasst` und erst nach der letzten Aufgabe der Zahlstelle `ENDE | Zahlstelle | Wohngeld ausgezahlt`.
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
