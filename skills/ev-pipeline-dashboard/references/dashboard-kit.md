# Dashboard kit

Every EV sales skill ends with one dashboard built from this kit, so all skills look and behave the same.

## 1. Pick the rendering mode

1. **Widget mode (preferred).** If a `show_widget` tool (the Visualizer) is available, call its `read_me` once per conversation with `modules: ["interactive", "data_viz"]` before the first dashboard (skip it if it was already called in this conversation). Then pass the dashboard HTML to `show_widget` with a snake_case title such as `ev_lead_finder_seeb`. Write one short sentence right before the call saying the dashboard follows.
2. **File mode (fallback).** If there is no `show_widget`, wrap the same markup in the file-mode shell (section 6), save it as `ev-<skill>-<yyyy-mm-dd>.html`, and publish it as an artifact if an artifact tool is available. Otherwise send the file to the user.
3. **Never both.** Pick one mode per run.

## 2. Layout, top to bottom

| Block | Rules |
|---|---|
| Screen-reader summary | `<h2 class="sr-only">` with one sentence that states the headline number |
| Meta row | Small line: `<Company> EV sales · <dashboard name>` (company name from the profile; just `EV sales` if none) on the left, `<scope> · as of <date> · <n> sources` on the right. No big heading |
| KPI row | 3–4 metric tiles. Label 13px secondary, value 24px weight 500, one 12px context line |
| Breakdown | One horizontal bar list (segment, stage or deadline bucket). Single hue `#257de0` |
| Filter chips | Optional. `data-filter` buttons matching `data-tags` on rows |
| Rows | Bordered rows, not cards. At most 15. Each row: name, one meta line with a source link, one status chip, and up to 3 action buttons |
| Action bar | Up to 4 buttons. The first one may be the only primary button in the view |
| Status line | `<p id="act-status" aria-live="polite">`, empty at first. It shows the clipboard message in file mode |
| Sources | 12px muted line of numbered links |

Text goes in the reply, not the widget: put explanations, email drafts and markdown tables in the reply around the dashboard.

## 3. Content rules

- Every number must trace to the tracker, a script output or a cited source. Show `est.` on estimates and `not stated` for missing fields. Never fill a gap with a guess.
- Currency is the company currency from settings, with thousands separators and no decimals in tiles (`OMR 48,500`, `AED 120,000`).
- Round every displayed number.
- Status chips always pair a color with an icon and a word:
  - Hot / strong fit / on track: `--bg-success` + `--text-success`, `ti-flame` or `ti-circle-check`
  - Warm / closing ≤14 days / waiting: `--bg-warning` + `--text-warning`, `ti-clock`
  - Overdue / closing ≤7 days / blocked: `--bg-danger` + `--text-danger`, `ti-alert-triangle`
  - Cool / neutral: `--bg-neutral` + `--text-secondary`, `ti-point`
- Segment and category badges stay neutral gray. Color is reserved for status.
- Sentence case everywhere, no emoji, weights 400 and 500 only, no font size below 11px.

## 4. Action buttons

- The label is a verb of 1–3 words plus ` ↗` (`Brief ↗`, `Draft email ↗`, `Add to tracker ↗`).
- Put the prompt in a `data-prompt` attribute, never inline JS. The prompt is sent as a brand-new user message, so it must stand alone: name the EV sales skill, the entity, its place and any ID. For example: `Run the EV account brief for Example Mall, Seeb (lead LF-261222-03)`.
- Escape `&`, `"`, `<` and `>` inside attributes (`&amp;`, `&quot;`, `&lt;`, `&gt;`).
- Never make a button that sends, submits or publishes anything by itself. Buttons only ask Claude for the next step, and Claude still asks for a go-ahead where one is needed.

## 5. Widget template (fill the braces, drop blocks you don't need)

