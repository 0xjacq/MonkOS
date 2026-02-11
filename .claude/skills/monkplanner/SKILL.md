---
description: Generate daily work plan with time blocks. Use when the user wants to plan their day, asks what to work on, or mentions morning routine, daily planning, or time blocks.
triggers:
  - /monkplanner
  - plan my day
  - what should I work on
  - morning planning
  - daily plan
  - today's objectives
  - time blocks
  - generate TODAY.md
---

# monkplanner

Generate a daily plan (TODAY.md) with two 4-hour deep work blocks. Reads active projects from `02-active/` and pulls pending objectives from each project's PROGRESS.md.

## Purpose

Create a focused, actionable daily plan that:
1. Prioritizes the highest-leverage work across ALL projects
2. Structures time into deep work blocks with Size-based scheduling
3. Identifies The ONE Thing across all projects
4. Generates calendar-compatible output for sync

---

## Size Reference

| Size | Duration | Fits per Block | Notes |
|------|----------|----------------|-------|
| **S** | ~1h | 4 per block | Quick wins, small tasks |
| **M** | ~2h | 2 per block | Standard objectives |
| **L** | ~4h | 1 per block | Fills one block completely |
| **XL** | ~8h | Full day | Auto-splits across both blocks |

---

## Time Blocks

| Block | Time | Duration |
|-------|------|----------|
| **Block 1** | 08:00 - 12:00 | 4 hours |
| **Block 2** | 14:00 - 18:00 | 4 hours |

**Total minimum**: 8 hours production
**Note**: These are minimums, not caps. Everything outside is bonus.

---

## Process

### 1. Scan Active Projects

Read all projects in `02-active/` (including symlinked repos):

**From each STRATEGY.md, extract:**
- `name` — Project name
- `status` — ACTIVE, SHIPPING, SHIPPED, PAUSED
- `score.total` — Decision Matrix score
- `target_ship` — Ship deadline

**From each PROGRESS.md, extract:**
- `current_phase` — Current phase
- `## The ONE Thing` — Project's north star
- `### Priority 1 (This Week)` — High-priority objectives with Size
- `### Priority 2 (Next Week)` — Secondary objectives
- `### Backlog` — Lower priority
- `## Blockers` — Active blockers
- Objectives with `[⚠️ BLOCKED: ...]` tags

### 2. Prioritization Logic

**Priority Order (strict hierarchy):**

1. **SHIPPING status** — Projects about to launch get absolute priority
2. **Closest target_ship date** — Urgency within same status
3. **Highest Decision Matrix score** — Leverage within same urgency
4. **Objective priority level** — Priority 1 > Priority 2 > Backlog
5. **Unblocked objectives** — Show blocked, but schedule unblocked first

**The ONE Thing Principle**: Identify the single objective that makes everything else easier or unnecessary — across ALL projects.

### 3. Priority Clash Handling

When multiple projects have same status + deadline, prompt user:

```
Top priorities for today (pick one as THE One Thing):
1. ProjectAlpha — Ship MVP to beta users (Score: 8.5)
2. ProjectBeta — Deploy publicly (Score: 8.2)

Which should be THE One Thing for today? [1] [2]
```

User selection becomes TODAY.md's primary focus.

### 4. Objective Selection & Size-Based Fitting

**For each time block (4 hours):**

1. Pull objectives from highest-priority project first
2. Fit objectives by Size into the 4h block:
   - L objective → fills the block
   - 2× M objectives → fills the block
   - 4× S objectives → fills the block
   - 1× M + 2× S → fills the block
3. If project has no Priority 1, move to next project
4. Show blocked objectives with ⚠️ tag but don't schedule them for execution

**XL Auto-Split Logic:**
```
XL objective "Build analytics dashboard" (8h):
→ Block 1: "Build analytics dashboard (Part 1/2)" — Size: L
→ Block 2: "Build analytics dashboard (Part 2/2)" — Size: L
```

**Objective format from PROGRESS.md:**
```
- [ ] Objective description — Size: M
- [ ] Objective description — Size: L [⚠️ BLOCKED: reason]
```

**Extract:**
- Objective description
- Size (S/M/L/XL)
- Blocked status (if present)

### 5. Empty Project Handling

If a project has no pending objectives:

```
⚠️ No objectives for [Project]. Add one now?

Enter objective (or skip):
> [User input]

Size? [S] [M] [L] [XL]
```

Save to PROGRESS.md with Size estimate.

### 6. Broken Symlink Detection

If a symlink in `02-active/` is broken:

```
⚠️ Symlink broken: 02-active/old-project → /path/no-longer/exists

Options:
1. Remove from registry (project deleted)
2. Update path (project moved)
3. Skip for now

[1] [2] [3]
```

### 7. Generate TODAY.md

Write to `TODAY.md` in MonkOS root.

