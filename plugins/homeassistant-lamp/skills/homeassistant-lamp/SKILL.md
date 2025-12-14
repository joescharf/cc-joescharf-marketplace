---
name: homeassistant-lamp
description: Control office lamp via Home Assistant. Use when the user asks to turn on, turn off, or toggle their office lamp, or check its status. Triggers on phrases like "turn on my lamp", "office light on/off", "toggle the lamp", or "is my lamp on".
allowed-tools:
  - Bash
  - Read
---

# Home Assistant Office Lamp Control

Control the office lamp through Home Assistant's REST API.

## Setup (First-Time Only)

Before first use, create `config.json` in this skill's directory by copying `config.json.example`:

```json
{
  "url": "http://your-home-assistant:8123",
  "token": "YOUR_LONG_LIVED_ACCESS_TOKEN_HERE",
  "entity_id": "light.office_lamp"
}
```

To create a Long-Lived Access Token:
1. Open Home Assistant -> Profile (bottom-left)
2. Scroll to "Long-Lived Access Tokens" -> Create Token
3. Copy the token into config.json

## Usage

Run the control script from this skill's directory:

```bash
# Navigate to skill directory first
cd ~/.claude/skills/homeassistant-lamp

# Turn lamp on
uv run scripts/lamp_control.py on

# Turn lamp off
uv run scripts/lamp_control.py off

# Toggle lamp state
uv run scripts/lamp_control.py toggle

# Check current status
uv run scripts/lamp_control.py status
```

Alternatively, use the full path:

```bash
uv run ~/.claude/skills/homeassistant-lamp/scripts/lamp_control.py on
```

## Response Handling

**Success response:**
```json
{"success": true, "action": "turn_on", "entity_id": "light.office_lamp", "response": [...]}
```

**Error response:**
```json
{"success": false, "error": "Connection failed: ..."}
```

If errors occur, verify:
1. Home Assistant is running at the configured URL
2. The token is valid and not expired
3. The entity_id exists in Home Assistant
