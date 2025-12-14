#!/usr/bin/env bun

interface HookEvent {
  tool_name: string;
  tool_input: {
    command?: string;
    [key: string]: unknown;
  };
  session_id?: string;
  transcript_path?: string;
}

// Commands that map directly to bun (same subcommand)
const DIRECT_MAPPINGS = new Set([
  "init",
  "install",
  "add",
  "remove",
  "run",
  "test",
  "start",
  "build",
  "update",
  "outdated",
  "link",
  "unlink",
  "publish",
  "create",
]);

// Special command mappings (npm/pnpm/yarn -> bun equivalent)
const SPECIAL_MAPPINGS: Record<string, string> = {
  // Common aliases
  i: "install",
  rm: "remove",
  uninstall: "remove",
  exec: "x",
  ci: "install --frozen-lockfile",
  ls: "pm ls",
  list: "pm ls",
  // npm specific
  pack: "x npm pack",
  "cache clean": "pm cache rm",
  audit: "x npm audit",
  fund: "x npm fund",
  doctor: "x npm doctor",
  view: "x npm view",
  info: "x npm info",
  search: "x npm search",
  // pnpm specific
  dlx: "x",
  "store prune": "pm cache rm",
  // yarn specific
  upgrade: "update",
  "global add": "add --global",
  "global remove": "remove --global",
};

// Package managers and their npx equivalents
const PACKAGE_MANAGERS = ["npm", "pnpm", "yarn"];
const NPX_EQUIVALENTS = ["npx", "pnpx"];
const ALL_MANAGERS = [...PACKAGE_MANAGERS, ...NPX_EQUIVALENTS];

/**
 * Strip leading environment variable assignments from a command
 * e.g., "NODE_ENV=production npm run build" -> "npm run build"
 */
function stripEnvVars(command: string): string {
  return command.replace(/^(\s*\w+=\S+\s+)+/, "").trim();
}

/**
 * Check if a command segment starts with a package manager
 * Returns the manager name if found, null otherwise
 */
function getPackageManager(segment: string): string | null {
  const cleaned = stripEnvVars(segment);
  const pattern = new RegExp(`^(${ALL_MANAGERS.join("|")})(?:\\s|$)`, "i");
  const match = cleaned.match(pattern);
  return match ? match[1].toLowerCase() : null;
}

/**
 * Split a command into segments by shell operators
 * Handles &&, ||, ;, and | (pipe)
 */
function splitCommandSegments(command: string): string[] {
  // Simple split - doesn't handle quoted strings perfectly but covers most cases
  return command.split(/\s*(?:&&|\|\||;|\|)\s*/).filter(Boolean);
}

/**
 * Find the first package manager usage in a command
 * Returns the segment and manager, or null if none found
 */
function findPackageManagerUsage(
  command: string
): { segment: string; manager: string } | null {
  const segments = splitCommandSegments(command);

  for (const segment of segments) {
    const manager = getPackageManager(segment);
    if (manager) {
      return { segment: stripEnvVars(segment), manager };
    }
  }

  return null;
}

/**
 * Generate the bun equivalent for a package manager command
 */
function getBunEquivalent(segment: string, manager: string): string {
  // Handle npx/pnpx - always map to bunx
  if (NPX_EQUIVALENTS.includes(manager)) {
    const args = segment.substring(manager.length).trim();
    return `bunx ${args}`.trim();
  }

  // Parse the command after the package manager
  const afterManager = segment.substring(manager.length).trim();
  const words = afterManager.split(/\s+/);
  const subcommand = words[0] || "";
  const args = words.slice(1).join(" ");

  // Check for multi-word commands first (e.g., "cache clean", "global add")
  const multiWordCommand = words.slice(0, 2).join(" ");
  if (SPECIAL_MAPPINGS[multiWordCommand]) {
    const remainingArgs = words.slice(2).join(" ");
    return `bun ${SPECIAL_MAPPINGS[multiWordCommand]} ${remainingArgs}`.trim();
  }

  // Check single word special mappings
  if (SPECIAL_MAPPINGS[subcommand]) {
    return `bun ${SPECIAL_MAPPINGS[subcommand]} ${args}`.trim();
  }

  // Direct mapping - just replace package manager with bun
  if (DIRECT_MAPPINGS.has(subcommand)) {
    return `bun ${afterManager}`;
  }

  // No subcommand - just the package manager alone
  if (!subcommand) {
    return "bun";
  }

  // Unknown command - fallback to generic replacement
  return `bun ${afterManager}`;
}

/**
 * Check if this is a command we should skip entirely
 */
function shouldSkipCommand(command: string): boolean {
  const trimmed = command.trim();

  // Skip git commands - we don't want to interfere with commit messages
  // that might contain "npm" or other package manager names
  if (trimmed.startsWith("git ")) {
    return true;
  }

  // Skip grep/rg/ag searches that might search for "npm" as a string
  if (/^(grep|rg|ag|ack)\s/.test(trimmed)) {
    return true;
  }

  // Skip echo/printf commands that might mention package managers
  if (/^(echo|printf)\s/.test(trimmed)) {
    return true;
  }

  // Skip cat/head/tail/less/more reading files
  if (/^(cat|head|tail|less|more)\s/.test(trimmed)) {
    return true;
  }

  return false;
}

/**
 * PreToolUse hook that enforces bun usage over npm/pnpm/yarn
 */
function preToolUse(event: HookEvent): void {
  // Only check Bash tool calls
  if (event.tool_name !== "Bash") {
    return;
  }

  const command = event.tool_input?.command || "";

  // Skip commands we shouldn't interfere with
  if (shouldSkipCommand(command)) {
    return;
  }

  // Find any package manager usage in the command
  const usage = findPackageManagerUsage(command);

  if (usage) {
    const { segment, manager } = usage;
    const bunEquivalent = getBunEquivalent(segment, manager);

    // Provide clear feedback to Claude
    console.error(`❌ Blocked: "${manager}" is not allowed in this project.`);
    console.error(`✅ Use bun instead: ${bunEquivalent}`);

    // If the original command had multiple segments, note that
    const segments = splitCommandSegments(command);
    if (segments.length > 1) {
      console.error(
        `ℹ️  Note: The command had multiple parts. Replace "${segment}" with "${bunEquivalent}" in your full command.`
      );
    }

    // Exit code 2 = error with feedback to Claude for substitution
    process.exit(2);
  }
}

// Main execution - read from stdin
let input = "";

process.stdin.on("data", (chunk) => {
  input += chunk;
});

process.stdin.on("end", () => {
  try {
    const eventData: HookEvent = JSON.parse(input);
    preToolUse(eventData);
  } catch (error) {
    console.error("Error parsing hook event data:", error);
    process.exit(1);
  }
});
