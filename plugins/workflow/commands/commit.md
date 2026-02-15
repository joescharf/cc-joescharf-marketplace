---
description: Create showboat devnote, update docs, and commit
argument-hint: "[description of what was built]"
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
  - Edit
  - Write
---

# Commit with Devnote

## Context

- Current branch: !`git branch --show-current`
- Git status: !`git status --short`
- Recent commits: !`git log --oneline -10`
- Staged and unstaged changes: !`git diff HEAD --stat`

## Instructions

You are creating a commit that documents the work done in this session. Follow these steps in order:

### 1. Understand the Changes

Review the full diff to understand what was built:

```
git diff HEAD
```

If there are untracked files, review those too. Build a clear picture of what changed and why.

User-provided description (if any): $ARGUMENTS

### 2. Create Devnote with Showboat

Generate a short kebab-case slug from the work done (e.g., `add-workflow-commands`, `fix-auth-bug`).

```bash
mkdir -p devnotes
showboat init "devnotes/<slug>.md" "<Short Title of What Was Built>"
```

Add a summary note describing the work:

```bash
showboat note "devnotes/<slug>.md" "<2-3 sentence summary of what was built and why>"
```

If there are meaningful outputs to capture (test results, build output, command demos), use `showboat exec` to record them:

```bash
showboat exec "devnotes/<slug>.md" bash "<command>"
```

Keep the devnote concise — focus on what was built, not every detail.

### 3. Update Documentation

Check if any user-facing documentation needs updating based on the changes:

- README.md — if new features, commands, or usage patterns were added
- Any other docs referenced by the project

Only update docs that are clearly affected by the changes. Do not make gratuitous edits.

### 4. Commit

Stage all relevant files (changed files, new devnote, any doc updates):

```bash
git add <specific files>
```

Write a clear commit message summarizing the changes. Follow the repo's existing commit message style (check recent commits above). Use conventional commits format if the repo uses it.

```bash
git commit -m "<message>"
```

### 5. Report

Tell the user:
- What was committed (summary)
- The devnote file path
- Any docs that were updated
- Remind them to push when ready: `git push`

**Important:**
- Do NOT push. The user will push when ready.
- Do NOT amend previous commits.
- If the commit fails due to pre-commit hooks, fix the issue and create a NEW commit.
