"""Render a standalone project header and workflow from a KIS v0.1 manifest."""
import argparse
from html import escape
from pathlib import Path
import xml.etree.ElementTree as ET

NS = "{urn:kis:project-state:0.1}"

STYLE = """
* {box-sizing:border-box}
body {margin:0;background:#f4f6f5;color:#172837;font:16px/1.5 Inter,system-ui,sans-serif}
main {max-width:1080px;margin:auto;padding:42px 5vw 70px}
header {background:#112435;color:#edf7f6;border-top:5px solid #42c9b2}
header>div {max-width:1080px;margin:auto;padding:32px 5vw}
h1,h2,h3,p {margin:0}
h1 {font-size:clamp(1.8rem,5vw,3.2rem);letter-spacing:-.045em;margin:.3em 0 .15em}
h2 {font-size:1.45rem;letter-spacing:-.035em;margin-bottom:16px}
h3 {font-size:1.05rem}
.brand,small,dt {font-size:.73rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase}
.brand {color:#70dec9} header p {color:#c5d5db}
dl {display:flex;flex-wrap:wrap;gap:16px 32px;border-top:1px solid #3c515e;padding-top:16px;margin:22px 0 0}
dt {color:#abc0cc} dd {margin:3px 0 0}
section+section {margin-top:38px}
.edge {display:grid;grid-template-columns:1fr 110px 1fr;align-items:center;margin:10px 0}
.card,article {background:white;border:1px solid #ccd8db;border-radius:7px;padding:14px 18px;overflow-wrap:anywhere}
.card {border-left:4px solid #377771}.card small {display:block;color:#546a77}
.card a {color:inherit;font-weight:650}
.arrow {text-align:center;color:#426269;font-size:.82rem}.arrow b {display:block;font-size:1.3rem;line-height:1}
.badge {display:inline-block;border-radius:4px;padding:2px 8px;background:#e3eeed;color:#235750;font-size:.83rem}
.review {background:#fff0c8;color:#734b06}
article+article {margin-top:8px} article p {margin-top:5px} article:target {outline:2px solid #377771}
@media(max-width:600px){.edge{grid-template-columns:1fr}.arrow b{transform:rotate(90deg)}.arrow{padding:4px}.card{padding:10px 14px}}
@media print{main,header>div{padding:12px}header{color:#172837;background:white}header p,dt,.brand{color:#345}.edge,article{break-inside:avoid}}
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

    def card(n):
        node_id = escape(n.get("id"))
        badge = '<span class="badge review">Needs review</span>' if reasons(n) else (
            f'<span class="badge">{state(n)}</span>')
        return (f'<div class="card"><small>{escape(n.get("kind"))}</small>'
                f'<a href="#node-{node_id}">{escape(n.get("name"))}</a><br>{badge}</div>')

    diagram = []
    linked = set()
    for link in root.findall(f"{NS}workflow/{NS}link"):
        start, end = link.get("from"), link.get("to")
        if start in nodes and end in nodes:
            linked.update([start, end])
            diagram.append(f'<div class="edge">{card(nodes[start])}<div class="arrow">'
                           f'{escape(link.get("relationship"))}<b>→</b></div>{card(nodes[end])}</div>')
    diagram.extend(card(n) for key, n in nodes.items() if key not in linked)
    notes = []
    for key, n in nodes.items():
        basis = n.find(NS + "state")
        caption = state(n)
        if basis is not None:
            caption += " · " + escape(basis.get("basis", "unknown"))
        if reasons(n):
            caption = "Needs review · previously " + caption
        detail = [n.findtext(NS + "summary"), *reasons(n)]
        labels = [t.text for t in n.findall(NS + "label") if t.text]
        if labels:
            caption += " · " + escape(", ".join(labels))
        notes.append(f'<article id="node-{escape(key)}"><small>{escape(n.get("kind"))}</small>'
                     f'<h3>{escape(n.get("name"))}</h3><p>{caption}</p>'
                     + "".join(f"<p>{escape(line)}</p>" for line in detail if line) + "</article>")
    title = escape(project.get("name"))
    return f"""<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} · Project dashboard</title><style>{STYLE}</style>
<header><div><div class="brand">KIS / Project dashboard</div><h1>{title}</h1>
<p>{escape(project.get('description', ''))}</p><dl>{fields}</dl></div></header>
<main><section><h2>Workflow map</h2>{''.join(diagram) or 'No playbooks or milestones recorded.'}</section>
<section><h2>Playbook and milestone states</h2>{''.join(notes) or 'No states recorded.'}</section></main></html>
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text(render(ET.parse(args.manifest).getroot()), encoding="utf-8")
