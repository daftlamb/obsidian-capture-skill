# Obsidian Capture Skill

A small Codex skill for saving AI conversation summaries, decisions, research notes, and project logs into an Obsidian vault.

It writes plain Markdown files with YAML frontmatter. No network calls, no third-party Python packages, and no Obsidian plugin requirement.

## Install

Clone this repository, then run:

```bash
./install.sh
```

The installer links the skill into:

- `~/.codex/skills/obsidian-capture`
- `~/.agents/skills/obsidian-capture`

Restart Codex or your agent environment after installing so the skill list refreshes.

## Configure

Copy the example config:

```bash
mkdir -p ~/.config/obsidian-capture
cp config.example.json ~/.config/obsidian-capture/config.json
```

Then edit the vault path:

```json
{
  "vault": "/Users/me/Obsidian/Main Vault",
  "folder": "Inbox/AI Notes",
  "daily_folder": "Daily",
  "default_tags": ["codex", "ai-log"],
  "source": "codex"
}
```

You can also skip config and set:

```bash
export OBSIDIAN_VAULT="/path/to/Obsidian Vault"
```

## Example Prompts

- "把这段对话总结到 Obsidian，标签放到 project/collage-it"
- "把今天这个 TestFlight 发布记录存到 Obsidian"
- "Save this conversation as an Obsidian note with action items"
- "Append a short summary of this chat to today's daily note"

## Manual Usage

```bash
python3 obsidian-capture/scripts/capture.py \
  --vault "/path/to/Obsidian Vault" \
  --folder "Inbox/AI Notes" \
  --title "Collage It release notes" \
  --tags "codex,project/collage-it,release" \
  --body "Markdown note body"
```

Daily note mode:

```bash
python3 obsidian-capture/scripts/capture.py \
  --mode daily \
  --vault "/path/to/Obsidian Vault" \
  --daily-folder "Daily" \
  --title "Conversation summary" \
  --tags "codex" \
  --body "Short entry"
```

## Privacy

This skill only writes local Markdown files into the vault path you provide. It does not upload, sync, or send content anywhere.
