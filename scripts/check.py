from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / 'docs'
class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.links=[]; self.ids=set(); self.h1=0; self.lang=None; self.canonical=None; self.alternates={}
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='html': self.lang=a.get('lang')
        if tag == 'link' and a.get('rel') == 'canonical':
            self.canonical = a['href']
        if tag == 'link' and a.get('rel') == 'alternate' and 'hreflang' in a:
            self.alternates[a['hreflang']] = a['href']
        if tag=='h1': self.h1+=1
        if 'id' in a: self.ids.add(a['id'])
        for key in ['href','src']:
            if key in a: self.links.append(a[key])
        if tag=='img': assert 'alt' in a, 'Missing image alt'
pages={}
for f in DOCS.rglob('*.html'):
    p=Page(); p.feed(f.read_text()); pages[f.resolve()]=p
    assert p.lang and p.h1==1, f
for f,p in pages.items():
    for link in p.links:
        u=urlsplit(link)
        if u.scheme or u.netloc: continue
        target=(DOCS/unquote(u.path).lstrip('/')) if u.path.startswith('/') else (f.parent/unquote(u.path) if u.path else f)
        if target.is_dir(): target=target/'index.html'
        target=target.resolve()
        assert target.exists(), (f,link)
        if u.fragment: assert unquote(u.fragment) in pages[target].ids,(f,link)
locales=[json.loads(f.read_text()) for f in (ROOT/'content').glob('*.json')]
assert all(set(d)==set(locales[0]) for d in locales)
assert all(len(d['flow']) == 12 and len(d['flowDetails']) == 10 and len(d['principles'])==3 for d in locales)
assert not any(re.search(r'\bOMA\b', f.read_text()) for f in DOCS.rglob('*.html'))
print('[PASS] Local links, anchors, languages, page headings, image alt, and content scope')

base = 'https://open-agent-systems.github.io'
for path, lang, canonical in [
    ('index.html', 'zh-CN', '/'),
    ('zh/index.html', 'zh-CN', '/'),
    ('en/index.html', 'en', '/en/'),
]:
    page = pages[(DOCS / path).resolve()]
    assert page.lang == lang, path
    assert page.canonical == base + canonical, path
    assert page.alternates['zh-CN'] == base + '/', path
    assert page.alternates['en'] == base + '/en/', path
    assert page.alternates['x-default'] == base + '/', path
    assert set(page.alternates.values()) <= {base + '/' + d['path'].lstrip('/') for d in locales}, path
sitemap = ET.parse(DOCS / 'sitemap.xml')
assert {node.text for node in sitemap.findall('.//{*}loc')} == {base + d['path'] for d in locales}
print('[PASS] Chinese default, English and legacy Chinese paths, language metadata, and sitemap')


for d in locales:
    assert all(len(component) == 5 for component in d['flow'])
    assert len(d['returnFlow']) == 9 and all(len(step) == 4 for step in d['returnFlow'])
    assert len(d['scenarioAction']) == 3 and len(d['drafts']) == 2
    assert len(d['examples']) == len(d['checks']) == len(d['layers']) == 8
    assert len(d['dialogue']) == len(d['records']) == len(d['receipts']) == len(d['journeyHeadings']) == 3
    for messages, steps, records, receipts in zip(d['dialogue'], d['journeySteps'], d['records'], d['receipts']):
        assert len(messages) == len(steps) and all(len(pair) == 4 for pair in messages)
        assert len(records) == 3 and all(len(row) == 3 for row in records)
        assert len(receipts) == 2
    assert len(d['reviews']) == 3 and all(len(review) == 8 for review in d['reviews'])
    assert len(d['journeys']) == len(d['journeySteps']) == 3
    for journey, steps in zip(d['journeys'], d['journeySteps']):
        assert journey[1] == [step[0] for step in steps]
        assert all(len(step) == 5 and all(step[1:]) for step in steps)
        assert all(0 <= index < len(d['layers']) for index in journey[1])
    ET.parse(DOCS / 'assets' / ('architecture.' + d['lang'] + '.svg'))
print('[PASS] Case study steps, capability links and architecture maps')
