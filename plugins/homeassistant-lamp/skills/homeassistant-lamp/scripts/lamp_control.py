#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = []
# ///
"""Control Home Assistant office lamp via REST API."""

import argparse
import json
import os
import sys
import urllib.request
import urllib.error
from pathlib import Path


def load_config() -> dict:
    """Load configuration from config.json in skill directory."""
    # Allow override via environment variable
    env_path = os.environ.get("HA_CONFIG_PATH")
    if env_path:
        config_path = Path(env_path)
    else:
        config_path = Path(__file__).parent.parent / "config.json"

    if not config_path.exists():
        print(f"Error: Config file not found at {config_path}", file=sys.stderr)
        print("Create config.json with 'url' and 'token' fields.", file=sys.stderr)
        sys.exit(1)

    with open(config_path) as f:
        return json.load(f)


def call_service(action: str) -> dict:
    """Call Home Assistant service to control the lamp.

    Args:
        action: One of 'turn_on', 'turn_off', or 'toggle'

    Returns:
        Response from Home Assistant API
    """
    config = load_config()
    url = config["url"].rstrip("/")
    token = config["token"]
    entity_id = config.get("entity_id", "light.office_lamp")

    service_url = f"{url}/api/services/light/{action}"

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }

    data = json.dumps({"entity_id": entity_id}).encode("utf-8")

    request = urllib.request.Request(service_url, data=data, headers=headers, method="POST")

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))
            return {"success": True, "action": action, "entity_id": entity_id, "response": result}
    except urllib.error.HTTPError as e:
        return {"success": False, "error": f"HTTP {e.code}: {e.reason}"}
    except urllib.error.URLError as e:
        return {"success": False, "error": f"Connection failed: {e.reason}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def get_state() -> dict:
    """Get current state of the lamp."""
    config = load_config()
    url = config["url"].rstrip("/")
    token = config["token"]
    entity_id = config.get("entity_id", "light.office_lamp")

    state_url = f"{url}/api/states/{entity_id}"

    headers = {
        "Authorization": f"Bearer {token}",
    }

    request = urllib.request.Request(state_url, headers=headers, method="GET")

    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))
            return {
                "success": True,
                "entity_id": entity_id,
                "state": result.get("state"),
                "attributes": result.get("attributes", {}),
            }
    except urllib.error.HTTPError as e:
        return {"success": False, "error": f"HTTP {e.code}: {e.reason}"}
    except urllib.error.URLError as e:
        return {"success": False, "error": f"Connection failed: {e.reason}"}
    except Exception as e:
        return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="Control Home Assistant office lamp")
    parser.add_argument(
        "action",
        choices=["on", "off", "toggle", "status"],
        help="Action to perform: on, off, toggle, or status",
    )

    args = parser.parse_args()

    if args.action == "status":
        result = get_state()
    else:
        action_map = {"on": "turn_on", "off": "turn_off", "toggle": "toggle"}
        result = call_service(action_map[args.action])

    print(json.dumps(result, indent=2))
    sys.exit(0 if result.get("success") else 1)


if __name__ == "__main__":
    main()
