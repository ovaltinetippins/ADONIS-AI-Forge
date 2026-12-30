# Skills für KI-Agenten

Skills nach dem offenen Format [Agent Skills](https://agentskills.io/specification), nutzbar mit Claude Code, Codex und Cursor.

| Skill | Zweck |
|---|---|
| [`adonis-bpmn-ko`](adonis-bpmn-ko/SKILL.md) | Verwaltungsprozesse beschreiben und als BPMN-Modell mit den Pools Kunde und Organisation für ADONIS erstellen. Entspricht dem Copilot-Agenten `ADONIS_BPMN_KO`. |

## Installation

Den Ordner `adonis-bpmn-ko` in das Skill-Verzeichnis des Werkzeugs kopieren, danach eine neue Sitzung starten.

| Werkzeug | Für alle Projekte | Nur für ein Projekt | Aufruf |
|---|---|---|---|
| Claude Code | `~/.claude/skills/` | `.claude/skills/` | `/adonis-bpmn-ko` |
| Codex | `~/.agents/skills/` | `.agents/skills/` | `$adonis-bpmn-ko` |
| Cursor | `~/.agents/skills/` | `.agents/skills/` | `/adonis-bpmn-ko` |

Windows (PowerShell), im Hauptordner dieses Repositorys:

```powershell
# Claude Code
New-Item -ItemType Directory -Force "$HOME\.claude\skills" | Out-Null
Copy-Item -Recurse -Force skills\adonis-bpmn-ko "$HOME\.claude\skills\"

# Codex und Cursor
New-Item -ItemType Directory -Force "$HOME\.agents\skills" | Out-Null
Copy-Item -Recurse -Force skills\adonis-bpmn-ko "$HOME\.agents\skills\"
```

macOS und Linux:

```bash
mkdir -p ~/.claude/skills && cp -R skills/adonis-bpmn-ko ~/.claude/skills/   # Claude Code
mkdir -p ~/.agents/skills && cp -R skills/adonis-bpmn-ko ~/.agents/skills/   # Codex und Cursor
```

## Verwendung

Der Agent wählt den Skill selbst, wenn die Aufgabe passt, zum Beispiel:

> Modelliere den Prozess „Hund zur Hundesteuer anmelden" als KO-Modell für ADONIS.

Das Modell entsteht unter `Create_BPMN/ADONIS_KO_[Prozessname].bpmn`, daneben eine gleichnamige `.html`-Seite mit dem Diagramm. In Chats ohne Dateizugriff wie TypingMind schreibt der Skill eine kurze Schrittliste und eine HTML-Seite, die daraus Diagramm und BPMN-Datei erzeugt. Erscheint die Seite dort nicht, [chat_seite.html](adonis-bpmn-ko/assets/chat_seite.html) im Browser öffnen und die Schrittliste einfügen. Das mitgelieferte Prüfskript braucht Python ab 3.8, aber keine Zusatzpakete.
