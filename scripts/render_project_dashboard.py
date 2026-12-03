"""Render a standalone project header and workflow from a KIS v0.1 manifest."""
import argparse
import csv
import json
from collections import Counter
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

NS = "{urn:kis:project-state:0.1}"

STYLE = """
:root{color-scheme:dark;--bg:#111d33;--panel:#203556;--border:#6283b3;--accent:#42c9b2}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:white;font:16px/1.5 system-ui,sans-serif}
header{display:flex;align-items:center;gap:16px;padding:14px 4vw;border-bottom:1px solid var(--border)}
header b,small{color:var(--accent)}header span{color:#d3dfee}.project{margin-left:auto}
button{font:inherit;color:inherit;cursor:pointer}button:focus-visible,a:focus-visible{outline:3px solid var(--accent)}
#menu,#close{background:var(--panel);border:1px solid var(--border);border-radius:8px;padding:6px 13px}
#menu{font-size:24px;line-height:1.2}main{max-width:1250px;margin:auto;padding:26px 4vw 60px}
h1{font-size:clamp(26px,4vw,38px);letter-spacing:-.03em;margin:0 0 18px}h3,p{margin:4px 0}
.track{display:flex;flex-wrap:wrap;align-items:stretch;row-gap:16px;list-style:none;padding:4px 3px 14px;margin:0 0 22px}
.track li{display:flex;flex:0 1 14rem;min-width:0;max-width:100%}.track li+li:before{content:"→";align-self:center;color:#96b9e7;padding:0 7px}
.step,article,dl{border:1px solid var(--border);border-radius:10px;background:var(--panel);padding:16px}
.step{display:flex;flex-direction:column;align-items:flex-start;gap:6px;width:100%;min-width:0;overflow-wrap:anywhere;color:white;text-decoration:none}
.step strong{margin-bottom:auto}.playbook{min-height:150px;border-top:3px solid var(--accent)}.milestone{align-self:center;padding:8px 12px;gap:2px;line-height:1.25;border-top:3px solid #79b9ff}
small,dt{font-size:12px;letter-spacing:.09em;text-transform:uppercase;font-weight:700}
.badge{background:#123a38;color:#8ee7d6;border-radius:20px;padding:2px 9px;font-size:14px}
.review{background:#453522;color:#f8d58f}article{margin:10px 0;scroll-margin:12px}article:target{border-color:var(--accent)}
dialog{position:fixed;inset:0 auto 0 0;margin:0;width:min(340px,95vw);height:100dvh;max-height:none;
background:#0f1b31;color:white;border:0;border-right:1px solid var(--border);padding:22px 14px}
dialog::backdrop{background:#050b16ab}.selector{display:flex;border:1px solid var(--border);border-radius:24px;padding:3px}
.selector button{flex:auto;border:0;background:transparent;border-radius:20px;padding:7px 8px;font-size:14px}
.selector button[aria-pressed=true]{background:#155d55;color:white}#close{margin:14px 0}
aside a,nav a{display:block;padding:8px;color:#d3dfee;text-decoration:none}nav a:hover,.step:hover{background:#2a4370}
dl{display:flex;flex-wrap:wrap;gap:20px 36px}dt{color:#a9c9ed}dd{margin:3px 0}p{color:#d3dfee}
@media(max-width:650px){.project{display:none}}
@media(max-width:500px){.track{display:block}.track li{display:block}
.track li+li:before{content:"↓";display:block;padding-left:20px}.step{gap:2px}.playbook{min-height:112px}}
"""

