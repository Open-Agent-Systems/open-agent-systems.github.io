"""Two layouts for the same delivery and feedback graph."""
from html import escape
from scene import icon

# Coordinates are node centres, followed by paths and their label anchors.
WIDE = (1250, 450,
    [(156,225),(469,225),(469,74),(781,74),(781,225),(1094,225),(1094,376),(156,376)],
    [('M268 225H357',312,225), ('M469 185V114',469,150),
     ('M581 74H669',625,74), ('M531 114V157H637V225H669',582,157),
     ('M893 74H1094V185',1094,133), ('M893 225H982',937,225),
     ('M1094 265V336',1094,300), ('M982 376H268',625,376),
     ('M156 336V265',156,300), ('M1032 265V300H469V265',750,300)])
NARROW = (360, 850,
    [(180,54),(180,176),(180,298),(94,430),(266,430),(180,562),(180,684),(180,800)],
    [('M180 90V140',180,115), ('M180 212V262',180,237),
     ('M145 334V354H94V394',94,372), ('M215 334V354H266V394',266,372),
     ('M94 466V508H145V526',94,487), ('M266 466V508H215V526',266,487),
     ('M180 598V648',180,623), ('M180 720V764',180,742),
     ('M110 800H10V54H110',10,657), ('M250 562H350V176H250',350,235)])
EDGES = [(0,1),(1,2),(2,3),(2,4),(3,5),(4,5),(5,6),(6,7),(7,0),(5,1)]
GLYPHS = ['direction','agent','tools','governance','developer','community','assets','evaluation']

def position(layout, x, y):
    return f'left:{100*x/layout[0]:.4f}%;top:{100*y/layout[1]:.4f}%'

def routes(layout, mode, data):
    width,height,_,lines = layout
    paths, labels = [], []
    for i, ((start,end),(path,x,y),title) in enumerate(zip(EDGES,lines,data['links'])):
        kind = 'feedback' if i >= 7 else 'delivery'
        paths.append(f'<path class="{kind}" data-pair="{start} {end}" d="{path}"/>')
        labels.append(f'<span class="{kind}" style="{position(layout,x,y)}">{escape(title)}</span>')
    return f'<div class="wires {mode}" aria-hidden="true"><svg viewBox="0 0 {width} {height}" preserveAspectRatio="none">{"".join(paths)}</svg>{"".join(labels)}</div>'

def diagram(data):
    buttons = []
    for i,(title,subtitle,note) in enumerate(data['nodes']):
        coords = []
        for mode,layout in [('w',WIDE),('n',NARROW)]:
            x,y = layout[2][i]
            coords.append(f'--{mode}x:{100*x/layout[0]:.4f}%;--{mode}y:{100*y/layout[1]:.4f}%')
        buttons.append(f'<button type="button" style="{";".join(coords)}" aria-pressed="{str(i==1).lower()}" data-note="{escape(note)}">{icon(GLYPHS[i],"flow-icon")}<span><strong>{escape(title)}</strong><small>{escape(subtitle)}</small></span></button>')
    arrows = ''.join(f'<marker id="tip-{name}" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path fill="{color}" d="M0 0L7 3.5L0 7Z"/></marker>' for name,color in [('normal','#94a7c8'),('active','#4269b3'),('return','#188575')])
    title,_,note = data['nodes'][1]
    return f"""<header class="flow-heading"><div><h3>{escape(data['heading'])}</h3><p>{escape(data['intro'])}</p></div>
    <div class="flow-key"><span>{escape(data['legend'][0])}</span><span>{escape(data['legend'][1])}</span></div></header>
    <div class="delivery-map">
      <svg width="0" height="0" aria-hidden="true"><defs>{arrows}</defs></svg>
      {routes(WIDE,'wide',data)}{routes(NARROW,'narrow',data)}
      {''.join(buttons)}
    </div>
    <div class="flow-note" aria-live="polite">{icon(GLYPHS[1],"flow-icon")}<strong>{escape(title)}</strong><p>{escape(note)}</p></div>"""
