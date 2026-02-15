# Workflow Slash Commands Design

*2026-02-15*

## Overview

Add two slash commands to the marketplace as a new `workflow` plugin:
- `/commit` — create a showboat devnote, update docs, commit (no push)
- `/release` — version bump, changelog, showboat devnote, tag, optional `make release` or `gh release`

## Plugin Structure

```
plugins/workflow/
├── commands/
│   ├── commit.md
│   └── release.md
```

No hooks, skills, or agents needed — just commands.

---

## `/commit` Command

### Flow

1. Gather context via inline bash:
   - `git status`, `git diff HEAD`, `git branch --show-current`, `git log --oneline -10`
2. Analyze changes and determine a short slug for the devnote filename
3. Create devnote with showboat:
   - `showboat init devnotes/<slug>.md "<title>"`
   - `showboat note` to describe what was built
   - `showboat exec` to capture key evidence (test output, build output, etc.)
4. Check if README or user-facing docs need updating based on the diff — update if so
5. Stage all relevant files, write a commit message, commit
6. Do NOT push — user pushes when ready

### Arguments

- `$ARGUMENTS` — optional description hint (e.g., `/commit added workflow commands`)

### Allowed Tools

```yaml
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
  - Edit
  - Write
```

---

## `/release` Command

### Flow

1. Gather context via inline bash:
   - `git tag --sort=-v:refname | head -5` (recent tags)
   - `git log $(git describe --tags --abbrev=0)..HEAD --oneline` (commits since last tag)
   - `git branch --show-current`
2. Auto-detect release method:
   - Check for `Makefile` with a `release` target, or `.goreleaser.yml`
   - If detected: ask user whether to run `make release` or do simple release
   - If not detected: proceed with simple release
3. Determine version:
   - From `$ARGUMENTS` if provided (e.g., `/release v1.2.0` or `/release patch`)
   - Otherwise infer semver bump from commit history
4. Generate changelog from commits since last tag
5. Create devnote with showboat:
   - `showboat init devnotes/release-<version>.md "Release <version>"`
   - Document what's in the release
6. Update CHANGELOG.md if one exists
7. Commit changelog/docs changes
8. Either:
   - **Simple path**: `git tag <version>` — user pushes tag and creates GH release manually, or confirm to run `gh release create`
   - **Goreleaser path**: run `make release` (handles tagging, signing, GH release)
9. Do NOT auto-push — ask before any remote operations

### Arguments

- `$ARGUMENTS` — version string or semver keyword (`patch`, `minor`, `major`)

### Allowed Tools

```yaml
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
  - Edit
  - Write
```

---

## Implementation Steps

1. Create `plugins/workflow/` directory
2. Write `commands/commit.md`
3. Write `commands/release.md`
4. Update marketplace registration if needed
5. Test both commands
