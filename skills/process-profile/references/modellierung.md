# Vom Steckbrief zum BPMN-Modell

Nur lesen, wenn aus einem Steckbrief ein Modell entstehen soll. Diese Zuordnung gehört nicht in den Steckbrief.

## Welcher Skill

| Gewünscht | Skill |
| :--- | :--- |
| Kunde und Organisation, nur der Regelfall | `bpmn-adonis-ko` |
| Kunde und Organisation mit Entscheidungen, Fristen und mehreren Ergebnissen | `bpmn-adonis-ko-pro` |
| Kunde, IT und Organisation, nur der Regelfall | `bpmn-adonis-koi` |
| Kunde, IT und Organisation mit Verzweigungen | noch kein Skill. Zur Wahl stellen: `bpmn-adonis-koi` für die IT im Regelfall oder `bpmn-adonis-ko-pro` für die Verzweigungen ohne eigene IT |

Bringt der gewählte Skill eigene Regeln für Steckbriefe mit, z. B. in `references/steckbrief.md`, gelten diese vor den Regeln hier. `bpmn-adonis-koi` passt nur, wenn in 7.2 mindestens ein System einen Schritt selbst ausführt.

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

## Modell mit Kunde, IT und Organisation

- Jedes System, das in 7.2 Schritte ausführt, bekommt eine Lane im Pool IT. Schritte, die ein Mensch in einem System erledigt, bleiben bei ihm.
- Alle Nachrichten aus 7.6 bleiben, auch die zwischen IT und den anderen Seiten.
- Automatische Übergaben zwischen Systemen (8.2) sind Wechsel zwischen ihren Lanes. Eine manuelle Übertragung ist ein Schritt der Person, die überträgt.
- Mit `bpmn-adonis-koi` nur der Regelfall, wie oben beschrieben. Nenne danach, welche Verzweigungen und Ausnahmen das Modell nicht zeigt.
