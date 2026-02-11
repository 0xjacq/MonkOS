---
description: Generate or update project files (STRATEGY.md, PROGRESS.md). Use when setting up a new project for MonkOS tracking, updating progress, or checking project status.
triggers:
  - /monkreport
  - project status
  - progress report
  - what's left
  - where are we
  - show roadmap
  - project overview
  - how's the project going
  - setup project
  - register project
---

# monkreport

Generate MonkOS-standard project files (STRATEGY.md, PROGRESS.md) for any project repo. Can run in CREATE mode for new projects or UPDATE mode for existing tracked projects.

## Purpose

Transform any project into a MonkOS-tracked project by:
1. Detecting project context from existing files
2. Gathering user scoring via 5 quick questions + The ONE Thing
3. Extracting objectives from GitHub Issues, PRODUCTMANAGER.md, or .md checkboxes
4. Generating standardized STRATEGY.md and PROGRESS.md with Size format
5. Optionally registering the project in MonkOS via symlink

---

## Mode Detection

**Run at startup:**

1. Check if `STRATEGY.md` exists in current directory
2. If NO → **CREATE Mode**
3. If YES → **UPDATE Mode**

---

## CREATE Mode (STRATEGY.md doesn't exist)

### Step 1: Gather Project Context

Scan the project directory for:
- `CLAUDE.md` — Project instructions
- `README.md` — Project description
- `PRODUCTMANAGER.md` — Feature list and roadmap
- `package.json`, `Cargo.toml`, `pyproject.toml` — Tech stack
- Any `.md` files — Additional context
- `git log --oneline -20` — Recent activity
- `gh issue list --limit 20` — GitHub Issues (if project has them)

Summarize findings internally before proceeding.

### Step 2: Ask Quick Scoring Questions + The ONE Thing

Use `AskUserQuestion` to ask these 6 questions (can be done in sequence or batched):

```
I'll set up MonkOS tracking for this project. Please answer 5 scoring questions (1-10 scale) + The ONE Thing:

1. **Time to Signal (1-10)**
   How long to validate demand?
   - 10 = <1 week
   - 5 = 2 weeks
   - 1 = >1 month

2. **Probability (1-10)**
   How confident in success?
   - 10 = >90%
   - 5 = 70%
   - 1 = <30%

3. **Unfair Advantage (1-10)**
   What expertise do you bring?
   - 10 = Deep (AI/Crypto/Finance)
   - 5 = Some edge
   - 1 = Commodity skill

4. **Asset Capitalization (1-10)**
   Revenue potential?
   - 10 = Recurring B2B + high TAM
   - 5 = Moderate
   - 1 = One-time/small

5. **Distribution (1-10)**
   Existing audience?
   - 10 = Large audience
   - 5 = Can build quickly
   - 1 = Starting from zero

6. **The ONE Thing**
   What single outcome makes everything else easier or unnecessary?
   (e.g., "Ship MVP to first 10 paying users", "Launch public beta")
```

**CRITICAL**: The ONE Thing MUST be confirmed by the user. Suggest based on context, but always confirm.

### Step 3: Generate STRATEGY.md

Create `STRATEGY.md` in project root using template from `MonkOS/04-knowledge/frameworks/STRATEGY_TEMPLATE.md`:

```yaml
---
name: [Project Name from context]
status: ACTIVE
created: [Today's date]
repo_path: [Absolute path to current directory]
target_ship: [Ask user or default to 7 days from now]
score:
  time_to_signal: [User answer]
  probability: [User answer]
  unfair_advantage: [User answer]
  asset_capitalization: [User answer]
  distribution: [User answer]
  total: [Average of 5 scores]
---

# [Project Name]

## Vision
> [Extracted from README/CLAUDE.md or ask user]

## End Goal
[Definition of "shipped" — ask user if not clear]

## Decision Matrix

| Criterion | Score | Reasoning |
|-----------|-------|-----------|
| Time to Signal | X/10 | [From user context] |
| Probability | X/10 | [From user context] |
| Unfair Advantage | X/10 | [From user context] |
| Asset Capitalization | X/10 | [From user context] |
| Distribution | X/10 | [From user context] |
| **Total** | X.X/10 | |

## Market Analysis
*Run /monkmarketanalyst if needed*
- TAM:
- Competition:
- Pricing model:

## Tech Stack
- Language: [Detected]
- Framework: [Detected]
- Key dependencies: [Detected]
```

### Step 4: Generate PROGRESS.md

Create `PROGRESS.md` in project root using template from `MonkOS/04-knowledge/frameworks/PROGRESS_TEMPLATE.md`:

**Objective extraction sources (in priority order):**
1. GitHub Issues via `gh issue list` — Convert open issues to objectives
2. `PRODUCTMANAGER.md` — Feature list with checkboxes
3. `tasks/*.md` — Task breakdown files
4. Any `.md` file with `- [ ]` checkboxes
5. README.md TODO sections

**Size assignment:**
- Suggest Size based on complexity/scope
- S = ~1h, M = ~2h, L = ~4h, XL = ~8h
- Ask user to confirm or adjust