STYLE += """
body{height:100dvh;display:flex;flex-direction:column;overflow:hidden}
header,.pinned{flex:none}.pinned{background:#152640;border-bottom:1px solid var(--border);overflow:auto;max-height:38dvh;padding:10px 4vw}
.pinned .track{margin:0;padding-bottom:2px}.pinned dl{margin:0;padding:10px;background:transparent}
main{overflow:auto;width:100%;flex:1;margin:0 auto;min-height:0}.step.active{outline:2px solid var(--accent);outline-offset:-2px}
.track .step{cursor:pointer;text-align:left}.toc{display:block;margin:4px 0;width:100%;border:0;border-radius:8px;text-align:left;background:none;padding:9px 12px}
.toc b{color:var(--accent);font-size:13px;margin-right:10px}.toc.active,.toc:hover{background:#34528a;box-shadow:inset 3px 0 var(--accent)}
.subnav{border-left:1px solid var(--border);margin:4px 0 10px 22px}.subnav button{color:#d3dfee;font-size:14px}
.grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(180px,1fr);gap:16px}.panel{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:16px;overflow:auto}.panel h2{margin:0 0 12px;font-size:20px}
table{width:100%;border-collapse:collapse;text-align:left}td,th{vertical-align:top;padding:8px;border-bottom:1px solid #41597c;font-size:14px}th{color:#cfe2fb}
.charter td{white-space:pre-wrap}.charter th{width:32%}.section-row{background:#162942}
.chart{display:inline-grid;place-items:center;width:90px;height:90px;border-radius:50%;margin-right:16px;vertical-align:middle;color:white}
.chart b{display:grid;place-items:center;background:#203556;width:68px;height:68px;border-radius:50%}
@media(max-width:760px){.grid{grid-template-columns:1fr}.pinned{max-height:32dvh}}
[hidden]{display:none!important}
.play-detail{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:20px;margin-top:18px}
.play-detail ol{margin:0;padding-left:24px}.play-detail li{margin-bottom:8px}
.play-detail summary{display:block;cursor:pointer;border-radius:6px;padding:8px;list-style:none}
.play-detail summary::-webkit-details-marker{display:none}
.play-detail summary span{display:block;color:#d3dfee}
.play-detail details[open] summary,.play-detail summary:hover{background:#34528a}
.play-detail .panel{align-self:start}.play-detail h4{margin:12px 0 2px}
@media(max-width:760px){.play-detail{grid-template-columns:1fr}}
"""

SCRIPT = """
const drawer = document.querySelector('#drawer');
const main = document.querySelector('main');
document.querySelectorAll('.play-detail').forEach(layout => {
  const descriptions = [...layout.querySelectorAll('details')];
  const panels = [...layout.querySelectorAll('[data-step-panel]')];
  descriptions.forEach((description, index) => {
    description.querySelector('summary').onclick = event => {
      event.preventDefault();
      descriptions.forEach((item, i) => item.open = i === index);
      panels.forEach((panel, i) => panel.hidden = i !== index);
    };
  });
});
function openPage(id) {
  for (const page of main.children) page.hidden = page.id !== id;
  document.querySelectorAll('[data-page]').forEach(b => b.classList.toggle('active', b.dataset.page === id));
  main.scrollTop = 0;
}
document.querySelector('#menu').onclick = () => drawer.showModal();
document.querySelector('#close').onclick = () => drawer.close();
drawer.onclick = e => {
  if(e.target === drawer && e.clientX >= drawer.getBoundingClientRect().right) drawer.close();
};
document.querySelectorAll('[data-view]').forEach(button => button.onclick = () => {
  document.querySelectorAll('[data-header]').forEach(h => h.hidden = h.dataset.header !== button.dataset.view);
  document.querySelectorAll('[data-view]').forEach(b => b.setAttribute('aria-pressed', b === button));
  drawer.close();
});
document.querySelectorAll('[data-page]').forEach(button => button.onclick = () => {
  openPage(button.dataset.page);
  if(drawer.open) drawer.close();
  main.focus({preventScroll:true});
});
"""


def charter_table(path):
    if not path:
        return '<p>OIL Charter has not been supplied.</p>'
    if path.suffix.lower() == '.csv':
        with path.open(encoding='utf-8-sig', newline='') as stream:
            rows = list(csv.reader(stream))
    else:
        from openpyxl import load_workbook
        book = load_workbook(path, read_only=True, data_only=True)
        try:
            sheet = next((s for s in book if s.title.strip().upper() == 'CHARTER'), None)
            if sheet is None:
                raise ValueError('OIL workbook has no CHARTER tab')
            rows = list(sheet.values)
        finally:
            book.close()
    body = []
    sections = {'PROJECT CHARTER', 'CONTACTS', 'CODE ANALYSIS', 'PROJECT SCOPE', 'OTHER STUFF'}
    for row in rows:
        cells = [str(v).strip() if v is not None else '' for v in row]
        if not any(cells):
            continue
        label, *values = cells
        if label.upper() in sections and not any(values):
            body.append(f'<tr class="section-row"><th colspan="2">{escape(label)}</th></tr>')
        else:
            content = '<br>'.join(escape(v) for v in values if v) or '—'
            body.append(f'<tr><th>{escape(label)}</th><td>{content}</td></tr>')
    return '<table class="charter">' + ''.join(body) + '</table>'


