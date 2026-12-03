"""Render a standalone project header and workflow from a KIS v0.1 manifest."""
import argparse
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
nav a{display:block;padding:8px;color:#d3dfee;text-decoration:none}nav a:hover,.step:hover{background:#2a4370}
dl{display:flex;flex-wrap:wrap;gap:20px 36px}dt{color:#a9c9ed}dd{margin:3px 0}p{color:#d3dfee}
@media(max-width:650px){.project{display:none}}
@media(max-width:500px){.track{display:block}.track li{display:block}
.track li+li:before{content:"↓";display:block;padding-left:20px}.step{gap:2px}.playbook{min-height:112px}}
"""

SCRIPT = """
const drawer = document.querySelector('#drawer');
const menu = document.querySelector('#menu');
const buttons = drawer.querySelectorAll('[data-view]');
function selectView(view) {
  for (const key of ['flow','info']) document.getElementById(key).hidden = key !== view;
  for (const button of buttons) button.setAttribute('aria-pressed',String(button.dataset.view === view));
  drawer.querySelector('nav').hidden = view !== 'flow';
}
menu.onclick = () => drawer.showModal();
document.querySelector('#close').onclick = () => drawer.close();
drawer.onclick = event => {
  if (event.target === drawer && event.clientX >= drawer.getBoundingClientRect().right) drawer.close();
};
for (const button of buttons) button.onclick = () => {
  selectView(button.dataset.view);
  drawer.close();
  window.scrollTo(0,0);
};
drawer.querySelector('nav').onclick = event => {
  if (event.target.closest('a')) drawer.close();
};
"""


def render(root):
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

    steps = []
    notes = []
    navigation = []
    for key, n in nodes.items():
        target = "node-" + escape(key)
        name = escape(n.get("name"))
        kind = escape(n.get("kind"))
        review = reasons(n)
        badge = '<span class="badge review">Needs review</span>' if review else (
            f'<span class="badge">{state(n)}</span>')
        steps.append(f'<li><a class="step {kind}" href="#{target}"><small>{kind}</small>'
                     f'<strong>{name}</strong>{badge}</a></li>')
        navigation.append(f'<a href="#{target}">{name}</a>')
        caption = state(n)
        basis = n.find(NS + "state")
        if basis is not None:
            caption += " · " + escape(basis.get("basis", "unknown"))
        if review:
            caption = "Needs review · previously " + caption
        labels = [escape(t.text) for t in n.findall(NS + "label") if t.text]
        detail = [n.findtext(NS + "summary"), *review]
        notes.append(f'<article id="{target}" tabindex="-1"><small>{kind}</small><h3>{name}</h3>'
                     f'<p>{" · ".join([caption, *labels])}</p>'
                     + "".join(f"<p>{escape(line)}</p>" for line in detail if line) + "</article>")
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
<nav aria-label="Workflow entries">{''.join(navigation)}</nav></dialog>
<main><section id="info" hidden><small>Project info</small><h1>{title}</h1>
<p>{escape(project.get('description',''))}</p><dl>{fields}</dl></section>
<section id="flow"><h1>Playbook workflow</h1>
<ol class="track" aria-label="Workflow in playbook order">{''.join(steps)}</ol>
{''.join(notes) or 'No playbooks or milestones recorded.'}</section></main>
<script>{SCRIPT}</script></html>"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(render(ET.parse(args.manifest).getroot()), encoding="utf-8")
