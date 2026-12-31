# Vom Steckbrief zum BPMN-Modell

Nur lesen, wenn aus einem Steckbrief ein Modell entstehen soll. Diese Zuordnung gehört nicht in den Steckbrief.

## Welcher Skill

| Gewünscht | Skill |
| :--- | :--- |
| Kunde und Organisation, nur der Regelfall | `bpmn-adonis-ko` |
| Kunde und Organisation mit Entscheidungen, Fristen und mehreren Ergebnissen | `bpmn-adonis-ko-pro` |
| Modell mit eigener IT-Darstellung | noch kein Skill vorhanden, außer der Nutzer hat einen installiert |

Beschreibe den Prozess nicht neu, sondern übernimm ihn aus dem Steckbrief. Sind blockierende Fragen offen, sage vorher, dass das Modell auf den Arbeitsannahmen aus Kapitel 9 beruht. Fragen mit "blockierend für Workflow" halten ein Modell nicht auf, nenne sie aber als Hinweis.

## Zuordnung

| Steckbrief | BPMN |
| :--- | :--- |
| Seiten Kunde und Organisation, bei Modellen mit IT auch IT | Pools |
| Rollen (3.1) mit Schritten in 7.2, bei IT die Systeme (3.3) | Lanes. Rollen ohne Schritte bekommen keine Lane |
| Start, Zwischenereignis, Ende (7.1, 7.5, 7.7) | Ereignisse. "an S01" ist ein angeheftetes Ereignis |
| Schritte (7.2) mit Beschreibung (7.3) | Aufgaben mit Typ und Dokumentation |
| "Weiter mit" und Ausgänge | Sequenzflüsse |
| Verzweigungen (7.4) | Gateways. Laufen Wege ohne Eintrag zusammen, dort ein XOR-Gateway setzen |
| Nachrichten (7.6) | Nachrichtenflüsse |
| Input und Output (7.2) | Datenobjekte, soweit sie den Ablauf verständlicher machen |
| Kontrollen und Freigaben (6.6) | Schon als Schritte in 7.2 enthalten. Im Modell nie weglassen, in der Dokumentation der Aufgabe als Kontrolle oder Freigabe nennen |
| Verantwortung, Zugriff und Datenschutz (6.1 bis 6.5) | Nicht zeichnen. Verantwortliche Rolle und besonders sensible Daten in der Dokumentation der Aufgabe nennen, falls hilfreich |
| Systemzugriffe (8.1) und Schnittstellen (8.2) | Datenspeicher, bei Modellen mit IT auch Übergaben zwischen den Lanes der Systeme |

## Modell nur mit Kunde und Organisation

- Die Schritte eines Systems werden Service-Aufgaben in der Lane seiner zugeordneten Rolle (3.3). Auch Schritte vom Typ Senden werden Service-Aufgaben, wenn sie nur an die Organisation übergeben.
- Start und Ende der Seite IT entfallen, ebenso Nachrichten zwischen IT und Organisation. Die Schritte liegen dann im Ablauf der Organisation, dort, wo die Nachricht ankam.
- Nachrichten zwischen Kunde und IT verbinden Kunde und Organisation direkt. Kommt so die erste Nachricht des Kunden an, beginnt dort die Organisation.
- **Nur Regelfall:** An jeder Verzweigung dem Standardausgang folgen, bis zum Ende der Art "Erfolg". Ausnahmen aus 7.5 und Verzweigungen weglassen.
- **Mit Verzweigungen:** Ein Ereignis der Art Zeit an einem Schritt vom Typ Empfangen bedeutet: warten, bis die Nachricht kommt oder die Frist abläuft.