def framework(root, nodes):
    rows = []
    for dep in root.findall(f'{NS}header/{NS}dependencies/*'):
        for tpl in dep.findall(f'{NS}templates/{NS}template'):
            versions = []
            for tag in ['starting', 'in-use', 'last-reconciled', 'domain-version']:
                obs = tpl.find(NS + tag)
                value = (obs.get('version') or (obs.get('commit') or '')[:8]) if obs is not None else ''
                versions.append('<td>' + escape(value or '—') + '</td>')
            rows.append('<tr><td>' + escape(tpl.get('name')) + '<br><small>' + escape(dep.get('name'))
                        + '</small></td>' + ''.join(versions) + '<td><button disabled>Open</button></td></tr>')
    attention = root.find(NS + 'attention')
    counts = Counter()
    if attention is not None:
        counts.update(x.get('kind').lower() for x in attention.findall(NS+'item') if x.get('open') in ('true','1'))
    tallies = ''.join(f'<p><strong>{counts[k] if attention is not None else "—"}</strong> {escape(k.upper() if k=="rfi" else k.title())}</p>'
                      for k in dict.fromkeys(['issue','rfi','punch',*counts]))
    decisions = {x.get('id'): x.get('status','').lower() for x in root.findall(f'{NS}acceptances/{NS}acceptance')}
    groups = []
    stopped = False
    for n in nodes.values():
        state = (n.findtext(NS+'state') or 'unknown').strip().lower().replace('-', ' ')
        if state == 'not run':
            stopped = True
        if n.get('kind') == 'playbook' or not groups:
            groups.append([n.get('name') if n.get('kind') == 'playbook' else 'Milestones',0,0])
        if n.get('kind') == 'milestone':
            groups[-1][2] += 1
            refs = n.findall(NS+'acceptance-ref')
            accepted = any(decisions.get(r.get('ref')) in ('accepted','accepted-with-exceptions') for r in refs)
            needs_review = any(r.get('review-needed') in ('true','1') for r in refs)
            if accepted and not needs_review and not stopped:
                groups[-1][1] += 1
    done = sum(g[1] for g in groups)
    total = sum(g[2] for g in groups)
    pct = round(100*done/total) if total else 0
    breakdown = ''.join(f'<p>{escape(name)} · {a}/{b} milestones</p>' for name,a,b in groups)
    return f"""<div class="grid"><div class="panel"><h2>Framework templates</h2><table>
<thead><tr><th>Template</th><th>Starting</th><th>In use</th><th>Last reconciled</th><th>Domain</th><th>File</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div><div class="panel"><h2>Open items recorded</h2>{tallies}</div>
<div class="panel"><h2>Milestone progress</h2><div class="chart" style="background:conic-gradient(#42c9b2 {pct}%,#465879 0)"><b>{str(pct)+"%" if total else "—"}</b></div>
<span>{done} of {total} milestones accepted toward progress</span>{breakdown}
<p>Current acceptances count up to the first Not Run step. Items awaiting acceptance review carry no completion credit.</p></div></div>"""


def playbook_detail(definition, steps, records):
    if not steps:
        return '<p>Step descriptions are unavailable for this playbook revision.</p>' + records
    entries = []
    panels = []
    for index, step in enumerate(steps):
        title = escape(step['title'])
        description = escape(step['description'])
        output = escape(step['output'])
        entries.append(f'<li><details{" open" if index == 0 else ""}><summary>'
                       f'<strong>{title}</strong><span>{description}</span></summary></details></li>')
        panels.append(f'<div data-step-panel{" hidden" if index else ""}><h3>{title}</h3>'
                      f'<h4>Expected output</h4><p>{output}</p>'
                      '<p>No project evidence recorded for this step.</p></div>')
    source = (f'<p><a href="{escape(definition, quote=True)}">Open pinned playbook</a></p>'
              if definition.startswith('https://') else '')
    return (f'<div class="play-detail"><ol>{"".join(entries)}</ol>'
            f'<aside class="panel">{"".join(panels)}'
            f'<h4>Playbook-level records</h4>{records or "<p>No records linked.</p>"}{source}</aside></div>')


