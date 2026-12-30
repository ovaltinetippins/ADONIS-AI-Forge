# Dokumentation je Task

Jeder Task trägt seine fachliche Beschreibung im BPMN-Standardelement `documentation`. In ADONIS ist dafür das Feld **Documentation - Element documentation** vorgesehen.

## Regeln

- `documentation` ist das erste direkte Kind des Tasks, vor `extensionElements`, `incoming` und `outgoing`. Nicht am Prozess oder an der Collaboration ablegen.
- Inhalt: Zweck, Bearbeitung und Ergebnis, dazu bekannte Eingaben, Systeme, Fristen oder Vorgaben. Den Text aus der Prozessbeschreibung übernehmen.
- Nicht nur den Tasknamen wiederholen. Der Name bleibt kurz, die Einzelheiten stehen in der Dokumentation.
- Keine unbelegten Details und keine Platzhalter im fertigen Modell.
- Klartext mit `textFormat="text/plain"`. XML-Sonderzeichen maskieren: `&` als `&amp;`, `<` als `&lt;`.
- Beim Bearbeiten bestehender Modelle vorhandene Dokumentation erhalten und nur für neue oder fachlich geänderte Tasks anpassen.
- Keine ADONIS-eigenen Erweiterungen für die Dokumentation erfinden.

## Beispiel

```xml
<task name="Antrag prüfen" id="_[UUID]" isForCompensation="false">
  <documentation textFormat="text/plain">Die Sachbearbeitung prüft den eingegangenen Antrag und die beigefügten Nachweise auf Vollständigkeit. Ergebnis ist der geprüfte Antrag.</documentation>
  <incoming>_[UUID]</incoming>
  <outgoing>_[UUID]</outgoing>
</task>
```

## Offener Punkt

Ob ADONIS `documentation` beim Import genau diesem Feld zuordnet, ist nicht bestätigt. So lässt es sich klären: in ADONIS einen eindeutigen Testtext in das Feld schreiben, das Modell exportieren und im XML nachsehen, wo der Text steht. Danach denselben Text importieren und die Anzeige kontrollieren.
