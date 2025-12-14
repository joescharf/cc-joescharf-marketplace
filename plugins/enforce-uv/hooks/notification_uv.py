#!/usr/bin/env python3
# /// script
# requires-python = ">=3.8"
# dependencies = []
# ///
"""
Notification hook for UV-related reminders.

Injects a system message reminder when permission prompts mention Python-related commands.
This helps remind Claude to use UV commands in UV-managed projects.
"""

import json
import sys


def main():
    """Main hook function."""
    try:
        # Read input
        input_data = json.loads(sys.stdin.read())
        message = input_data.get('message', '')
        notification_type = input_data.get('notification_type', '')

        # Only act on permission prompts (when Claude is asking to run something)
        if notification_type != 'permission_prompt':
            print(json.dumps({}))
            return

        # Check for Python-related permission requests
        python_keywords = ['python', 'pip', 'install', 'package', 'dependency',
                          'pytest', 'ruff', 'mypy', 'black', 'flake8']
        if any(keyword in message.lower() for keyword in python_keywords):
            # Build reminder message
            reminder = "Reminder: This project uses UV. Use UV commands instead of direct pip/python."

            # Provide context-specific suggestions
            suggestions = []
            if 'install' in message.lower() or 'pip' in message.lower():
                suggestions.append("uv add <package> (not pip install)")
            if 'python' in message.lower():
                suggestions.append("uv run python (not python directly)")
            if any(tool in message.lower() for tool in ['pytest', 'ruff', 'mypy', 'black']):
                suggestions.append("uv run <tool> (not tool directly)")

            if suggestions:
                reminder += " " + "; ".join(suggestions) + "."

            # Output using proper schema with systemMessage
            output = {
                "systemMessage": reminder
            }
            print(json.dumps(output))
        else:
            # No reminder needed
            print(json.dumps({}))

    except Exception as e:
        # On error, just continue (don't block notifications)
        print(f"Notification hook error: {str(e)}", file=sys.stderr)
        print(json.dumps({}))


if __name__ == "__main__":
    main()