def render(root, charter=None, playbooks=None):
    if root.tag != NS + "project-state" or root.get("schema-version") != "0.1":
        raise ValueError("Expected a KIS v0.1 project-state manifest")
    project = root.find(f"{NS}header/{NS}project")
    metadata = [("Project ID", project.get("id")), ("Owner", project.get("owner")),
                ("Location", project.get("location")), ("Manifest revision", root.get("revision")),
                ("Generated", root.get("generated-at"))]
    deps = root.find(f"{NS}header/{NS}dependencies")
    for label, tag in [("Core", "core"), ("Domains", "dependency")]:
        names = [d.get("name") for d in deps.findall(NS + tag)
                 if tag == "core" or d.get("kind") == "domain"]
        metadata.append((label, ", ".join(names)))
    fields = "".join(f"<div><dt>{key}</dt><dd>{escape(value)}</dd></div>"
                     for key, value in metadata if value)
    nodes = {n.get("id"): n for n in root.findall(f"{NS}workflow/{NS}node")
             if n.get("kind") in ("playbook", "milestone")}

    def state(n):
        return escape(n.findtext(NS + "state") or "Unknown")

    def reasons(n):
        return [r.get("review-reason") or "Acceptance requires review."
                for r in n.findall(NS + "acceptance-ref")
                if r.get("review-needed") in ("true", "1")]

    playbooks = playbooks or {}
    steps = []
    notes = []
    navigation = []
    for key, n in nodes.items():
        target = "node-" + escape(key)
        name = escape(n.get("name"))
        kind = escape(n.get("kind"))
        review = reasons(n)
        badge = '<span class="badge review">Needs Review</span>' if review else (
            f'<span class="badge">{state(n)}</span>')
        steps.append(f'<li><button class="step {kind}" data-page="{target}"><small>{kind}</small>'
                     f'<strong>{name}</strong>{badge}</button></li>')
        navigation.append(f'<button class="toc" data-page="{target}">{name}</button>')
        caption = state(n)
        basis = n.find(NS + "state")
        if basis is not None:
            caption += " · " + escape(basis.get("basis", "unknown"))
        if review:
            caption = "Needs Review · previously " + caption
        labels = [escape(t.text) for t in n.findall(NS + "label") if t.text]
        detail = [n.findtext(NS + "summary"), *review]
        if n.get('version'):
            detail.append('Playbook version ' + n.get('version'))
        for evidence in n.findall(NS+'evidence'):
            detail.append('Evidence · ' + ' · '.join(filter(None, (evidence.get('source-ref'),
                                          evidence.get('record'), evidence.get('revision')))))
        for link in root.findall(f'{NS}validations/{NS}link'):
            if link.get('to') == key:
                for check in root.findall(f'{NS}validations/{NS}validation'):
                    if check.get('id') == link.get('from'):
                        detail.append(check.get('name') + ' · ' + check.get('result')
                                      + (' · Needs Review' if check.get('review-needed') in ('true','1') else ''))
        records = "".join(f"<p>{escape(line)}</p>" for line in detail if line)
        if n.get('kind') == 'playbook':
            definition = n.get('definition', '')
            records = playbook_detail(definition, playbooks.get(definition, []), records)
        notes.append(f'<article id="{target}" hidden><small>{kind}</small><h3>{name}</h3>'
                     f'<p>{" · ".join([caption, *labels])}</p>{records}</article>')
    title = escape(project.get("name"))
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Project dashboard</title><style>{STYLE}</style>
<header><button id="menu" aria-label="Open dashboard navigation" aria-haspopup="dialog">⋮</button>
<b>KIS <span>/ Project dashboard</span></b><span class="project">{title}</span></header>
<dialog id="drawer" aria-label="Dashboard navigation">
<div class="selector" role="group" aria-label="Dashboard view">
<button data-view="info" aria-pressed="false">Project info</button>
<button data-view="flow" aria-pressed="true">Playbook workflow</button></div>
<button id="close" aria-label="Close navigation">Close ×</button>
<nav aria-label="Table of contents"><button class="toc" data-page="charter"><b>1</b>Project info</button>
<button class="toc active" data-page="framework"><b>2</b>Framework</button>
<div class="subnav">{''.join(navigation)}</div></nav></dialog>
<div class="pinned"><div data-header="info" hidden><strong>{title}</strong><dl>{fields}</dl></div>
<div data-header="flow"><ol class="track" aria-label="Playbook workflow">{''.join(steps)}</ol></div></div>
<main tabindex="-1"><section id="charter" hidden><h1>Project charter</h1>{charter_table(charter)}</section>
<section id="framework"><h1>Framework</h1>{framework(root,nodes)}</section>{''.join(notes)}</main>
<script>{SCRIPT}</script></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--oil", type=Path, help="OIL workbook or exported Charter CSV")
    parser.add_argument("--playbooks", type=Path, help="Step summaries keyed by pinned playbook URL")
    args = parser.parse_args()
    playbooks = json.loads(args.playbooks.read_text(encoding="utf-8")) if args.playbooks else None
    args.output.write_text(render(ET.parse(args.manifest).getroot(), args.oil, playbooks), encoding="utf-8")
