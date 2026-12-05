"""Render a standalone project header and workflow from a KIS v0.1 manifest."""
import argparse
import csv
import json
from collections import Counter
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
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
.track{display:flex;flex-wrap:wrap;align-items:stretch;gap:12px 26px;list-style:none;padding:4px 3px 14px 23px;margin:0 0 22px}
.track>li{display:flex;position:relative;flex:0 1 auto;width:fit-content;min-width:0;max-width:100%}
.track>li+li:before{content:"→";position:absolute;left:-20px;top:50%;transform:translateY(-50%);color:#96b9e7}
.step,article,dl{border:1px solid var(--border);border-radius:10px;background:var(--panel);padding:16px}
.step{display:flex;min-height:150px;flex-direction:column;align-items:flex-start;gap:6px;width:100%;min-width:0;overflow-wrap:anywhere;color:white;text-decoration:none}
.playbook-card{max-width:100%;border:1px solid var(--border);border-top:3px solid var(--accent);
border-radius:10px;background:var(--panel);overflow:hidden}
.playbook-card .step{min-height:0;border:0;border-radius:0;background:transparent}
.workflow-home{display:flex;flex-direction:column;align-items:flex-start;justify-content:center;gap:1px;line-height:1.15;
padding:4px 7px;border:1px solid #59769a;border-radius:10px;color:#edf5ff;background:#192b44;text-align:left}
.workflow-home.active,.workflow-home:hover{background:#253f62;border-color:#94badf}
.workflow-home strong{margin-bottom:7px}
.workflow-home span{font-size:13px;color:#d2e2f6}
.playbook-card .step:hover{background:#2a4370}
.playbook-card.not-run{background:#353a42;color:#fff}
.playbook-card.not-run{border-top-color:#7b8593}
.playbook-card.not-run .badge{background:#272b32;color:#fff}
.playbook-card.first-run .badge,.playbook-card.in-progress .badge{background:#185432;color:#e3ffed}
.playbook-card.first-run .badge,.playbook-card.in-progress .badge,
.milestone-row.first-run .milestone-dot,.milestone-row.in-progress .milestone-dot{
animation:status-pulse 2.4s ease-in-out 2}
@keyframes status-pulse{50%{box-shadow:0 0 0 4px #83eec15a}}
@media(prefers-reduced-motion:reduce){
.playbook-card .badge,.milestone-row .milestone-dot{animation:none!important}}
.bar-label{display:block;margin:0;padding:0 0 5px;font-size:12px;letter-spacing:.06em;color:#c5d9f6}
.project-header .bar-label{padding:6px 4vw 0}
.playbook-card{display:grid;grid-template-columns:auto minmax(0,max-content);align-content:start}
.playbook-card .step{grid-column:1/-1;padding:8px 10px 4px}
.playbook-card .status{grid-column:1;grid-row:2;align-self:start;justify-self:start;margin:4px 6px 8px 10px}
.playbook-card .milestone-list{grid-column:2;grid-row:2;min-width:0;padding:0 8px 8px}
.milestone-list{list-style:none;margin:0;padding:0 8px 8px}
.milestone-row{display:flex;align-items:baseline;gap:8px;width:100%;border:0;border-radius:5px;
background:transparent;padding:6px 8px;color:#ebf2fa;text-align:left;font-size:13px;overflow-wrap:anywhere}
.milestone-row:hover,.milestone-row.active{text-decoration:underline;text-underline-offset:3px}
.milestone-dot{width:8px;height:8px;border-radius:50%;background:var(--dot);flex:none;align-self:center}
small,dt{font-size:12px;letter-spacing:.09em;text-transform:uppercase;font-weight:700}
.badge{background:#123a38;color:#8ee7d6;border-radius:20px;padding:2px 9px;font-size:14px}
.badge.review{background:#f2ce54;color:#29230e}
.badge.impacted{background:#ef964b;color:#2f1d0e}
.badge.new-info{background:#72c8e9;color:#122c38}
article{margin:10px 0;scroll-margin:12px}article:target{border-color:var(--accent)}
dialog{position:fixed;inset:0 auto 0 0;margin:0;width:min(340px,95vw);height:100dvh;max-height:none;
background:#0f1b31;color:white;border:0;border-right:1px solid var(--border);padding:22px 14px}
dialog::backdrop{background:#050b16ab}#close{margin:0 0 14px}
aside a,nav a{display:block;padding:8px;color:#d3dfee;text-decoration:none}nav a:hover,.step:hover{background:#2a4370}
dl{display:flex;flex-wrap:wrap;gap:20px 36px}dt{color:#a9c9ed}dd{margin:3px 0}p{color:#d3dfee}
@media(max-width:650px){.project{display:none}}
@media(max-width:500px){.track{display:block;padding-left:3px}.track>li{display:block}
.track>li+li:before{content:"↓";position:static;transform:none;display:block;padding-left:20px}.step{gap:2px;min-height:112px}}
"""

STYLE += """
body{height:100dvh;display:flex;flex-direction:column;overflow:hidden}
header,.project-header,.pinned{flex:none}.pinned{background:#152640;border-bottom:1px solid var(--border);overflow:auto;max-height:38dvh;padding:10px 4vw}
.pinned .track{margin:0;padding-bottom:2px}.project-header dl{margin:0;padding:10px 4vw;border:0;border-radius:0;background:#152640;gap:4px 22px}.project-header,.pinned{border-bottom:1px solid var(--border)}
main{overflow:auto;width:100%;flex:1;margin:0 auto;min-height:0}.step.active{outline:2px solid var(--accent);outline-offset:-2px}
.track .step{cursor:pointer;text-align:left}.toc{display:block;margin:4px 0;width:100%;border:0;border-radius:8px;text-align:left;background:none;padding:9px 12px}
.toc b{color:var(--accent);font-size:13px;margin-right:10px}.toc.active,.toc:hover{background:#34528a;box-shadow:inset 3px 0 var(--accent)}
.subnav{border-left:1px solid var(--border);margin:4px 0 10px 22px}.subnav button{color:#d3dfee;font-size:14px}
.grid{display:grid;grid-template-columns:minmax(0,2fr) minmax(180px,1fr);gap:16px}.panel{background:var(--panel);border:1px solid var(--border);border-radius:12px;padding:16px;overflow:auto}.panel h2{margin:0 0 12px;font-size:20px}
table{width:100%;border-collapse:collapse;text-align:left}td,th{vertical-align:top;padding:8px;border-bottom:1px solid #41597c;font-size:14px}th{color:#cfe2fb}
.charter a{color:var(--accent)}.charter td{white-space:pre-wrap}.charter th{width:32%}.section-row{background:#162942}
.progress-layout{display:flex;flex-wrap:wrap;align-items:center;gap:16px}
.progress-donut{position:relative;display:grid;place-items:center;flex:0 1 176px;aspect-ratio:1}
.progress-donut span{position:absolute;inset:0;border-radius:50%;pointer-events:none}
.progress-rim{mask:radial-gradient(closest-side,transparent 66%,black 67% 99%,transparent 100%)}
.progress-band{mask:radial-gradient(closest-side,transparent 76%,black 77% 89%,transparent 90%)}
.progress-key{flex:1 1 15rem;list-style:none;margin:0;padding:0;min-width:0}
.progress-segment{display:grid;grid-template-columns:12px minmax(0,1fr);gap:2px 8px;align-items:center;width:100%;background:transparent;border:0;padding:6px;text-align:left}
.progress-segment:hover,.progress-segment.active,.progress-segment.segment-highlight{background:#2a4370}
.progress-segment.segment-highlight{box-shadow:inset 3px 0 #79b9ff;border-radius:4px}
.gauge-tooltip{position:fixed;z-index:10;pointer-events:none;max-width:min(240px,calc(100vw - 16px));
background:#111d33;border:1px solid #7190ba;border-radius:6px;padding:7px 10px;font-size:13px;box-shadow:0 4px 12px #0005}
.progress-segment strong{font-size:14px;overflow-wrap:anywhere}
.progress-segment small{grid-column:2;color:#d3dfee;letter-spacing:0;text-transform:none}
.progress-swatch{width:10px;height:10px;border-radius:50%;background:var(--progress-color);border:1px solid #6c82a3}
.progress-note{margin-top:12px;font-size:14px}
@media(max-width:760px){.grid{grid-template-columns:1fr}.pinned{max-height:32dvh}}
[hidden]{display:none!important}
.play-detail{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:20px;margin-top:18px}
.play-detail ol{margin:0;padding-left:24px}.play-detail li{margin-bottom:8px}
.play-detail summary{display:block;cursor:pointer;border-radius:6px;padding:8px;list-style:none}
.play-detail summary::-webkit-details-marker{display:none}
.play-detail summary span{display:block;color:#d3dfee}
.play-detail details[open] summary,.play-detail summary:hover{background:#34528a}
.play-detail .step-badges{display:flex;flex-wrap:wrap;gap:6px;margin:6px 0}.play-detail .step-badges span{display:inline-block;border:1px solid #8293ab;border-radius:12px;padding:1px 8px;font-size:12px}.play-detail .step-badges .step-active{color:#32f06b;border-color:#32f06b}.play-detail .step-badges .step-change{color:#efb17e}.play-detail .step-result{font-style:italic}.play-detail .panel{align-self:start}.play-detail h4{margin:12px 0 2px}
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
function gaugeAngle(x, y, radius) {
  const distance = Math.hypot(x, y) / radius;
  if (distance < .67 || distance >= 1) return null;
  const clockwise = Math.atan2(x, -y) * 180 / Math.PI;
  return (clockwise - 190 + 720) % 360;
}
document.querySelectorAll('.progress-layout').forEach(layout => {
  const gauge = layout.querySelector('.progress-donut');
  const tooltip = layout.querySelector('.gauge-tooltip');
  const legend = [...layout.querySelectorAll('.progress-segment')];
  const segments = JSON.parse(gauge.dataset.segments);
  let highlighted = null;

  function showSegment(event) {
    const rect = gauge.getBoundingClientRect();
    const angle = gaugeAngle(event.clientX - rect.left - rect.width / 2,
                             event.clientY - rect.top - rect.height / 2, rect.width / 2);
    const segment = angle === null ? null : segments.find(({start, end}) => angle >= start && angle < end);
    const next = segment ? legend[segment.legend] : null;
    if (next !== highlighted) {
      highlighted?.classList.remove('segment-highlight');
      next?.classList.add('segment-highlight');
      highlighted = next;
    }
    tooltip.hidden = !next;
    if (!next) return;

    tooltip.textContent = next.dataset.tooltip;
    tooltip.style.left = Math.max(8, Math.min(event.clientX + 12, innerWidth - tooltip.offsetWidth - 8)) + 'px';
    const below = event.clientY + 12;
    tooltip.style.top = (below + tooltip.offsetHeight < innerHeight - 8
      ? below : Math.max(8, event.clientY - tooltip.offsetHeight - 12)) + 'px';
  }
  function clearSegment() {
    highlighted?.classList.remove('segment-highlight');
    highlighted = null;
    tooltip.hidden = true;
  }
  gauge.addEventListener('pointermove', showSegment);
  gauge.addEventListener('pointerleave', clearSegment);
  gauge.addEventListener('pointercancel', clearSegment);
});
function openPage(id) {
  for (const page of main.children) page.hidden = page.id !== id;
  document.querySelectorAll('[data-page]').forEach(b => b.classList.toggle('active', b.dataset.page === id));
  document.querySelector('#workflow').hidden = id === 'charter';
  main.scrollTop = 0;
}
document.querySelector('#menu').onclick = () => drawer.showModal();
document.querySelector('#close').onclick = () => drawer.close();
drawer.onclick = e => {
  if(e.target === drawer && e.clientX >= drawer.getBoundingClientRect().right) drawer.close();
};
document.querySelectorAll('[data-page]').forEach(button => button.onclick = () => {
  openPage(button.dataset.page);
  if(drawer.open) drawer.close();
  main.focus({preventScroll:true});
});
"""


def charter_link(label, value, target=None):
    if label.upper() in {'MAP LINK', 'SLACK CHANNEL LINK'}:
        url = target or value
        try:
            parsed = urlsplit(url)
            if parsed.scheme in {'http', 'https'} and parsed.hostname:
                return f'<a href="{escape(url, quote=True)}">{escape(value)}</a>'
        except ValueError:
            pass
    return escape(value)


def charter_table(path):
    if not path:
        return '<p>Engineering Data Register (EDR) Charter has not been supplied.</p>'
    links = {}
    if path.suffix.lower() == '.csv':
        with path.open(encoding='utf-8-sig', newline='') as stream:
            rows = list(csv.reader(stream))
    else:
        from openpyxl import load_workbook
        book = load_workbook(path, data_only=True)
        try:
            sheet = next((s for s in book if s.title.strip().upper() == 'CHARTER'), None)
            if sheet is None:
                raise ValueError('OIL workbook has no CHARTER tab')
            # Use populated cells so formatted blank columns do not expand the Charter.
            populated = [cell for cell in sheet._cells.values() if cell.value is not None]
            width = max((cell.column for cell in populated), default=1)
            height = max((cell.row for cell in populated), default=0)
            rows = sheet.iter_rows(max_row=height, max_col=width, values_only=True) if height else ()
            rows = list(rows)
            links = {(cell.row, cell.column): cell.hyperlink.target
                     for cell in populated if cell.hyperlink}
        finally:
            book.close()
    body = []
    sections = {'PROJECT CHARTER', 'CONTACTS', 'STAKEHOLDER', 'STAKEHOLDERS',
                'CODE ANALYSIS', 'PROJECT SCOPE', 'OTHER STUFF'}
    for row_number, row in enumerate(rows, 1):
        cells = [str(v).strip() if v is not None else '' for v in row]
        if not any(cells):
            continue
        label, *values = cells
        if label.upper() in sections and not any(values):
            body.append(f'<tr class="section-row"><th colspan="2">{escape(label)}</th></tr>')
        else:
            content = '<br>'.join(charter_link(label, value, links.get((row_number, column)))
                                  for column, value in enumerate(values, 2) if value) or '—'
            body.append(f'<tr><th>{escape(label)}</th><td>{content}</td></tr>')
    return '<table class="charter">' + ''.join(body) + '</table>'


def manifest_charter(root, project_root):
    """Resolve the registered charter workbook or CSV in the project workspace."""
    project = root.find(f'{NS}header/{NS}project')
    reference = project.get('charter-source-ref')
    if not reference:
        return None
    matches = [source for source in root.findall(f'{NS}sources/{NS}file')
               if source.get('id') == reference]
    if len(matches) != 1:
        raise ValueError('Charter source reference must identify one registered file')
    location = matches[0].get('location', '')
    if not location or '://' in location:
        raise ValueError('Charter source needs a local project file location')
    return project_root / location


def acceptance_under_review(node):
    return any(ref.get('review-needed') in ('true', '1')
               for ref in node.findall(NS + 'acceptance-ref'))


def workflow_state(node):
    state = (node.findtext(NS + 'state') or 'Unknown').strip() or 'Unknown'
    return 'In Progress' if state.lower() == 'running' else state


def display_state(node):
    change = node.find(NS + 'change')
    if change is not None:
        return change.get('status')
    return 'Needs Review' if acceptance_under_review(node) else workflow_state(node)


def group_milestones(root, nodes):
    playbooks = {key: [] for key, node in nodes.items() if node.get('kind') == 'playbook'}
    milestones = {key for key in nodes if key not in playbooks}
    owners = {}
    for link in root.findall(f'{NS}workflow/{NS}link'):
        source, target = link.get('from'), link.get('to')
        if link.get('relationship') == 'supports' and source in playbooks and target in milestones:
            owners.setdefault(target, source)

    preceding = None
    ungrouped = []
    for key in nodes:
        if key in playbooks:
            preceding = key
        elif owner := owners.get(key, preceding):
            playbooks[owner].append(key)
        else:
            ungrouped.append(key)

    return playbooks, ungrouped


def gauge_sections(root, nodes):
    """Assign angular widths in clockwise reading order."""
    sweep = 340
    playbooks, ungrouped = group_milestones(root, nodes)
    if not playbooks:
        return [(key, sweep / len(ungrouped)) for key in ungrouped]

    milestones = [key for key in nodes if key not in playbooks]
    milestone_width = min(12, sweep / (2 * len(milestones))) if milestones else 12
    playbook_width = (sweep - len(milestones) * milestone_width) / len(playbooks)
    sections = [(key, milestone_width) for key in ungrouped]
    for key, children in playbooks.items():
        share = playbook_width / (len(children) + 1)
        sections.append((key, share))
        for milestone in children:
            sections.extend(((milestone, milestone_width), (key, share)))
    return sections


def workflow_cards(root, nodes):
    playbooks, ungrouped = group_milestones(root, nodes)
    dot_colors = {'accepted': '#239947', 'accepted with exceptions': '#239947', 'validated': '#239947',
                  'needs review': '#f2ce54', 'impacted': '#ef964b', 'new info': '#72c8e9',
                  'first run': '#32f06b', 'in progress': '#32f06b',
                  'rejected': '#ea7078', 'blocked': '#ea7078', 'proposed': '#af9ae7'}

    bar_states = {'not run': ' not-run', 'first run': ' first-run', 'in progress': ' in-progress'}

    def milestone_list(keys):
        rows = []
        for key in keys:
            node = nodes[key]
            status = display_state(node)
            normalized = status.lower().replace('-', ' ')
            color = dot_colors.get(normalized, '#8a98ab')
            style = bar_states.get(normalized, '')
            name = escape(node.get('name'))
            label = f'Milestone: {name} · {escape(status)}'
            rows.append(f'<li><button class="milestone-row{style}" data-page="node-{escape(key)}" '
                        f'aria-label="{label}" title="{label}">'
                        f'<span class="milestone-dot" style="--dot:{color}" aria-hidden="true"></span>{name}</button></li>')
        return '<ul class="milestone-list">' + ''.join(rows) + '</ul>' if rows else ''

    milestones = len(ungrouped) + sum(len(children) for children in playbooks.values())
    counts = (f'<span>{len(playbooks)} playbook{"s" if len(playbooks) != 1 else ""}</span>'
              f'<span>{milestones} milestone{"s" if milestones != 1 else ""}</span>')
    cards = [f'<li><button class="workflow-home active" data-page="framework" title="Framework Overview">'
             f'<strong>WORKFLOW</strong>{counts}</button></li>']
    for key, children in playbooks.items():
        node = nodes[key]
        status = display_state(node)
        badge_class = 'badge' + {'Needs Review': ' review', 'Impacted': ' impacted',
                                 'New Info': ' new-info'}.get(status, '')
        style = bar_states.get(status.lower().replace('-', ' '), '')
        cards.append(f'<li><div class="playbook-card{style}"><button class="step" data-page="node-{escape(key)}">'
                     f'<strong>{escape(node.get("name"))}</strong></button>'
                     f'<span class="{badge_class} status">{escape(status)}</span>'
                     f'{milestone_list(children)}</div></li>')
    return (f'<ol class="track">{"".join(cards)}</ol>'
            + ('<p>Milestones without a playbook</p>' + milestone_list(ungrouped) if ungrouped else ''))


def progress_donut(root, nodes):
    track = '#314468'
    active = (track, '#32f06b')
    colors = {
        'first run': active,
        'in progress': active,
        'validated': ('#32f06b', '#32f06b'),
        'accepted': ('#239947', '#239947'),
    }
    if not nodes:
        return '<p>No playbooks or milestones recorded.</p>'

    sections = gauge_sections(root, nodes)
    segments = []
    state_colors = {}
    legend_order = dict.fromkeys(key for key, _ in sections)
    legend_indexes = {key: index for index, key in enumerate(legend_order)}
    for key in legend_order:
        node = nodes[key]
        state = display_state(node)
        normalized = state.lower().replace('-', ' ')
        color_key = 'accepted' if normalized == 'accepted with exceptions' else normalized
        rim, band = colors.get(color_key, (track, track))
        # Blend 70% status color with 30% light neutral for a bright translucent tint.
        status_rims = {'needs review': '#f1d984', 'impacted': '#eeb17e', 'new info': '#97d4ed'}
        if normalized in status_rims:
            prior = workflow_state(node).lower().replace('-', ' ')
            prior = 'accepted' if prior == 'accepted with exceptions' else prior
            _, band = colors.get(prior, (track, track))
            rim = status_rims[normalized]
        state_colors[key] = (rim, band)
        badge = escape(state)
        if state != workflow_state(node):
            badge += ' · Previously ' + escape(workflow_state(node))
        name = escape(node.get('name'))
        prefix = 'Milestone: ' if node.get('kind') == 'milestone' else ''
        segments.append(
            f'<li><button class="progress-segment" data-page="node-{escape(key)}" data-tooltip="{prefix}{name} · {badge}">'
            f'<span class="progress-swatch" style="--progress-color:{band}" aria-hidden="true"></span>'
            f'<strong>{name}</strong><small>{badge}</small></button></li>')

    rims = []
    bands = []
    hit_regions = []
    start = 0
    # Start 10° left of bottom and sweep clockwise to 10° right of bottom.
    for key, width in sections:
        end = start + width
        gap = min(1.5, width / 8) if start else 0
        hit_regions.append({'start': start + gap, 'end': min(end, 340), 'legend': legend_indexes[key]})
        for stops, color in zip((rims, bands), state_colors[key]):
            if gap:
                stops.append(f'transparent {start:.6f}deg {start+gap:.6f}deg')
            stops.append(f'{color} {start+gap:.6f}deg {end:.6f}deg')
        start = end
    for stops in (rims, bands):
        stops.append('transparent 340deg 360deg')

    note = ('<p class="progress-note">Muted outer strips show review or change status. '
            'Center strips retain recorded progress.</p>'
            if any(display_state(n) in ('Needs Review', 'Impacted', 'New Info') for n in nodes.values()) else '')
    regions = escape(json.dumps(hit_regions), quote=True)
    return (
        f'<div class="progress-layout"><div class="progress-donut" aria-hidden="true" data-segments="{regions}">'
        f'<span class="progress-rim" style="background:conic-gradient(from 190deg, {",".join(rims)})"></span>'
        f'<span class="progress-band" style="background:conic-gradient(from 190deg, {",".join(bands)})"></span>'
        f'</div><div class="gauge-tooltip" aria-hidden="true" hidden></div><ol class="progress-key" aria-label="Workflow progress, clockwise from the lower left">'
        f'{"".join(segments)}</ol></div>{note}')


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
    reconciliation = root.find(NS + 'reconciliation')
    freshness = ''
    if reconciliation is not None:
        freshness = ('<div class="panel"><h2>Reconciliation</h2><p>'
                     + escape(reconciliation.get('status', 'unknown')) + ' · '
                     + escape(reconciliation.get('checked-at', 'Unknown time')) + '</p>'
                     + ''.join('<p>' + escape(item.text or '') + '</p>' for item in reconciliation)
                     + '</div>')
    return freshness + f"""<div class="grid"><div class="panel"><h2>Framework templates</h2><table>
<thead><tr><th>Template</th><th>Starting</th><th>In use</th><th>Last reconciled</th><th>Domain</th><th>File</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div><div class="panel"><h2>Open items recorded</h2>{tallies}</div>
<div class="panel"><h2>Workflow progress</h2>{progress_donut(root, nodes)}</div></div>"""


def playbook_detail(definition, steps, records, node=None):
    """Join project states to definition steps by local ID, never list position."""
    states = list(node.findall(f'{NS}steps/{NS}step')) if node is not None else []
    indexed = {step.get('id'): step for step in states}
    if len(indexed) != len(states):
        raise ValueError('Duplicate project step ID in one playbook')
    ids = [step.get('id') for step in steps if step.get('id')]
    if len(set(ids)) != len(ids):
        raise ValueError('Duplicate definition step ID in one playbook')
    rows = [(step, indexed.get(step.get('id'))) for step in steps]
    rows += [({'id': step.get('id'), 'title': step.get('name') or step.get('id'),
               'description': 'Definition mapping needs review.'}, step)
             for step in states if step.get('id') not in ids]
    if not rows:
        return '<p>Step descriptions are unavailable for this playbook revision.</p>' + records
    active_index = next((i for i, (_, st) in enumerate(rows)
                         if st is not None and st.get('active') in ('true', '1')), 0)
    entries, panels = [], []
    for index, (step, recorded) in enumerate(rows):
        title = escape(step.get('title', step.get('id', 'Unnamed step')))
        identifier = escape(step.get('id', ''))
        title = (identifier + ' · ' + title) if identifier else title
        description = escape(step.get('description', 'Description not supplied.'))
        output = escape(step.get('output', 'Expected output not supplied.'))
        criterion = escape(step.get('satisfied_by', 'Satisfaction criteria not supplied for this revision.'))
        state = recorded.find(NS + 'state') if recorded is not None else None
        status = (state.text or '').strip() if state is not None else ''
        label = escape(status or 'Not recorded')
        result = escape(recorded.findtext(NS + 'result') or '') if recorded is not None else ''
        active = recorded is not None and recorded.get('active') in ('true', '1')
        change = recorded.find(NS + 'change') if recorded is not None else None
        badges = f'<span class="step-status">{label}</span>'
        if active:
            badges += '<span class="step-active">Active now</span>'
        if change is not None:
            badges += '<span class="step-change">' + escape(change.get('status', '')) + '</span>'
        entries.append(f'<li><details{ " open" if index == active_index else ""}>'
                       f'<summary><strong>{title}</strong><span>{description}</span>'
                       f'<span class="step-badges">{badges}</span>'
                       + (f'<span class="step-result">{result}</span>' if result else '')
                       + '</summary></details></li>')
        details = f'<h4>What satisfies this step</h4><p>{criterion}</p><h4>Expected output</h4><p>{output}</p>'
        details += '<h4>Current disposition</h4><p>' + label + (' · Active now' if active else '') + '</p>'
        details += '<p>' + (result or 'No short result recorded.') + '</p>'
        if state is not None:
            attribution = ' · '.join(filter(None, (state.get('basis'), state.get('by'), state.get('as-of'))))
            details += '<p>' + escape(attribution) + '</p>'
        if change is not None:
            details += '<p>' + escape(change.get('status', '') + ' · ' + change.get('reason', '')) + '</p>'
        evidence = recorded.findall(NS + 'evidence') if recorded is not None else []
        for item in evidence:
            details += '<p>Evidence · ' + escape(' · '.join(filter(None, (
                item.get('source-ref'), item.get('record'), item.get('revision'), item.get('note'))))) + '</p>'
        if not evidence:
            details += '<p>No step evidence references recorded.</p>'
        panels.append(f'<div data-step-panel{ " hidden" if index != active_index else ""}>'
                      f'<h3>{title}</h3>{details}</div>')
    source = (f'<p><a href="{escape(definition, quote=True)}">Open pinned playbook</a></p>'
              if definition.startswith('https://') else '')
    return (f'<div class="play-detail"><ol>{"".join(entries)}</ol>'
            f'<aside class="panel">{"".join(panels)}'
            f'<h4>Playbook-level records</h4>{records or "<p>No records linked.</p>"}{source}</aside></div>')


def render(root, charter=None, playbooks=None, charter_error=None):
    if root.tag != NS + "project-state" or root.get("schema-version") != "0.1":
        raise ValueError("Expected a KIS v0.1 project-state manifest")
    project = root.find(f"{NS}header/{NS}project")
    metadata = [("Project", project.get("name")), ("Project ID", project.get("id")), ("Owner", project.get("owner")),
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
        return escape(workflow_state(n))

    def reasons(n):
        return [r.get("review-reason") or "Acceptance requires review."
                for r in n.findall(NS + "acceptance-ref")
                if r.get("review-needed") in ("true", "1")]

    playbooks = playbooks or {}
    notes = []
    navigation = []
    for key, n in nodes.items():
        target = "node-" + escape(key)
        name = escape(n.get("name"))
        kind = escape(n.get("kind"))
        review = reasons(n)
        change = n.find(NS + 'change')
        navigation.append(f'<button class="toc" data-page="{target}">{name}</button>')
        caption = state(n)
        basis = n.find(NS + "state")
        if basis is not None:
            caption += " · " + escape(basis.get("basis", "unknown"))
        if display_state(n) != workflow_state(n):
            caption = escape(display_state(n)) + " · previously " + caption
        labels = [escape(t.text) for t in n.findall(NS + "label") if t.text]
        detail = [n.findtext(NS + "summary"), *review]
        if change is not None:
            detail.append(change.get('reason'))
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
            records = playbook_detail(definition, playbooks.get(definition, []), records, n)
        notes.append(f'<article id="{target}" hidden><small>{kind}</small><h3>{name}</h3>'
                     f'<p>{" · ".join([caption, *labels])}</p>{records}</article>')
    title = escape(project.get("name"))
    charter_html = ('<p>' + escape(charter_error) + '</p>') if charter_error else charter_table(charter)
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Project dashboard</title><style>{STYLE}</style>
<header><button id="menu" aria-label="Open dashboard navigation" aria-haspopup="dialog">⋮</button>
<b>KIS <span>/ Project dashboard</span></b></header>
<dialog id="drawer" aria-label="Dashboard navigation">
<button id="close" aria-label="Close navigation">Close ×</button>
<nav aria-label="Table of contents"><button class="toc" data-page="charter"><b>1</b>Project info</button>
<button class="toc active" data-page="framework"><b>2</b>Framework</button>
<div class="subnav">{''.join(navigation)}</div></nav></dialog>
<section class="project-header" aria-labelledby="info-bar-label"><h2 class="bar-label" id="info-bar-label">Info Bar</h2><dl>{fields}</dl></section>
<section class="pinned" id="workflow" aria-labelledby="playbook-bar-label">
<h2 class="bar-label" id="playbook-bar-label">Playbook Bar</h2>
{workflow_cards(root, nodes)}</section>
<main tabindex="-1"><section id="charter" hidden><h1>Project charter</h1>{charter_html}</section>
<section id="framework"><h1>Framework</h1>{framework(root,nodes)}</section>{''.join(notes)}</main>
<script>{SCRIPT}</script></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--project-root", type=Path, help="Root for registered source paths; defaults to manifest directory")
    parser.add_argument("--edr", "--oil", dest="edr", type=Path, help="EDR workbook or exported Charter CSV (legacy --oil supported)")
    parser.add_argument("--playbooks", type=Path, help="Step summaries keyed by pinned playbook URL")
    args = parser.parse_args()
    playbooks = json.loads(args.playbooks.read_text(encoding="utf-8")) if args.playbooks else None
    root = ET.parse(args.manifest).getroot()
    charter = args.edr or manifest_charter(root, args.project_root or args.manifest.parent)
    args.output.write_text(render(root, charter, playbooks), encoding="utf-8")
