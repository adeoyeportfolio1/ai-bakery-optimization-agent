 Crumb & Craft Bakery — Morning Briefing (Data Story)
Prepared for: Maya, Owner
**Period analyzed:** 90 days (2024-09-01 to 2024-11-29)

 Today's Headline
> **Waste is 24.9% — costing $6,573.80 over 90 days ($2,191.27/month) — while stockouts on 81 product-days leave an estimated $796.54/month in unearned revenue. Combined monthly loss: $2,987.80.**

 What the Data Says

1. Over-baking is the primary dollar leak.
   - 23,879 units baked vs 17,935 sold → **5,944 wasted (24.9%)**, costing **$6,573.80**.
   - **Croissant** is the biggest dollar bleeder at **$1,961.30** (1,783 units wasted, 25.9% waste). Followed by Sourdough ($1,436.60) and Cinnamon Roll ($1,180.40).

2. Best-sellers still stock out.
   - **81 stockout product-days** across 450 product-days.
   - Croissants ran out on **15 days**; Sourdough on 20 days.
   - Conservative lost revenue estimate (15% unmet demand on stockout days): **$2,389.61 over 90 days** ($796.54/month).

3. Weather and weekends drive demand swings.
   - Rain reduces demand by **~33%**; weekends increase it by **~40%**; local events add **~20%**.
   - The AI forecast (`ai_predicted_sold`, rolling 7-day average adjusted for weather/weekend) tracks actual sales closely when rules are applied.

 Today's Action Items

| Priority | Action | Expected Impact |
| :--- | :--- | :--- |
| 🔴 High | Enforce 200-unit oven cap via Supervisor agent before approval | Prevents over-capacity drafts (e.g., Draft v1 = 235 units / $14.05 waste rejected automatically) |
| 🟡 Medium | Raise Saturday/Sunday Croissant quantity within 200-unit cap | Recovers revenue from 15 croissant stockout days |
| 🟢 Low | Cut baseline bake by 33% on rainy days | Eliminates rain-day over-baking waste |

## The Big Picture (ROI)
- Current combined loss: $2,987.80/month.
- Target waste: **< 15%** (from 24.9%).
- Moving waste from 24.9% → 15% saves approx. **$870/month** in direct waste cost alone; reducing croissant stockouts adds recovered revenue on top.
- Every approved plan is audited with exact SQLite costs and checked against bakery rules via RAG before it reaches Maya.