```html
<style>
[aria-pressed="true"]{background:var(--fill-ghost-selected)}
.evs-row{border-top:0.5px solid var(--border);padding:12px 0}
.evs-chip{flex-shrink:0;font-size:12px;padding:3px 10px;border-radius:var(--radius);white-space:nowrap}
.evs-acts{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.evs-acts button{font-size:13px}
</style>
<h2 class="sr-only">{One sentence: what this shows and the headline number}</h2>
<div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:0.5rem 0 1rem">
  <span style="display:flex;align-items:center;gap:8px;font-size:13px;color:var(--text-secondary)"><i class="ti ti-bolt" aria-hidden="true" style="font-size:18px;color:var(--text-accent)"></i>{Company} EV sales · {Dashboard name}</span>
  <span style="font-size:12px;color:var(--text-muted)">{Scope} · as of {DD Mon YYYY} · {n} sources</span>
</div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(140px,1fr));gap:12px;margin-bottom:1.5rem">
  <div style="background:var(--bg-neutral);border-radius:var(--radius);padding:1rem">
    <div style="font-size:13px;color:var(--text-secondary)">{Label}</div>
    <div style="font-size:24px;font-weight:500;font-variant-numeric:tabular-nums">{Value}</div>
    <div style="font-size:12px;color:var(--text-muted)">{Context}</div>
  </div>
</div>
<div style="margin-bottom:1.5rem">
  <div style="font-size:13px;color:var(--text-secondary);margin-bottom:8px">{Breakdown label}</div>
  <div style="display:grid;grid-template-columns:140px minmax(0,1fr) 64px;gap:6px 10px;align-items:center;font-size:13px">
    <span>{Name}</span>
    <div style="height:10px;background:var(--bg-neutral);border-radius:4px"><div style="width:{pct}%;height:10px;background:#257de0;border-radius:0 4px 4px 0"></div></div>
    <span style="text-align:right;font-variant-numeric:tabular-nums">{n}</span>
  </div>
</div>
<div role="group" aria-label="Filter rows" style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:4px">
  <button data-filter="all" aria-pressed="true">All</button>
  <button data-filter="{tag}" aria-pressed="false">{Tag label}</button>
</div>
<div class="evs-row" data-row data-tags="{tag1 tag2}">
  <div style="display:flex;justify-content:space-between;gap:12px;align-items:flex-start">
    <div style="min-width:0">
      <div style="font-size:15px;font-weight:500">{Name}</div>
      <div style="font-size:13px;color:var(--text-secondary)"><span style="background:var(--bg-neutral);border-radius:4px;padding:1px 6px;font-size:12px">{Segment}</span> {Place} · {One-line signal, 15 words max} · <a href="{url}">source</a></div>
    </div>
    <span class="evs-chip" style="background:var(--bg-success);color:var(--text-success)"><i class="ti ti-flame" aria-hidden="true"></i> {Hot 82}</span>
  </div>
  <div class="evs-acts">
    <button data-prompt="{Self-contained prompt}">{Verb} ↗</button>
  </div>
</div>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:1.5rem;padding-top:1rem;border-top:0.5px solid var(--border)">
  <button data-prompt="{Main next step}" style="background:var(--fill-primary);color:var(--on-primary);border-color:transparent">{Main action} ↗</button>
  <button data-prompt="{Other step}">{Other action} ↗</button>
</div>
<p id="act-status" aria-live="polite" aria-atomic="true" style="font-size:12px;color:var(--text-muted);margin:8px 0 0;min-height:16px"></p>
<div style="font-size:12px;color:var(--text-muted)">Sources: <a href="{url1}">1</a> · <a href="{url2}">2</a></div>
<script>
(function(){
  var st=document.getElementById('act-status');
  function act(t){
    if(typeof sendPrompt==='function'){sendPrompt(t);return;}
    if(navigator.clipboard){navigator.clipboard.writeText(t).then(function(){st.textContent='Copied. Paste it into Claude to run this step.';},function(){st.textContent=t;});}else{st.textContent=t;}
  }
  document.querySelectorAll('[data-prompt]').forEach(function(b){b.addEventListener('click',function(){act(b.getAttribute('data-prompt'));});});
  var fb=document.querySelectorAll('[data-filter]');
  fb.forEach(function(b){b.addEventListener('click',function(){
    var f=b.getAttribute('data-filter');
    fb.forEach(function(x){x.setAttribute('aria-pressed',x===b?'true':'false');});
    document.querySelectorAll('[data-row]').forEach(function(r){r.hidden=!(f==='all'||(' '+r.getAttribute('data-tags')+' ').indexOf(' '+f+' ')>-1);});
  });});
})();
</script>
```

Chip swaps: Warm uses `--bg-warning`/`--text-warning` with `ti-clock`; overdue or closing ≤7 days uses `--bg-danger`/`--text-danger` with `ti-alert-triangle`; Cool uses `--bg-neutral`/`--text-secondary` with `ti-point`.

## 6. File-mode shell

Use the same markup inside this shell. It defines the variables the widget host normally provides.

```html
<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{Company} EV sales – {dashboard name} – {date}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/@tabler/icons-webfont@3/dist/tabler-icons.min.css">
<style>
:root{--text-primary:#1a1a1a;--text-secondary:#666;--text-muted:#878787;--text-accent:#185FA5;--text-success:#27500A;--text-warning:#854F0B;--text-danger:#A32D2D;--bg-neutral:#f2f2f0;--bg-success:#EAF3DE;--bg-warning:#FAEEDA;--bg-danger:#FCEBEB;--border:rgba(11,11,11,.10);--border-strong:rgba(11,11,11,.22);--fill-primary:#191919;--on-primary:#fff;--fill-ghost-selected:rgba(0,0,0,.08);--radius:8px}
body{font-family:Arial,Helvetica,sans-serif;color:var(--text-primary);max-width:960px;margin:24px auto;padding:0 16px;line-height:1.5}
button{font:inherit;font-size:13px;padding:6px 12px;border-radius:var(--radius);border:0.5px solid var(--border-strong);background:transparent;color:var(--text-primary);cursor:pointer}
button:hover{background:rgba(0,0,0,.05)}
a{color:var(--text-accent)}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
</style></head><body>
{dashboard markup from section 5}
</body></html>
```

## 7. After the dashboard

In the reply, add 2–4 sentences: the headline insight, anything that couldn't be checked, and the single most useful next step. Don't repeat the rows or numbers already on the dashboard.