```yaml
---
project: [Project Name]
last_updated: [Now]
current_phase: [Infer from context or ask]
---

# Progress: [Project Name]

## The ONE Thing
> [User-confirmed ONE Thing from Step 2]

## Pending Objectives

### Priority 1 (This Week)
- [ ] [Extracted objective] — Size: [S/M/L/XL]
- [ ] [Extracted objective] — Size: [S/M/L/XL] [⚠️ BLOCKED: reason]

### Priority 2 (Next Week)
- [ ] [Lower priority objectives]

### Backlog
- [ ] [Future objectives]

## Completed Objectives

### [Today's date]
- [x] Initial MonkOS setup — Size: S

## Blockers
[Any blockers from context]
- [ ] Blocker description — Status: Waiting

## Notes
[Any relevant notes from context]
```

### Step 5: Offer MonkOS Registration

```
Files created:
✓ STRATEGY.md (Decision Matrix score: X.X/10)
✓ PROGRESS.md (X pending objectives)

Would you like to register this project in MonkOS?
This creates a symlink at: MonkOS/02-active/[project-name]

[Yes, register] [No, skip for now]
```

**If Yes:**
1. Create symlink: `ln -s [repo_path] MonkOS/02-active/[project-name]`
2. Update `MonkOS/02-active.registry.yaml` with new entry
3. Confirm: "✓ Project registered. Run `/monkplanner` from MonkOS to include in daily planning."

> **Note:** `/monkreport` is available globally via user-scope symlink at `~/.claude/skills/monkreport`. No per-project setup needed.

---

## UPDATE Mode (STRATEGY.md exists)

### Step 1: Parse Recent Activity

```bash
git log --oneline --since="1 day ago"
git diff --stat HEAD~5
gh issue list --state all --limit 10  # Check for closed issues
```

### Step 2: Detect Manual Edits

Compare PROGRESS.md against last known state:
- Check for new checkboxes
- Check for modified objectives
- Check for removed objectives

**If changes detected, show diff:**
```
Changes detected since last sync:
+ [x] New completed objective (manually added)
~ Modified: "Deploy frontend" → "Deploy frontend v2"
- Removed: "Old objective"

Keep these changes? [Yes] [Review each]
```

### Step 3: Sync GitHub Issues (if project uses them)

```bash
gh issue list --state open --limit 20
```

For each open issue not in PROGRESS.md:
- Add to appropriate priority section
- Assign Size based on labels or ask user

For each closed issue in PROGRESS.md as pending:
- Move to Completed Objectives

### Step 4: Update PROGRESS.md

**Do NOT modify STRATEGY.md** (stable document)

Update PROGRESS.md with:
- New completed objectives under today's date
- Update `last_updated` timestamp
- Remove completed objectives from Pending → add to Completed
- Sync GitHub Issue status

### Step 5: Display Status Report

```markdown
# Project Report: [Project Name]

Generated: YYYY-MM-DD HH:MM

---

## Status Overview

| Metric | Value |
|--------|-------|
| **Status** | [From STRATEGY.md] |
| **Score** | X.X/10 |
| **Target Ship** | YYYY-MM-DD |
| **Days Remaining** | X days |

---

## The ONE Thing
> [From PROGRESS.md]

---

## Recent Progress

**Last 24 hours:**
- [Commits or completed objectives]

**Pending (Priority 1):**
- [ ] [Objective] — Size: M
- [ ] [Objective] — Size: L [⚠️ BLOCKED: reason]

**Blockers:**
- [Any blockers]

---

## Next Action

> Start with The ONE Thing: [objective]
```

---

## Files to Read

**In project directory:**
- `STRATEGY.md` — If exists, determines UPDATE mode
- `PROGRESS.md` — Current progress state
- `CLAUDE.md` — Project context
- `README.md` — Project description
- `PRODUCTMANAGER.md` — Feature list
- `*.md` — Any markdown files for objectives
- `package.json`, `Cargo.toml`, `pyproject.toml` — Tech stack

**In MonkOS:**
- `04-knowledge/frameworks/STRATEGY_TEMPLATE.md` — Template for new STRATEGY.md
- `04-knowledge/frameworks/PROGRESS_TEMPLATE.md` — Template for new PROGRESS.md
- `02-active.registry.yaml` — Project registry

## Files to Write

- `STRATEGY.md` — CREATE mode only
- `PROGRESS.md` — CREATE or UPDATE mode
- `MonkOS/02-active.registry.yaml` — When registering project

---

## Behavioral Rules

1. **Parse before asking** — Extract as much as possible from existing files before asking user
2. **6 questions max** — Quick scoring + The ONE Thing, not interrogation
3. **The ONE Thing is CRITICAL** — Always suggest, always confirm with user
4. **Never modify STRATEGY.md in UPDATE mode** — It's the stable "why" document
5. **Symlinks, not copies** — MonkOS links to repos, doesn't duplicate
6. **Diagnostic output** — Facts and metrics, not cheerleading
7. **Hybrid GitHub sync** — Pull issues if project uses them, otherwise extract from files
8. **Size format only** — Use S/M/L/XL, not ET hours

---

## Integration

- After CREATE mode, suggest: "Run `/monkplanner` from MonkOS to include in daily planning"
- After UPDATE mode, offer: "Run `/monkplanner` to refresh today's plan"
- If project scores <8, suggest: "Consider running `/monkvalidator` to re-evaluate"
- If project is SHIPPED, suggest: "Run `/monkarchive` to archive this project"