```yaml
---
date: YYYY-MM-DD
generated: HH:MM
objectives_count: X
projects_included:
  - project1
  - project2
---

# Today's Plan

## The ONE Thing (Across All Projects)
> [Single most important objective that makes everything else easier]
> Project: [Project Name]

---

## Block 1: 08:00 - 12:00

### [Project Name] — [Objective Title]
- **Size**: L (4h)
- **Goal**: [Specific deliverable from objective]
- **Note**: Claude Code will decompose via plan mode

### [Project Name] — [Objective Title]
- **Size**: M (2h)
- **Goal**: [Specific deliverable]

---

## Block 2: 14:00 - 18:00

### [Project Name] — [Objective Title]
- **Size**: M (2h)
- **Goal**: [Specific deliverable]

### [Project Name] — [Objective Title]
- **Size**: M (2h)
- **Goal**: [Specific deliverable]

---

## Blocked (Surfaced)
- ⚠️ [Project] — [Objective] — [Blocker reason]
- ⚠️ [Project] — [Objective] — [Blocker reason]

---

## Active Projects

| Project | Score | Status | Target | The ONE Thing |
|---------|-------|--------|--------|---------------|
| [name] | X.X | SHIPPING | YYYY-MM-DD | [objective] |
| [name] | X.X | ACTIVE | YYYY-MM-DD | [objective] |

---

## Blockers Across Projects

| Project | Blocker | Status |
|---------|---------|--------|
| [name] | [description] | Waiting |
```

### 8. Calendar Export

After writing TODAY.md, generate calendar events:

**Event Format:**
```
Event Title: "[Objective] [Project]"
Example: "Deploy frontend [ProjectAlpha]"
```

**Block Structure:**
```
08:00-10:00  Contact 10 people [ProjectAlpha]   (M = 2h)
10:00-12:00  Set up CI/CD [ProjectBeta]          (M = 2h)
-- lunch --
14:00-18:00  Build analytics dashboard [ProjectAlpha]  (L = 4h)
```

Run bridge script for Apple Calendar sync:
```bash
python scripts/monk_bridge.py
```

Set your timezone via environment variable:
```bash
export MONKOS_TIMEZONE=America/New_York  # Default: UTC
```

---

## Prioritization Examples

**Scenario 1: SHIPPING project exists**
```
Project A: ACTIVE, score 9.0, ships in 14 days
Project B: SHIPPING, score 7.5, ships in 3 days
→ Project B objectives scheduled first (SHIPPING status wins)
```

**Scenario 2: Same status, different deadlines**
```
Project A: ACTIVE, score 9.0, ships in 14 days
Project B: ACTIVE, score 8.0, ships in 5 days
→ Project B objectives scheduled first (closer deadline)
```

**Scenario 3: Same status and deadline**
```
Project A: ACTIVE, score 9.0, ships in 7 days
Project B: ACTIVE, score 8.0, ships in 7 days
→ Project A objectives scheduled first (higher score)
→ User picks ONE Thing between projects
```

---

## Empty State

If `02-active/` is empty or has no projects with pending objectives:

```yaml
---
date: YYYY-MM-DD
generated: HH:MM
objectives_count: 0
---

# Today's Plan

## No Active Projects

Pipeline is empty or all projects are shipped/paused.

**Next Steps:**
1. Check `01-inbox/braindump.md` for ideas
2. Run `/monkvalidator` with a new idea
3. Review `03-icebox/icebox.md` for ideas worth revisiting
4. Run `/monkreport` in existing project repos to register them

Remember: Ship 1 project per month is the goal.
```

---

## Files to Read

- `02-active/*/STRATEGY.md` — Project metadata, scores, status
- `02-active/*/PROGRESS.md` — Pending objectives, priorities, blockers
- `02-active.registry.yaml` — Project registry (for symlink awareness)
- `MANIFESTO.md` — Strategic framework reference

## Files to Write

- `TODAY.md` — Daily plan (overwritten each day)
- `06-calendar/today.ics` — Calendar export (via bridge script)

---

## Behavioral Rules

1. **Honor The ONE Thing** — Start with highest leverage, not just most urgent
2. **Protect deep work** — No meetings, no context switching within blocks
3. **Size-based scheduling** — Use S/M/L/XL, fit objectives to blocks
4. **Auto-split XL** — Split 8h objectives across both blocks automatically
5. **Surface blockers** — Show blocked objectives with ⚠️ tag, user decides
6. **Handle PAUSED projects** — Skip them entirely, don't schedule
7. **Follow symlinks** — Read PROGRESS.md from actual repo location
8. **Respect priorities** — Priority 1 objectives before Priority 2, always
9. **Interactive prompts** — Ask user when priority clashes or empty projects

---

## Integration

- After generating plan, suggest: "Mark objectives complete with `/monkreport` when done"
- If a project has no PROGRESS.md, note: "Run `/monkreport` in [project] to set up tracking"
- If all Priority 1 objectives are done, pull from Priority 2
- If project is SHIPPED, suggest: "Run `/monkarchive` to archive [project]"

---

## Calendar Integration

After generating TODAY.md, the bridge script (`scripts/monk_bridge.py`) parses it and creates an iCal file.

Users can subscribe to `06-calendar/today.ics` in Apple Calendar for automatic sync. Set timezone via `MONKOS_TIMEZONE` environment variable.
