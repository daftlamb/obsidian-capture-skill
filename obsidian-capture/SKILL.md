---
name: obsidian-capture
description: Save AI conversations, summaries, decisions, meeting notes, research notes, or task logs into an Obsidian vault as Markdown notes with YAML frontmatter and tags. Use when the user asks to record, capture, archive, summarize, append, or save content to Obsidian, a vault, a daily note, or a tagged knowledge base.
---

# Obsidian Capture

Use this skill when the user wants conversation content saved into Obsidian. Prefer a clean summary over a raw transcript unless the user explicitly asks for verbatim logs.

## Workflow

1. Decide the note shape:
   - **Project log**: implementation notes, decisions, bugs fixed, release summaries.
   - **Knowledge note**: reusable explanation, research synthesis, how-to.
   - **Daily note entry**: short running log or journal-style capture.
2. Find the vault path:
   - Use `--vault` if the user provides one.
   - Otherwise use `$OBSIDIAN_VAULT`.
   - Otherwise use `~/.config/obsidian-capture/config.json`.
   - If none are available, ask for the vault path before writing.
3. Draft a concise Markdown body with:
   - a short context paragraph,
   - decisions or takeaways,
   - next actions when useful,
   - links or file paths if they matter.
4. Run `scripts/capture.py` from this skill directory to write the note.
5. Report the saved path to the user.

## Command

Create a new note:

```bash
python3 scripts/capture.py \
  --vault "/path/to/Obsidian Vault" \
  --folder "Inbox/AI Notes" \
  --title "Collage It release notes" \
  --tags "codex,collage-it,release" \
  --body "Markdown note body here"
```

Append to today's daily note:

```bash
python3 scripts/capture.py \
  --mode daily \
  --vault "/path/to/Obsidian Vault" \
  --daily-folder "Daily" \
  --title "Conversation summary" \
  --tags "codex" \
  --body "Markdown entry body here"
```

## Config

Optional config file: `~/.config/obsidian-capture/config.json`

```json
{
  "vault": "/Users/me/Obsidian/Main Vault",
  "folder": "Inbox/AI Notes",
  "daily_folder": "Daily",
  "default_tags": ["codex", "ai-log"],
  "source": "codex"
}
```

Command line flags override config values. Tags from `--tags` are merged with `default_tags`.

## Writing Guidelines

- Use Obsidian-friendly Markdown: headings, bullets, task checkboxes, and wikilinks when natural.
- Keep tags specific and stable, such as `codex`, `project/collage-it`, `decision`, `release`.
- Do not include secrets, API keys, private credentials, or unnecessary personal data.
- If saving a summary of the current chat, make it useful when read weeks later.
- For exact examples and output formats, read `references/formats.md` only when needed.
