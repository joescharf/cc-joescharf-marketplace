#!/usr/bin/env python3
# /// script
# requires-python = ">=3.8"
# dependencies = []
# ///
"""
Post-tool use hook for Claude Code to provide UV guidance after command execution.

This hook runs AFTER a command has executed. It can:
1. Add context to help Claude learn from non-UV command usage
2. Detect pip/python commands that succeeded and remind about UV alternatives

Note: PostToolUse cannot prevent execution (tool already ran), but can provide
feedback that influences future Claude behavior in the conversation.
"""

import json
import os
import re
import sys
from pathlib import Path


def check_uv_project() -> bool:
    """Check if we're in a UV-managed Python project."""
    project_root = Path.cwd()
    has_pyproject = (project_root / "pyproject.toml").exists()
    has_uv = os.system("which uv > /dev/null 2>&1") == 0
    return has_pyproject and has_uv


def is_non_uv_python_command(command: str) -> bool:
    """Check if command used Python/pip directly instead of UV."""
    if command.strip().startswith("uv"):
        return False

    python_patterns = [
        r"^python3?\s+",
        r"^pip3?\s+",
        r"^(pytest|ruff|mypy|black|flake8|isort)\s+",
    ]
    return any(re.search(pattern, command) for pattern in python_patterns)


def suggest_uv_alternative(command: str) -> str:
    """Suggest the UV alternative for a command."""
    if re.match(r"^python3?\s+", command):
        return re.sub(r"^python3?\s+", "uv run python ", command)
    elif re.match(r"^pip3?\s+install\s+", command):
        return re.sub(r"^pip3?\s+install\s+", "uv add ", command)
    elif re.match(r"^pip3?\s+", command):
        return re.sub(r"^pip3?\s+", "uv pip ", command)
    elif re.match(r"^(pytest|ruff|mypy|black|flake8|isort)", command):
        return f"uv run {command}"
    return command


def main():
    """Main hook function."""
    try:
        # Read input from Claude Code
        input_data = json.loads(sys.stdin.read())

        # Only process Bash/Run commands
        tool_name = input_data.get("tool_name", "")
        if tool_name not in ["Bash", "Run"]:
            print(json.dumps({}))
            return

        # Get the command and response
        tool_input = input_data.get("tool_input", {})
        command = tool_input.get("command", "")
        tool_response = input_data.get("tool_response", {})

        if not command:
            print(json.dumps({}))
            return

        # Only provide feedback in UV projects
        if not check_uv_project():
            print(json.dumps({}))
            return

        # Check if a non-UV Python command was used
        if is_non_uv_python_command(command):
            suggestion = suggest_uv_alternative(command)
            context = (
                f"Note: Direct python/pip was used instead of UV. "
                f"For future commands, prefer: {suggestion}"
            )

            # Use additionalContext to inform Claude
            output = {
                "hookSpecificOutput": {
                    "hookEventName": "PostToolUse",
                    "additionalContext": context
                }
            }
            print(json.dumps(output))
        else:
            print(json.dumps({}))

    except Exception as e:
        # On error, just continue
        print(f"PostToolUse hook error: {str(e)}", file=sys.stderr)
        print(json.dumps({}))


if __name__ == "__main__":
    main()
