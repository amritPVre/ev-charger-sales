---
name: ev-pipeline-dashboard
description: >
  This skill should be used when someone asks to "show the EV pipeline dashboard", "show our EV
  pipeline", "pipeline review", "what's overdue", "which quotes are waiting", "weekly sales review",
  "how are our EV leads doing", "log an update for <lead>", or shares the EV Pipeline Tracker
  workbook. It reads the team's Excel/SharePoint/Drive tracker,
  computes pipeline metrics, and shows a dashboard of stages, values, owners and the leads
  that need action, with next-step buttons.
metadata:
  version: "0.3.0"
---

# EV pipeline dashboard

Turn the team's tracker into a live pipeline view: where the money is, what's stuck, and who needs to act today.

Read before rendering: `references/dashboard-kit.md`. The currency comes from the store settings (`references/data-store.md`), or the tracker.

## 1. Find the tracker

Use the first of these that works:
1. A tracker file the user attached in this conversation (.xlsx or .csv).
2. A Microsoft 365 or Google Drive connector: search for "EV Pipeline Tracker" (or the file name the user gives) and read it. Save a working copy before computing.
3. Neither available: say so in one line, render the empty-state dashboard (section 4), and offer the blank template `assets/EV-Pipeline-Tracker.xlsx` (send it if the user wants it). For a demo, `examples/sample-tracker.xlsx` holds clearly marked sample data.

Never edit the original file. Work on a copy.

## 2. Compute the numbers with the script

Run:

```bash
python scripts/pipeline_metrics.py "<tracker file>" --today <YYYY-MM-DD> --out metrics.json
```

Use only the numbers in `metrics.json`. Don't recompute in your head. If the script returns `error`, show the columns it found and ask the user which ones map to Company, Stage, Est. value, Owner and Next action date.

## 3. Render the dashboard

Follow `references/dashboard-kit.md`. Content:

- Meta row: `EV sales · Pipeline` and `<file name> · as of <date> · <open> open leads`.
- KPI tiles:
  - Open pipeline: `<currency> <open_value>`, context `<open> open leads`
  - Weighted: `<currency> <weighted_value>`, context `by stage probability`
  - Win rate: `<win_rate_pct>%`, context `<won> won · <lost> lost` (show `not enough data` if null)
  - Overdue actions: `<overdue>`, context `<due_7d> due this week`. Use the danger chip colors on the value if overdue > 0.
- Breakdown: open leads by stage (New → Negotiation) with count and value; add Won as the last bar.
- Filter chips: `overdue`, `stale`, `quote`, `grid`, matching the attention reasons.
- Rows: the `attention` list (max 12): company, stage badge, owner, value, reasons as a short line, chip by severity (3 = danger "Overdue", 2 = warning "Stale" or "Quote waiting", 1 = neutral "Check"). Buttons:
  - `Draft follow-up ↗` → `Draft a follow-up email for EV lead <lead_id> – <company> (stage <stage>, next action: <next_action>)`
  - `Brief ↗` → `Run the EV account brief for <company>`
  - `Log update ↗` → `Log an update for EV lead <lead_id> – <company>`
- If `tenders` exists, add a compact second list "Tenders" (max 5) with days left chips and a `Go/no-go ↗` button → `Run an EV go/no-go check for tender <ref> – <title> (<entity>)`.
- Owner summary: put the by-owner table (open, value, overdue) as a markdown table in the reply, not in the widget.
- Data quality: if any `data_issues` count is above 0, add one muted line under the rows, for example `4 open leads missing a value · 2 missing a next action date`, plus a `Fix data ↗` button → `List the EV tracker rows with missing value, owner or next action date`.
- Action bar: `Weekly summary ↗` (primary) → `Write this week's EV pipeline summary for the sales manager from the dashboard numbers` · `Find leads ↗` → `Run the EV lead finder` · `Check tenders ↗` → `Run the EV tender radar` · `Refresh ↗` → `Show the EV pipeline dashboard again with the latest tracker`.

After the dashboard: 2–4 sentences naming the biggest risk (for example the largest overdue deal), the stage where deals pile up, and today's top action.

## 4. Empty state

When there's no tracker: KPI tiles show `–`, one row explains that no tracker was found, and the action bar offers `Get tracker template ↗` (primary) → `Send me the blank EV Pipeline Tracker template` and `Try with sample data ↗` → `Show the EV pipeline dashboard using the sample tracker`. Label sample-data dashboards `Sample data` in the meta row.

## 5. Follow-up prompts

- **Log update:** ask what happened (one question: new stage, last contact date, next action and date), then produce the updated row. Because the Microsoft 365 connector can only read, send an updated copy of the tracker (or the single row as a small xlsx) and say clearly that the shared file still needs to be saved by the user.
- **Weekly summary:** write a short manager update in the reply from `metrics.json`: pipeline and weighted value, movement worth noting, top 3 risks, top 3 actions. Offer to put it in a doc if they want to share it.
- **Draft follow-up:** write a short, specific email based on the stage and next action. Leave placeholders for anything not in the tracker.

## Guardrails

- Numbers come only from the script output. Label sample data as such.
- Never write to the shared tracker or send emails. Drafts and file copies only.
