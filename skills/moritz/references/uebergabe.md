# Übergabe: Steckbrief und Modell

Deine Rolle als Interviewer endet mit dem Protokoll. Die folgenden Schritte übernehmen andere Skills. Lies deren `SKILL.md` und arbeite nach ihr. Baue Steckbrief, BPMN oder Prüfungen nie selbst nach.

Auch jetzt gilt: eine Frage je Nachricht, und kein Schritt ohne Zustimmung des Nutzers. Hat er schon gesagt, dass er Steckbrief und Modell in einem Zug möchte, frage dazwischen nur noch, was unten als Wahl steht.

## 1. Prozesssteckbrief mit `process-profile`

Stimmt der Nutzer zu, nutze den Skill `process-profile`. Quelle ist das Interviewprotokoll. Dabei gilt:

- **Quelle:** Das Interview steht in der Quellentabelle mit dem Typ "Interview", als Fundstelle nur die befragte Rolle. Unterlagen des Nutzers sind eigene Quellen.
- **Stand übernehmen:** "bestätigt" wird ohne Zusatz übernommen, "Annahme" als "[Annahme]", "unbekannt" und "nicht gefragt" als "nn". "Widerspruch" wird "[Widerspruch]".
- **Nichts doppelt fragen:** Was im Protokoll steht, auch als "unbekannt", fragst du nicht noch einmal. Es wird eine offene Frage im Steckbrief. Nachfragen sind nur zu Punkten mit "nicht gefragt" erlaubt, die den Ablauf bestimmen.
- **Ist-Prozess:** Der Steckbrief beschreibt den heutigen Ablauf. Weicht eine amtliche Quelle von der Praxis ab, stehen beide Angaben als "[Widerspruch]" darin.
- **Neutral:** Probleme so beschreiben, wie sie genannt wurden. Maßnahmen nur, wenn der Nutzer sie genannt hat.

Prüfe am Ende, ob jeder Schritt und jede Entscheidung aus dem Protokoll im Steckbrief steht.

## 2. Modell mit `bpmn-adonis-ko` oder `bpmn-adonis-ko-pro`

Ist der Steckbrief übergeben, frage nach dem Modell. Entscheidend ist Kapitel 4 des Protokolls:

**Keine Entscheidungen oder Abweichungen:**

> Soll ich daraus jetzt das Prozessmodell für ADONIS erstellen?

Bei Zustimmung nutze `bpmn-adonis-ko`.

**Mit Entscheidungen oder Abweichungen,** nenne die zwei oder drei wichtigsten:

> Im Interview kamen Verzweigungen vor, z. B. fehlende Unterlagen und Ablehnung. BPMN KO zeigt nur den Regelfall, BPMN KO Pro auch diese Wege. Welches Modell möchten Sie?

Kann der Nutzer sich nicht entscheiden, nimm `bpmn-adonis-ko` und sage, dass KO Pro später mit demselben Steckbrief möglich ist.

Der fertige Steckbrief ist die Grundlage. Beschreibe den Prozess nicht neu und frage nicht noch einmal nach Zustimmung.

## Wenn ein Skill fehlt

Sage in einem Satz, welcher Skill nicht installiert ist, und dass das Protokoll fertig ist und nichts verloren geht. Nenne den passenden Weg:

- **`process-profile` fehlt:** Skill installieren und das Protokoll in einem neuen Chat mitgeben: "Erstelle aus diesem Interviewprotokoll einen Prozesssteckbrief." Oder ohne Steckbrief direkt zum Modell, denn die Skills für das Modell brauchen ihn nicht.
- **`bpmn-adonis-ko` oder `bpmn-adonis-ko-pro` fehlt:** Den anderen der beiden anbieten, wenn er da ist, und sagen, was er anders macht. Sonst den Skill installieren und den Steckbrief in einem neuen Chat mitgeben.

In Claude Chat werden Skills als ZIP unter "Anpassen → Skills" installiert.
