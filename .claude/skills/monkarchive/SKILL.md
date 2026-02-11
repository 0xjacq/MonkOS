---
description: Archive completed projects. Use when a project is SHIPPED and ready to be archived, or when user explicitly requests archiving a project.
triggers:
  - /monkarchive
  - archive project
  - project complete
  - archive this
  - move to archive
  - project finished
---

# monkarchive

Archive a completed project by generating a summary, removing it from active tracking, and storing it in `05-archive/`.

## Purpose

When a project reaches SHIPPED status and the user is ready to move on:
1. Validate project is actually SHIPPED
2. Generate a comprehensive SUMMARY.md with metrics and learnings
3. Remove symlink from `02-active/`
4. Update registry.yaml
5. Celebrate the win

---

## Trigger

**Explicit command only**: `/monkarchive` or user says "archive this project"

This is NOT automatic — user must explicitly request archiving.

---

## Process

### Step 1: Validate SHIPPED Status

Read `STRATEGY.md` from current directory (or specified project):

```yaml
status: SHIPPED  # Required for archiving
```

**If NOT SHIPPED:**
```
⚠️ Cannot archive: [Project Name]

Current status: [ACTIVE/SHIPPING/PAUSED]
A project must have status: SHIPPED to be archived.

Options:
1. Update status to SHIPPED first
2. Cancel archive

[Update to SHIPPED] [Cancel]
```

**If SHIPPED:** Proceed to Step 2.

### Step 2: Gather Project Metrics

**From STRATEGY.md:**
- `name` — Project name
- `created` — Start date
- `target_ship` — Original target
- `score.total` — Decision Matrix score

**From PROGRESS.md:**
- Count completed objectives
- Extract `## Notes` section for learnings
- Extract `## The ONE Thing`

**From git:**
```bash
git log --oneline | wc -l  # Total commits
git log --format="%ad" --date=short | tail -1  # First commit date
git log --format="%ad" --date=short | head -1  # Last commit date
```

**Calculate:**
- Total duration (created → now or last commit)
- Objectives completed count
- Whether shipped on time (target_ship vs actual)

### Step 3: Generate SUMMARY.md

Create `05-archive/[project-name]/SUMMARY.md`:

```markdown
# [Project Name] — Archived

**Archived:** YYYY-MM-DD
**Status:** SHIPPED ✓

---

## Overview

| Metric | Value |
|--------|-------|
| **Created** | YYYY-MM-DD |
| **Shipped** | YYYY-MM-DD |
| **Duration** | X days |
| **Target Ship** | YYYY-MM-DD |
| **On Time** | Yes/No (+/- X days) |
| **Decision Matrix Score** | X.X/10 |

---

## The ONE Thing

> [From PROGRESS.md]

---

## Objectives Completed

Total: X objectives

### Highlights
- [Major objective 1]
- [Major objective 2]
- [Major objective 3]

---

## Key Learnings

[Extracted from PROGRESS.md Notes section + user input]

- What worked well?
- What would you do differently?
- Any surprises?

---

## Final State

**Repository:** [repo_path]
**Tech Stack:** [From STRATEGY.md]

---

## Links

- [Production URL if applicable]
- [GitHub repo if applicable]

---

*Archived by MonkOS on YYYY-MM-DD*
```

### Step 4: Ask for Learnings (Optional)

```
Before archiving, any key learnings to capture?

1. What worked well?
2. What would you do differently?
3. Any surprises?

[Add learnings] [Skip — use notes from PROGRESS.md]
```

If user provides learnings, add to SUMMARY.md.

### Step 5: Remove from Active Tracking

```bash
# Remove symlink from 02-active/
rm MonkOS/02-active/[project-name]

# Update registry.yaml
# Remove entry for this project
```

**Update `02-active.registry.yaml`:**
- Remove project entry
- Or mark as `status: archived`

### Step 6: Copy Core Files to Archive

```bash
mkdir -p MonkOS/05-archive/[project-name]

# Copy strategy and progress for reference
cp [project-path]/STRATEGY.md MonkOS/05-archive/[project-name]/
cp [project-path]/PROGRESS.md MonkOS/05-archive/[project-name]/
```

### Step 7: Confirmation

```
✓ Project archived: [Project Name]

Summary: 05-archive/[project-name]/SUMMARY.md

Stats:
- Duration: X days
- Objectives completed: X
- Decision Matrix score: X.X/10
- Shipped: [On time / X days early / X days late]

Congrats on shipping! 🚀

Next: Run `/monkplanner` to refresh your daily plan.
```

---

## Files to Read

**In project directory:**
- `STRATEGY.md` — Status validation, project metadata
- `PROGRESS.md` — Completed objectives, notes, The ONE Thing

**In MonkOS:**
- `02-active.registry.yaml` — Project registry

## Files to Write

- `05-archive/[project-name]/SUMMARY.md` — Archive summary
- `05-archive/[project-name]/STRATEGY.md` — Archived copy
- `05-archive/[project-name]/PROGRESS.md` — Archived copy
- `02-active.registry.yaml` — Remove project entry

## Files to Delete

- `02-active/[project-name]` — Symlink (NOT the actual project!)

---

## Behavioral Rules

1. **Explicit only** — Never auto-archive. User must request it.
2. **Validate SHIPPED** — Cannot archive non-shipped projects
3. **Preserve history** — Copy STRATEGY.md and PROGRESS.md to archive
4. **Capture learnings** — Ask user for final reflections
5. **Remove symlink only** — Never delete the actual project repository
6. **Celebrate** — Shipping is worth acknowledging

---

## Edge Cases

### Project Not in MonkOS Registry

If project has STRATEGY.md but isn't registered:
```
⚠️ Project not registered in MonkOS

This project has STRATEGY.md but isn't in 02-active/.
Archive anyway?

[Yes, archive] [No, register first with /monkreport]
```

### Archive Folder Doesn't Exist

Create it automatically:
```bash
mkdir -p MonkOS/05-archive
```

### Project Already Archived

If `05-archive/[project-name]/` exists:
```
⚠️ Archive already exists for [Project Name]

Options:
1. Overwrite existing archive
2. Create new archive with timestamp suffix
3. Cancel

[Overwrite] [New archive] [Cancel]
```

---

## Integration

- After archiving, suggest: "Run `/monkplanner` to refresh your daily plan"
- If project had high score (>8), suggest: "Consider writing a post-mortem for your blog"
- Update any references in other projects (rare, but possible)
