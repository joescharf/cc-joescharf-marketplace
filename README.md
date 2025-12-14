# joescharf-marketplace

Personal Claude Code marketplace with custom hooks, skills, and plugins.

## Structure

```
cc-joescharf-marketplace/
├── .claude-plugin/
│   └── marketplace.json    # Marketplace configuration
├── plugins/                # Plugin directories
│   └── <plugin-name>/
│       ├── .claude-plugin/
│       │   └── plugin.json
│       ├── commands/       # Slash commands
│       ├── agents/         # Custom agents
│       ├── skills/         # Skills
│       └── hooks/          # Hooks
└── README.md
```

## Adding a New Plugin

1. Create a directory under `plugins/` with your plugin name
2. Add a `.claude-plugin/plugin.json` inside it
3. Add entry to `.claude-plugin/marketplace.json` in the `plugins` array

Example plugin.json:
```json
{
  "name": "my-plugin",
  "version": "1.0.0",
  "description": "Description of what the plugin does"
}
```

Example marketplace entry:
```json
{
  "name": "my-plugin",
  "source": "./plugins/my-plugin",
  "description": "Description of what the plugin does",
  "version": "1.0.0"
}
```

## Installation

```bash
# Add marketplace to Claude Code
/plugin marketplace add /Users/joescharf/app/cc/cc-joescharf-marketplace

# Install a plugin from this marketplace
/plugin install <plugin-name>@joescharf-marketplace
```

## Marketplace Commands

```bash
# List all marketplaces
/plugin marketplace list

# Refresh marketplace
/plugin marketplace refresh joescharf-marketplace

# Remove marketplace
/plugin marketplace remove joescharf-marketplace
```
