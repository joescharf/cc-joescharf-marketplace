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

## Installation

1. Copy this skill directory to `~/.claude/skills/homeassistant-lamp/`
2. Copy `config.json.example` to `config.json`
3. Edit `config.json` with your Home Assistant URL and token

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
