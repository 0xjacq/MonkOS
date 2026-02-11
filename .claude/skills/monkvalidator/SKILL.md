---
description: Validate project ideas against the Decision Matrix. Use when the user has a new project idea, wants to evaluate feasibility, or needs to decide whether to pursue something.
triggers:
  - validate idea
  - new project
  - should I build
  - is this worth it
  - decision matrix
  - score this idea
---

# monkvalidator

Challenge project ideas against the Decision Matrix from MANIFESTO.md. Output: project folder in `02-active/` or rejection entry in `03-icebox/icebox.md`.

## Purpose

Act as a rigorous gatekeeper. Projects that pass become ACTIVE. Projects that fail go to the icebox with documented rejection reasons.

## Decision Matrix

Score each criterion 1-10:

| Criterion | 10 | 5 | 1 |
|-----------|----|----|---|
| **Time to Signal** | Validated demand < 1 week | 2 weeks | > 1 month |
| **Probability** | >90% success | 70% success | <30% success |
| **Unfair Advantage** | Deep expertise (AI, Crypto, Finance) | Some edge | Commodity skill |
| **Asset Capitalization** | High compound + exit + TAM + B2B | Moderate | Linear/small |
| **Distribution** | Existing audience/channel | Can build quickly | Starting from zero |

**Threshold**: Average must be **> 8/10** to proceed.

## Process

### 1. Gather Information

Ask the user (use AskUserQuestion):
- **What is the one-sentence description?** Format: "[User] can [job-to-be-done] in [timeframe/result]"
- **What is the MVP scope?** (7-day rule: if it can't be built in 7 days, it's probably not the right MVP)
- **What's out of scope for v1?**
- **What's your existing audience/distribution?** (email list size, social following, community)

### 2. Spawn Market Analyst Subagent

Invoke `/monkmarketanalyst` to get market analysis scores:
- This subagent will spawn `/pricing-strategy`, `/competitor-alternatives`, `/marketing-ideas`, `/launch-strategy` in parallel
- It will use Exa MCP for TAM/exit research
- Returns: `asset_capitalization` (1-10) and `distribution` (1-10)

### 3. Challenge the Idea

For each Decision Matrix criterion, ask probing questions:

**Time to Signal Challenge:**
- "Can you validate demand in 7 days or less?"
- "What's the absolute minimum to test the hypothesis?"
- "Are you building a product when you should be validating a market?"

**Probability Challenge:**
- "Have you validated this with potential users?"
- "What could make this fail?"
- "Is there existing competition? What's different?"

**Unfair Advantage Challenge:**
- "What expertise do you bring that others don't have?"
- "Can this leverage AI, Crypto, or Finance knowledge?"
- "What's your distribution advantage?"

**Asset Capitalization Challenge:** (Scored by /monkmarketanalyst)
- "Is this recurring or one-time revenue?"
- "What's the TAM? Is there exit potential?"
- "B2B or B2C? What's the pricing power?"

**Distribution Challenge:** (Scored by /monkmarketanalyst)
- "Do you have an existing audience to sell to?"
- "What channels can you access immediately?"
- "Are there network effects or viral loops?"

### 4. Score and Decide

Calculate the average score across all FIVE criteria.

**If score > 8/10: PASS**
1. Create project folder: `02-active/[project-name]/`
2. Create `STRATEGY.md` with scores and scope (use template from `04-knowledge/frameworks/STRATEGY_TEMPLATE.md`)
3. Create `PROGRESS.md` (use template from `04-knowledge/frameworks/PROGRESS_TEMPLATE.md`)
4. Announce: "Project [name] is now ACTIVE with score X.X/10"

**If score <= 8/10: FAIL**
1. Read `03-icebox/icebox.md` to see the format template
2. Add entry following the format in icebox.md:
   - Idea Recap (one-sentence: what, who, business model)
   - MVP Scope as proposed
   - Rejection Reason (primary weakness)
   - All 5 scores with reasoning
   - Key Research Findings (with sources)
   - Reconsider If conditions
3. Announce: "Idea moved to icebox. Reason: [specific weakness]"

## Output Format

### On PASS

```
✓ VALIDATED: [Project Name]

Score: X.X/10
- Time to Signal: X/10
- Probability: X/10
- Unfair Advantage: X/10
- Asset Capitalization: X/10 — [from /monkmarketanalyst]
- Distribution: X/10 — [from /monkmarketanalyst]

Market Analysis Summary:
[Key insights from /monkmarketanalyst]

Created:
- 02-active/[project-name]/STRATEGY.md
- 02-active/[project-name]/PROGRESS.md

Status: ACTIVE
Target Ship Date: [calculated from today + velocity estimate]
```

### On FAIL

```
✗ REJECTED: [Idea Name]

Score: X.X/10 (threshold: 8.0)
- Time to Signal: X/10 — [reason]
- Probability: X/10 — [reason]
- Unfair Advantage: X/10 — [reason]
- Asset Capitalization: X/10 — [from /monkmarketanalyst]
- Distribution: X/10 — [from /monkmarketanalyst]

Market Analysis Summary:
[Key insights and red flags from /monkmarketanalyst]

Primary Weakness: [the main reason it failed]
Reconsider If: [conditions that would change this]

Logged to: 03-icebox/icebox.md
```

## Behavioral Rules

1. **Be rigorous, not discouraging** — The goal is to protect focus, not kill ideas
2. **Document everything** — Icebox entries should be useful for future reference
3. **7-day signal rule** — If you can't validate demand in 7 days, push back hard
4. **One Thing principle** — Does this align with the current strategic focus?
5. **Use Exa for research** — When validating market/competition, use Exa MCP tools
6. **Spawn subagents** — Always invoke `/monkmarketanalyst` for market analysis
7. **Capital > Code** — Remember: "Code is a commodity — it has no value without distribution and marketing"

## Subagent Architecture

```
/monkvalidator (orchestrator)
    │
    ├── Gather user input
    │
    └── Spawn /monkmarketanalyst
            │
            ├── /pricing-strategy ──────┐
            ├── /competitor-alternatives ├──→ Asset Capitalization (1-10)
            ├── /marketing-ideas ────────┤    Distribution (1-10)
            └── /launch-strategy ────────┘
            │
            └── Exa MCP (TAM, exit research)
```

## Files to Read

- `MANIFESTO.md` — Decision Matrix source (project root)
- `04-knowledge/frameworks/STRATEGY_TEMPLATE.md` — Template for new projects
- `04-knowledge/frameworks/PROGRESS_TEMPLATE.md` — Template for progress logs
- `03-icebox/icebox.md` — Format template for rejected ideas (read before writing)

## Files to Write

- `02-active/[project-name]/STRATEGY.md` — On validation pass
- `02-active/[project-name]/PROGRESS.md` — On validation pass
- `03-icebox/icebox.md` — On validation fail (append)
