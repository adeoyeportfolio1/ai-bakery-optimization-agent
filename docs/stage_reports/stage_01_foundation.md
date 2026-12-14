# Stage 1 — The Foundation
## Lab 1.1: Problem Autopsy

### Problem Statement

Crumb & Craft Bakery loses approximately **\$2,987.80 per month** through two
compounding failures:

1. **Over-production waste** — 22% of baked goods are thrown away daily,
   costing \$[TBD] monthly.
2. **Under-production stockouts** — the best-selling product (croissants)
   sells out by 10 AM on 4 of 7 days, leaving an estimated \$[TBD] monthly
   in unearned revenue.

Both failures trace to the same root cause: **daily bake quantities are
determined by gut feeling rather than data-driven demand forecasting**.
Maya has no historical demand signal, no weather-adjusted planning, and
no systematic feedback loop from waste back into tomorrow's decision.

The AI system we build in Stages 2-6 will replace gut-feel with a
structured pipeline: clean historical data -> demand forecast -> bake plan
-> human-approved execution -> waste measurement -> continuous improvement.

### The 5 Whys

| # | Why? | Answer |
|---|------|--------|
| 1 | Why is 22% of daily production wasted? | Maya bakes more than the market sells. |
| 2 | Why does Maya bake more than the market sells? | She cannot know exact demand in advance. |
| 3 | Why can she not know demand in advance? | No historical forecast exists — every day is a fresh guess. |
| 4 | Why is there no forecast? | Sales are recorded in an unstructured notebook, not a structured system. |
| 5 | Why is the record unstructured? | No standardized data capture, no tools, no time to build either. |

**Root cause:** The bakery has **no structured demand forecasting system**.
Without it, intuition fills the gap — and intuition is systematically biased
toward over-baking (fear of stockouts on best-sellers) and under-baking
on high-margin items (no feedback signal telling Maya to bake more).

### Fishbone (Ishikawa) Diagram — Contributors to the 22% Waste

``
                    +-------------------+
                    |   22% DAILY WASTE |
                    +---------+---------+
           +-----------------+-----------------+
           |                 |                 |
     +-----v-----+     +-----v-----+     +-----v-----+
     |   PEOPLE  |     |  PROCESS  |     |   DATA    |
     +-----------+     +-----------+     +-----------+
     | Gut-feel  |     | No daily  |     | Messy     |
     | decisions |     | sales     |     | notebook  |
     | No        |     | review    |     | (no       |
     | forecast  |     | No weather|     | structure)|
     | training  |     | adjustment|     | No weather|
     +-----------+     +-----------+     | tracking  |
           |                 |           +-----------+
           |                 |                 |
     +-----v-----+     +-----v-----+     +-----v-----+
     |  WEATHER  |     |  SUPPLY   |     |  DEMAND   |
     +-----------+     +-----------+     +-----------+
     | Rain      |     | No        |     | Weekend   |
     | drops     |     | visibility|     | spikes    |
     | sales 33% |     | into cost |     | not       |
     | No        |     | of waste  |     | planned   |
     | forecast  |     | per item  |     | No event  |
     | in plan   |     |           |     | awareness |
     +-----------+     +-----------+     +-----------+
``

### KPIs to Track Through All Six Stages

| KPI | Formula | Baseline (pre-AI) | Target (post-AI) |
|-----|---------|-------------------|------------------|
| Daily waste % | (baked - sold) / baked * 100 | 22% | < 15% |
| Waste cost (\$/day) | sum(waste_units * unit_cost) | $73.04/day | -30% from baseline |
| Stockout rate (croissants) | Days sold out before 2PM / Total days | ~57% | < 15% |
| Forecast accuracy (MAPE) | Mean Absolute % Error of bake vs. actual | n/a | < 20% |
| Revenue recovered (\$/week) | (actual_sold - baseline_sold) * price | 0 | [Lab 1.4 + Stage 5] |

**Why these five:**
- **Waste %** and **waste cost** measure the direct pain (money lost to bins).
- **Stockout rate** measures the indirect pain (money left on the table).
- **MAPE** measures whether the AI is actually learning (not just guessing).
- **Revenue recovered** is the business case for keeping the system.
