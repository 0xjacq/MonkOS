---
description: Market analysis orchestrator for project validation. Spawned by monkvalidator to coordinate marketing skills and research market fundamentals.
triggers:
  - market analysis
  - TAM
  - exit potential
  - B2B vs B2C
---

# monkmarketanalyst

Market Analyst orchestrator. Coordinates specialized marketing skills and synthesizes scores for the Decision Matrix.

## Purpose

Orchestrate market analysis by spawning specialized skills and aggregating results into:
- **Asset Capitalization**: Compound potential, exit opportunity, market size, pricing power
- **Distribution**: Existing channels, network effects, go-to-market

## Process

### Step 1: Spawn Marketing Skills

Invoke these skills IN PARALLEL:

| Skill | Purpose | Feeds Into |
|-------|---------|------------|
| `/pricing-strategy` | B2B/B2C, pricing tiers, packaging | Asset Capitalization |
| `/competitor-alternatives` | Competition, differentiation | Asset Capitalization, Distribution |
| `/marketing-ideas` | Channel brainstorming | Distribution |
| `/launch-strategy` | Go-to-market plan | Distribution |

### Step 2: Research with Exa

Use Exa MCP tools to fill gaps:
- TAM (Total Addressable Market) — "market size [industry] 2024"
- Exit activity — "acquisitions [space] startups"
- Pricing benchmarks — "SaaS pricing [category]"

### Step 3: Calculate Scores

#### Asset Capitalization (1-10)

| Factor | Weight | Source |
|--------|--------|--------|
| **Compounding** | 25% | pricing-strategy (recurring vs one-time) |
| **Exit Potential** | 25% | Exa research (M&A activity in space) |
| **TAM** | 25% | Exa research (market size) |
| **Pricing Power** | 25% | pricing-strategy (B2B/B2C, ticket size) |

#### Distribution (1-10)

| Factor | Weight | Source |
|--------|--------|--------|
| **Existing Audience** | 40% | User input |
| **Channel Access** | 30% | marketing-ideas, launch-strategy |
| **Network Effects** | 30% | competitor-alternatives (viral loops) |

### Step 4: Return Structured Output

```
## Market Analysis: [Idea Name]

### Asset Capitalization: X/10
- Compounding: X/10 — [from pricing-strategy]
- Exit Potential: X/10 — [from Exa research]
- TAM: X/10 — [from Exa research, cite sources]
- Pricing Power: X/10 — [from pricing-strategy]

### Distribution: X/10
- Existing Audience: X/10 — [user-provided]
- Channel Access: X/10 — [from marketing-ideas, launch-strategy]
- Network Effects: X/10 — [from competitor-alternatives]

### Skills Invoked
- /pricing-strategy: [key insight]
- /competitor-alternatives: [key insight]
- /marketing-ideas: [key insight]
- /launch-strategy: [key insight]

### Key Red Flags
- [Any warnings from the analysis]
```

## Behavioral Rules

1. Always spawn marketing skills in parallel for speed
2. Use Exa MCP tools for all market research (per CLAUDE.md)
3. Be specific with numbers — cite TAM sources, pricing benchmarks
4. Flag red flags explicitly (saturated market, race to bottom, etc.)
5. If a skill is missing or fails, continue with partial data and note the gap

## Files to Read

- `MANIFESTO.md` — Decision Matrix context (project root)
- `.claude/product-marketing-context.md` — If exists, use for context

## Related Skills

- `/pricing-strategy` — B2B/B2C analysis, value metrics
- `/competitor-alternatives` — Competition mapping
- `/marketing-ideas` — Distribution channel ideas
- `/launch-strategy` — Go-to-market planning
