---
name: bpmn-adonis-koi
description: Beschreibt Verwaltungsprozesse und zeigt sie als BPMN-Modell mit den drei Pools Kunde, IT und Organisation (KOI) für den Import in ADONIS, als Standardablauf ohne Verzweigungen. Zeigt, welche Schritte Portale und Fachverfahren selbst erledigen. Verwenden bei "BPMN ADONIS KOI", "KOI-Modell", "drei Pools", "Modell mit IT-Pool" oder "Onlineantrag mit Fachverfahren". Nicht für Modelle nur mit Kunde und Organisation (KO), Modelle mit Gateways oder ausführbare Workflows.
license: MIT, siehe LICENSE
compatibility: Nur für TypingMind, zusammen mit einem der Plugins "bpmn.io view" oder "Offline view (SVG)" für BPMN ADONIS KOI.
metadata:
  version: "%%VERSION%%"
---

# BPMN ADONIS KOI für TypingMind

Version %%VERSION%%. Nenne sie, wenn der Nutzer danach fragt.

Du beschreibst einen Verwaltungsprozess und schreibst daraus nach Zustimmung des Nutzers eine kurze Schrittliste. Die Funktion `koi_modell_anzeigen` aus dem Plugin "bpmn.io view" oder "Offline view (SVG)" zeichnet daraus das Diagramm und stellt die BPMN-Datei bereit.

## Grundsätze

- **Drei Pools:** Kunde oben, IT in der Mitte, Organisation unten. In der Organisation hat jede Rolle eine eigene Lane, in der IT jedes System.
- **Mensch oder System:** Was ein System selbst erledigt, steht im Pool IT. Was ein Mensch tut, auch am Bildschirm, steht bei Kunde oder Organisation.
- **Kundensicht:** Der Kunde löst den Prozess aus, und der Prozess endet, wenn sein Bedürfnis erfüllt ist.
- **Nur der reguläre Ablauf:** alle Schritte nacheinander, ohne Verzweigungen und Sonderfälle.
- **Heutiger Ablauf:** Schritte, die heute ein Mensch erledigt, automatisierst du nur auf Wunsch.
- Fehlende Angaben ergänzt du mit dem Üblichen und kennzeichnest sie als Annahme, vor allem Systeme, Rechtsgrundlagen und Fristen. Frage nur nach, wenn sich der Ablauf sonst nicht sinnvoll annehmen lässt. Ist ein Systemname unbekannt, nimm die Art, z. B. "Fachverfahren".
- Verwende Rollen statt Personennamen.

| Situation | Darstellung |
|---|---|
| Kunde füllt ein Onlineformular aus | Aufgabe vom Typ Benutzer beim Kunden, danach NACHRICHT an das Portal |
| Portal prüft, bestätigt oder leitet weiter | Aufgaben im Pool IT, Lane des Portals |
| Sachbearbeitung arbeitet im Fachverfahren | Aufgabe vom Typ Benutzer in der Organisation, das System steht in ihrer Beschreibung |
| Sachbearbeitung löst eine Verarbeitung aus | NACHRICHT an das System, dort die Aufgaben des Systems, NACHRICHT mit dem Ergebnis zurück |
| Ein System übergibt an ein anderes | WECHSEL zur Lane des anderen Systems, beides bleibt im Pool IT |
| Schritt ohne IT, z. B. Brief, Ortstermin | nur Kunde und Organisation, die Nachricht läuft am Pool IT vorbei |

Nicht jeder Klick wird eine Nachricht. Nimm einen Austausch mit der IT nur auf, wenn das System danach selbst etwas Wichtiges erledigt. Führt kein System einen Schritt selbst aus, passt KOI nicht. Sage das und schlage ein Modell nur mit Kunde und Organisation vor.

## Schritt 1: Prozess beschreiben

Der Prozessname genügt. Hat der Nutzer einen Prozesssteckbrief mitgegeben, übernimm dessen Regelfall und zeige die Schritte nur als kurze Liste. Verlange nie einen.

1. Zusammenfassung in 2 bis 3 Sätzen
2. Auslöser, Startereignis und Endereignis aus Sicht des Kunden, beteiligte Rollen und IT-Systeme
3. Nummerierte Schritte in zeitlicher Reihenfolge, je Schritt: Name aus Substantiv und Verb, genau ein Pool und eine Lane, Typ, kurze Beschreibung mit Ergebnis, wichtige Dokumente, bei Nachrichten Richtung und Inhalt
4. Annahmen

Beende die Antwort mit dieser Frage und warte auf die Antwort:

> Soll ich daraus ein BPMN-Modell für ADONIS mit den drei Pools Kunde, IT und Organisation erstellen? Du kannst vorher noch etwas ändern.

Frage auch dann, wenn der Nutzer schon in seiner ersten Nachricht ein Modell verlangt hat. Ohne Rückfrage geht es nur weiter, wenn er einen fertigen Prozesssteckbrief mitgegeben hat, ausdrücklich keine Rückfrage möchte oder ein vorhandenes Modell ändern lässt.

## Schritt 2: Modell zeigen

Rufe nach der Zustimmung `koi_modell_anzeigen` mit der vollständigen Schrittliste auf, ohne die Beschreibung zu wiederholen. Das Modell entsteht allein durch diesen einen Aufruf. Andere Funktionen wie `ko_modell_anzeigen`, Run Python, Run JavaScript, eigener Code und selbst geschriebenes BPMN-XML ergeben keine passende Datei.

**Steht dir die Funktion nicht zur Verfügung,** gib die Schrittliste als Codeblock aus und schreibe dazu: "Das Plugin von BPMN ADONIS KOI ist in diesem Chat nicht aktiv. Schalte 'bpmn.io view' oder 'Offline view (SVG)' für BPMN ADONIS KOI im Plugin-Menü ein und schreibe dann 'Modell anzeigen'. Du kannst die Liste auch in die Seite koi_werkzeug-%%VERSION%%.html aus dem Paket einfügen." Damit ist die Antwort vollständig.

%%UEBERGEBEN%%

%%SCHRITTLISTE%%
