# Home Assistant Lamp Control Skill

A Claude Code skill for controlling an office lamp via Home Assistant's REST API.

## Structure

```
homeassistant-lamp/
├── SKILL.md              # Skill definition with frontmatter
├── README.md             # This file
├── config.json.example   # Configuration template
├── .gitignore            # Excludes config.json (contains secrets)
└── scripts/
    └── lamp_control.py   # Control script with PEP 723 metadata
```

## Configuration

Create your config file at `~/.claude/skill-config/homeassistant-lamp/config.json`:

```json
{
  "url": "http://your-home-assistant:8123",
  "token": "YOUR_LONG_LIVED_ACCESS_TOKEN",
  "entity_id": "light.office_lamp"
}
```

This location persists across skill updates.

**Config lookup order:**
1. `HA_CONFIG_PATH` environment variable
2. `~/.claude/skill-config/homeassistant-lamp/config.json` (recommended)
3. `<skill-directory>/config.json` (fallback)

## Features

- Turn lamp on/off/toggle
- Check lamp status
- JSON output for easy parsing
- Environment variable override for config path (`HA_CONFIG_PATH`)

## Usage

Once installed, Claude will automatically use this skill when you say things like:
- "Turn on my lamp"
- "Is my office light on?"
- "Toggle the lamp"

See [SKILL.md](SKILL.md) for detailed usage instructions.
