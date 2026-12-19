from collaboration import diagram as collaboration_diagram
from pathlib import Path
from html import escape as esc
import json
import runpy
import hashlib
from scene import PRODUCT_GROUPS, icon, MAP_POSITIONS

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'docs'
ASSET_VERSIONS = {name: hashlib.sha256((OUT / 'assets' / name).read_bytes()).hexdigest()[:12] for name in ['site.css', 'site.js', 'flock.js', 'oas-wordmark-symbol.svg', 'oas-banner.jpg']}
BASE = 'https://open-agent-systems.github.io'
ORG = 'https://github.com/Open-Agent-Systems'
ISSUES = ORG + '/.github/issues'
items = [json.loads(p.read_text()) for p in sorted((ROOT / 'content').glob('*.json'))]
items.sort(key=lambda d: d['path'] != '/')
assert len({d['path'] for d in items}) == len(items)
assert any(d['path'] == '/' for d in items)
assert all(d['path'] != '/zh/' for d in items), '/zh/ is a compatibility path'
assert len({d['lang'] for d in items}) == len(items)
for d in items:
    assert d['path'].startswith('/') and '..' not in d['path']
    links = '\n'.join(f'<link rel="alternate" hreflang="{esc(x["lang"])}" href="{BASE}{x["path"]}">' for x in items)
    languages = ''
    for x in items:
        current = ' aria-current="page"' if x['lang'] == d['lang'] else ''
        languages += f'<a href="{x["path"]}" lang="{x["lang"]}" hreflang="{x["lang"]}"{current}>{esc(x["name"])}</a>'
    views = ['capabilities', 'architecture', 'about']
    nav = ''.join(f'<a href="#{anchor}">{esc(label)}</a>' for anchor, label in zip(['vision', 'explore', 'direction', 'participate'], d['nav']))
    tabs = ''.join(
        f'<button type="button" role="tab" id="tab-{view}" aria-controls="{view}">{esc(label)}</button>'
        for view, label in zip(views, d['views'])
    )
    tabs_label = '探索智能体协作' if d['lang'] == 'zh-CN' else 'Explore agent collaboration'
    menu_label = '菜单' if d['lang'] == 'zh-CN' else 'Menu'
    close_menu_label = '关闭' if d['lang'] == 'zh-CN' else 'Close'

    principles = ''.join(f'<li><strong>{esc(a[0])}</strong><span>{esc(a[1])}</span></li>' for a in d['principles'])
    labels = d['explorerLabels']
    cap = d['capLabels']
    demo = d['demoLabels']
    goals = ''.join(f'<button type="button" aria-pressed="false">{esc(title)}</button>'
                    for title, _, _ in d['journeys'])
    insights = []
    module_positions = MAP_POSITIONS
    def capability(i):
        layer = d['layers'][i]
        info = d['capabilityInsights'][i]
        chips = ''.join(f'<span>{esc(label)}</span>' for label in layer[1])
        related = ''.join(f'<button type="button" class="related-capability" data-target="{j}">{esc(d["layers"][j][0])} <span aria-hidden="true">›</span></button>' for j in info[2])
        insights.append(f'''<div class="node-insight" id="insight-{i}" hidden><p class="insight-code">{esc(d['matrixLabels'][i // 2])}</p><h3>{esc(layer[0])}</h3><p>{esc(layer[2])}</p><dl><dt>{esc(labels['input'])}</dt><dd>{esc(info[0])}</dd><dt>{esc(labels['output'])}</dt><dd>{esc(info[1])}</dd><dt>{esc(cap[5])}</dt><dd>{esc(d["examples"][i])}</dd>
          <dt>{esc(cap[4])}</dt><dd>{esc(d['checks'][i])}</dd></dl>
          <div class="insight-links"><a class="try-step" href="#about">{esc(cap[2])} →</a>
          <a class="locate-node" href="#architecture">{esc(cap[3])} ↗</a></div><p class="insight-label">{esc(labels['related'])}</p><div class="related-capabilities">{related}</div><button type="button" class="insight-close" data-close="{i}">{esc(labels['close'])} ↑</button></div>''')
        x,y = module_positions[i]
        return f'<div class="architecture-layer" data-domain="{i}" data-related="{",".join(map(str,info[2]))}" style="--mx:{x}%;--my:{y}%"><button type="button" class="layer-select" aria-expanded="false" data-layer="{i}" aria-controls="insight-{i}">{icon(["developer","agent","tools","evaluation","assets","governance","sandbox","knowledge"][i])}<strong>{esc(layer[0])}</strong><span class="layer-plus" aria-hidden="true"></span><span class="matrix-tags">{chips}</span></button><noscript><p>{esc(layer[2])}</p></noscript></div>'
    st = d['strategic']
    base_items = ''.join(f'<span>{esc(x)}</span>' for x in st['baseItems'])
    environments = ''.join(f'<span>{esc(x)}</span>' for x in st['environments'])
    ml = d['matrixLabels']
    def band(label, ids):
        return f'<div class="matrix-band"><h3>{esc(label)}</h3><div class="matrix-items">'+''.join(capability(i) for i in ids)+'</div></div>'
    matrix = ''.join(band(ml[i], ids) for i, ids in enumerate(PRODUCT_GROUPS))
    layers = f'''<div class="goals" hidden><strong>{esc(cap[1])}</strong><div><button type="button" aria-pressed="true">{esc(cap[0])}</button>{goals}</div></div>
    <div class="goal-path" hidden></div><div class="iso-explorer"><div class="architecture-matrix">{matrix}</div><aside class="capability-inspector" aria-label="{esc(d['iso']['detailTitle'])}"><div class="inspector-welcome"><h3>{esc(d['iso']['detailTitle'])}</h3><p>{esc(d['iso']['detailText'])}</p><a href="#about" class="start-case">{esc(d['views'][2])} →</a></div>{''.join(insights)}</aside></div><div class="system-base"><strong>{esc(st['base'])}</strong><div>{base_items}</div></div><div class="system-environments"><span>{esc(st['deployment'])}</span><div>{environments}</div></div>'''
    journeys = ''.join(f'<button type="button" class="journey-choice" data-title="{esc(d["journeyHeadings"][i][0])}" data-intro="{esc(d["journeyHeadings"][i][1])}" aria-pressed="false" aria-controls="journey-description journey-steps" data-action="{esc(d["scenarioAction"][i])}" data-steps="{esc(json.dumps(d["journeySteps"][i],ensure_ascii=False))}" data-description="{esc(j[2])}">{esc(j[0])}<small></small></button>' for i,j in enumerate(d['journeys']))
    graph = d['flowDetails']
    diagram_labels = d['diagramLabels']
    symbols = ['developer', 'agent', 'vision', 'model', 'evaluation', 'assets', 'knowledge',
               'tools', 'governance', 'assets', 'sandbox', 'direction']
    components = []
    for i, (name, scope, body, request, result) in enumerate(d['flow']):
        components.append(f'''<div class="component component-{i}">
          <button type="button" aria-pressed="false" aria-controls="component-{i}">
            {icon(symbols[i])}<span><small>{esc(scope)}</small><strong>{esc(name)}</strong></span>
          </button>
        </div>''')
    zones = ''.join(
        f'<div class="network-zone zone-{zone}"><span>{esc(diagram_labels[zone + 2])}</span>'
        + ''.join(components[i] for i in members) + '</div>'
        for zone, members in enumerate([(0, 7, 4), (8, 1, 9), (2, 5), (10, 11), (3, 6)])
    )
    descriptions = ''.join(
        f'''<article id="component-{i}">
          <small>{esc(scope)}</small><h3>{esc(name)}</h3><p>{esc(body)}</p>
          <dl><dt>{esc(graph[5])}</dt><dd>{esc(request)}</dd>
          <dt>{esc(graph[6])}</dt><dd>{esc(result)}</dd></dl>
        </article>'''
        for i, (name, scope, body, request, result) in enumerate(d['flow'])
    )
    records = ''.join(
        '<div class="source-list" hidden>' + ''.join(
            f'<div><strong>{esc(title)}</strong><span>{esc(source)}</span><b>{esc(value)}</b></div>'
            for title, source, value in items
        ) + '</div>' for items in d['records']
    )
    income = ''.join(
        f'<div><span>{esc(demo[label])}</span><meter min="0" max="800" value="{amount}"></meter>'
        f'<b>{amount if d["lang"] == "zh-CN" else amount/100:g}</b></div>'
        for label, amount in [(7, 675), (8, 700), (6, 756)]
    )
    page = f'''<!doctype html>
<html lang="{d['lang']}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(d['title'])}</title><meta name="description" content="{esc(d['description'])}">
<meta name="theme-color" content="#fafaf8"><link rel="canonical" href="{BASE}{d['path']}">
{links}<link rel="alternate" hreflang="x-default" href="{BASE}/">
<meta property="og:type" content="website"><meta property="og:site_name" content="Open Agent Systems">
<meta property="og:title" content="{esc(d['title'])}"><meta property="og:description" content="{esc(d['description'])}">
<meta property="og:url" content="{BASE}{d['path']}"><meta property="og:image" content="{BASE}/assets/oas-banner.jpg?v={ASSET_VERSIONS['oas-banner.jpg']}">
<meta name="twitter:card" content="summary_large_image">
<script src="/assets/flock.js?v={ASSET_VERSIONS["flock.js"]}" defer></script>
<script src="/assets/site.js?v={ASSET_VERSIONS["site.js"]}" defer></script>
<link rel="icon" href="/assets/oas-wordmark-symbol.svg?v={ASSET_VERSIONS['oas-wordmark-symbol.svg']}" type="image/svg+xml"><link rel="stylesheet" href="/assets/site.css?v={ASSET_VERSIONS["site.css"]}">
</head>
<body>
<a class="skip" href="#main">{d['skip']}</a>
<div class="nav-surface"><header class="site-header wrap">
<a class="brand" href="{d['path']}" aria-label="Open Agent Systems"><img src="/assets/oas-wordmark-symbol.svg?v={ASSET_VERSIONS['oas-wordmark-symbol.svg']}" width="42" height="42" alt=""><span>Open Agent Systems</span></a>
<button class="menu-toggle" data-open-label="{menu_label}" data-close-label="{close_menu_label}" type="button" aria-expanded="false" aria-controls="header-menu" hidden><span>{menu_label}</span><span class="menu-mark" aria-hidden="true"></span></button>
<div class="header-menu" id="header-menu"><nav class="header-nav" aria-label="Site">{nav}</nav><div class="header-actions"><nav class="languages" aria-label="{esc(d['language'])}">{languages}</nav><a class="header-github" href="{ORG}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 .8a11.2 11.2 0 0 0-3.54 21.83c.56.1.76-.24.76-.54v-2.1c-3.12.68-3.78-1.33-3.78-1.33-.51-1.3-1.25-1.65-1.25-1.65-1.02-.7.08-.69.08-.69 1.13.08 1.72 1.15 1.72 1.15 1 1.72 2.62 1.22 3.26.94.1-.73.4-1.22.71-1.5-2.49-.28-5.11-1.24-5.11-5.54 0-1.22.44-2.22 1.15-3-.12-.28-.5-1.42.11-2.95 0 0 .94-.3 3.08 1.15a10.7 10.7 0 0 1 5.6 0c2.14-1.45 3.08-1.15 3.08-1.15.61 1.53.23 2.67.11 2.95.72.78 1.15 1.78 1.15 3 0 4.3-2.62 5.26-5.12 5.54.4.35.76 1.03.76 2.08v3.1c0 .3.2.65.77.54A11.2 11.2 0 0 0 12 .8Z"/></svg><span>GitHub</span></a></div></div>
</header></div>
<main id="main">
<section class="intro"><div class="wrap hero-layout">
<div class="intro-heading">

  <h1>{d['headline']}</h1>
  <p class="intro-text">{esc(d['intro'])}</p>
  <div class="links"><a href="#vision">{esc(d['explore'])} <span aria-hidden="true">↓</span></a><a href="{ORG}">{esc(d['github'])} <span aria-hidden="true">↗</span></a></div>

</div>
<canvas class="flock" width="1600" height="1200" aria-hidden="true"></canvas>
</div></section>
<div class="wrap">
<section id="vision" class="section"><div><p class="label">{d['visionLabel']}</p><h2>{d['visionTitle']}</h2></div><div class="section-body"><p>{esc(d['visionText'])}</p><p>{esc(d['mission'])}</p></div></section>
<div id="explore">
<div class="view-switch" role="tablist" aria-label="{tabs_label}" hidden>{tabs}</div>
<section id="capabilities" class="architecture">
  <h2>{esc(d['views'][0])}</h2>
  <div class="explorer-toolbar"><p>{esc(d['overviewIntro'])}</p><button type="button" class="explorer-reset" hidden>{esc(labels["reset"])}</button></div>
  <div class="architecture-map">{layers}</div>
  <div class="architecture-caption"><p>{esc(d["architectureNote"])}</p><a href="/assets/architecture.{d["lang"]}.svg" download>{esc(d["architectureDownload"])} ↓</a></div>
</section>
<section id="architecture" class="architecture">
  <div class="architecture-head"><h2>{esc(d['views'][1])}</h2><p>{esc(d['flowIntro'])}</p></div>
  <div class="system-diagram" data-returns="{esc(json.dumps(d['returnFlow'], ensure_ascii=False))}">
    <div class="diagram-bar">
      <strong>{esc(graph[0])}</strong>
      <div class="routes" role="group" aria-label="{esc(d['views'][1])}">
        <button type="button" aria-pressed="true">{esc(diagram_labels[0])}</button>
        <button type="button" aria-pressed="false">{esc(graph[1])}</button>
        <button type="button" aria-pressed="false">{esc(graph[2])}</button>
        <button type="button" aria-pressed="false">{esc(diagram_labels[1])}</button>
      </div>
    </div>
    <div class="trace-controls">
      <button type="button" class="trace-back">← {esc(graph[3])}</button>
      <div class="trace-position">
        <output></output>
        <input type="range" min="1" value="1" aria-label="{esc(diagram_labels[10])}">
      </div>
      <button type="button" class="trace-next" data-next="{esc(graph[4])}" data-replay="{esc(graph[8])}"></button>
    </div>
    <div class="diagram-canvas" id="system-map">
      <div class="topology">
        {zones}
        <svg class="connections" aria-hidden="true">
          <defs><marker id="flow-arrow" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6" markerHeight="6" orient="auto-start-reverse"><path d="M0 0 8 4 0 8Z" fill="context-stroke"/></marker></defs>
          <g></g>
        </svg>
      </div>
      <div class="diagram-key"><span>{esc(diagram_labels[8])}</span><span>{esc(diagram_labels[9])}</span>
        <a href="#node-detail">{esc(diagram_labels[12])} ↓</a>
      </div>
    </div>
    <aside id="node-detail" class="component-detail" aria-live="polite">
      {descriptions}
      <h4>{esc(diagram_labels[7])}</h4>
      <div class="neighbors"></div>
      <a class="map-return" href="#system-map">{esc(diagram_labels[13])} ↑</a>
      <a class="show-domain" href="#capabilities">{esc(graph[7])} ↑</a>
    </aside>
  </div>
</section>
<section id="about" class="architecture">
  <h2>{esc(d['views'][2])}</h2>
  {collaboration_diagram(d['collaboration'])}
  <details class="more-cases"><summary>{esc(d['collaboration']['more'])}</summary>
  <div class="architecture-head"><p class="label">{esc(d['architectureLabel'])}</p><h2>{esc(d['journeyHeadings'][0][0])}</h2><p>{esc(d['journeyHeadings'][0][1])}</p></div>
  <div class="journey-choices" hidden>{journeys}</div>
  <div class="demo-status" hidden data-receipts="{esc(json.dumps(d['receipts'], ensure_ascii=False))}">
    <p id="journey-description" aria-live="polite"></p>
    <button type="button" class="demo-reset">{esc(demo[1])} ↺</button>
  </div>
  <p data-drafts="{esc(json.dumps(d['drafts'], ensure_ascii=False))}" hidden></p>
  <div hidden id="journey-steps" class="journey-stepper" data-dialogue="{esc(json.dumps(d['dialogue'],ensure_ascii=False))}" data-owner="{esc(d["scenarioLabels"][0])}" data-proof="{esc(d["scenarioLabels"][1])}" data-prev="{esc(ml[4])}" data-next="{esc(ml[5])}" data-label="{esc(ml[6])}" aria-label="{esc(d["journeyLabel"])}">
    <div class="timeline"></div>
    <div class="thread" aria-live="polite"></div>
    <aside class="evidence">
      <div class="exhibit income"><h3>{esc(demo[2])}</h3>{income}</div>
      <div class="exhibit" hidden><h3>{esc(demo[3])}</h3>
        <table><thead><tr><th></th><th>{esc(demo[9])}</th><th>{esc(demo[10])}</th></tr></thead>
        <tbody><tr><th>{esc(demo[11])}</th><td>{esc(demo[13])}</td><td>{esc(demo[14])}</td></tr>
        <tr><th>{esc(demo[12])}</th><td>{esc(demo[13])}</td><td>{esc(demo[13])}</td></tr></tbody></table>
      </div>
      <div class="exhibit" hidden><h3>{esc(demo[4])}</h3></div>
      <p class="step-proof"></p>
      <details aria-label="{esc(demo[5])}"><summary>{esc(demo[0])}</summary>{records}</details>
    </aside>
    <div class="journey-controls">
      <button type="button" class="previous-step">← {esc(ml[4])}</button>
      <output></output>
      <button type="button" class="next-step">{esc(ml[5])} →</button>
    </div>
  </div>
  <div class="review" hidden data-reviews="{esc(json.dumps(d['reviews'], ensure_ascii=False))}">
    <h3></h3>
    <div class="comparison"><button type="button"></button><button type="button"></button></div>
    <p role="status"></p>
    <button class="approve" type="button"></button>
    <button class="continue" type="button" hidden></button>
    <button class="retry" type="button"></button>
  </div>
  <div class="demo-links">
    <a class="show-domain" href="#capabilities" hidden>{esc(graph[7])} ↑</a>
    <a class="show-component" href="#architecture">{esc(d['views'][1])} ↑</a>
  </div>
  <noscript><ol>{"".join("<li>"+esc(step[2])+"</li>" for step in d['journeySteps'][0])}</ol></noscript>
  </details>
</section>
</div>
<section id="direction" class="section"><h2>{d['directionTitle']}</h2><div class="section-body"><p>{d['directionIntro']}</p><ul class="principles">{principles}</ul></div></section>
<section id="participate" class="section"><h2>{d['joinTitle']}</h2><div class="section-body"><p>{d['joinText']}</p><p class="muted">{d['joinNote']}</p><a class="issue-link" href="{ISSUES}/new">{d['joinButton']} <span aria-hidden="true">↗</span></a></div></section>
</div></main>
<footer class="site-footer wrap"><div><strong>Open Agent Systems</strong><p>{d['footer']}</p></div><div class="footer-links"><a href="{ORG}/.github">{d['community']}</a><a href="{ORG}/open-agent-systems.github.io">{d['source']}</a></div></footer>
</body></html>'''
    dest = OUT / d['path'].strip('/') / 'index.html'
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(page)
# Keep existing Chinese URLs and their section links working.
(OUT / 'zh').mkdir(parents=True, exist_ok=True)
(OUT / 'zh' / 'index.html').write_text((OUT / 'index.html').read_text())
(OUT / '.nojekyll').touch()
(OUT / 'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+BASE+'/sitemap.xml\n')
(OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{BASE}{d["path"]}</loc></url>' for d in items)+'</urlset>\n')
(OUT / '404.html').write_text('''<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>页面未找到 · OAS</title><link rel="stylesheet" href="/assets/site.css"></head><body><main class="wrap error-page"><p class="label">404 · Open Agent Systems</p><img src="/assets/oas-wordmark-symbol.svg" width="64" alt="OAS"><h1>页面未找到</h1><p>页面可能已移动，也可能是网址有误。</p><div class="links"><a href="/">返回中文首页</a><a href="/en/" lang="en">English home</a></div></main></body></html>''')
print(f'[PASS] Built {len(items)} language pages, 404 and discovery files')

runpy.run_path(str(ROOT / "scripts/architecture.py"))
