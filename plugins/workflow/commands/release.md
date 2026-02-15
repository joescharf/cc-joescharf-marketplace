---
description: Tag a release with changelog, showboat devnote, and optional goreleaser
argument-hint: "[version or patch|minor|major]"
allowed-tools:
  - Bash
  - Read
  - Glob
  - Grep
  - Edit
  - Write
  - AskUserQuestion
---

# Release

## Context

- Current branch: !`git branch --show-current`
- Git status: !`git status --short`
- Recent tags: !`git tag --sort=-v:refname | head -5`
- Commits since last tag: !`git log $(git describe --tags --abbrev=0 2>/dev/null || echo "HEAD~20")..HEAD --oneline 2>/dev/null || git log --oneline -20`

## Instructions

You are creating a release. Follow these steps in order:

### 1. Detect Release Method

Check if the project uses goreleaser or a Makefile release target:

```bash
# Check for goreleaser config
ls .goreleaser.yml .goreleaser.yaml 2>/dev/null

# Check for Makefile release target
grep -q '^release:' Makefile 2>/dev/null && echo "Makefile has release target"
```

If either is found, ask the user:

> "I detected [goreleaser config / Makefile release target]. Would you like to:
> 1. Run `make release` (handles tagging, signing, GitHub release)
> 2. Do a simple release (manual tag + gh release create)"

Store their choice for step 6.

### 2. Determine Version

User-provided version argument: $ARGUMENTS

If a version was provided:
- If it's a semver keyword (`patch`, `minor`, `major`), calculate the next version from the latest tag
- If it's an explicit version (e.g., `v1.2.0`), use it directly
- Ensure it has a `v` prefix (e.g., `v1.2.0` not `1.2.0`)

If no version was provided:
- Look at commits since the last tag
- Suggest a version bump based on conventional commits (breaking = major, feat = minor, fix = patch)
- Ask the user to confirm the version

### 3. Generate Changelog

Summarize commits since the last tag, grouped by type if conventional commits are used:

- **Features**: new functionality
- **Fixes**: bug fixes
- **Other**: chores, refactoring, docs, etc.

Keep entries concise — one line per commit.

### 4. Create Devnote with Showboat

```bash
mkdir -p devnotes
showboat init "devnotes/release-<version>.md" "Release <version>"
```

Add a note with the changelog summary:

```bash
showboat note "devnotes/release-<version>.md" "<changelog summary>"
```

### 5. Update Documentation

- If a `CHANGELOG.md` exists, prepend the new release section
- Update version references in README.md if applicable

### 6. Commit and Tag

Stage and commit all changes (changelog, devnote, doc updates):

```bash
git add <specific files>
git commit -m "chore: release <version>"
```

**If simple release path:**

```bash
git tag -a <version> -m "Release <version>"
```

Do NOT push yet. Tell the user:
- What version was tagged
- The devnote file path
- To push when ready: `git push && git push --tags`
- Optionally offer to create a GitHub release: `gh release create <version> --title "<version>" --notes "<changelog>"`

**If goreleaser/make release path:**

Tell the user:
- Changes have been committed
- To complete the release, run: `git push && git push --tags && make release`
- Or ask if they want you to run `make release` now (which typically handles tagging, building, signing, and GitHub release creation)

### 7. Report

Summarize what was done:
- Version released
- Devnote file path
- Files changed
- Next steps (push, make release, etc.)

**Important:**
- Do NOT push automatically. Always let the user decide.
- Do NOT amend previous commits.
- If no previous tags exist, treat this as the first release and ask the user for the initial version.
