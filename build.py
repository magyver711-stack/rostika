from pathlib import Path
from html import escape
from urllib.parse import urlencode
import json

root=Path(__file__).resolve().parent
config=json.loads((root/'menu-clean.json').read_text())
sections=config['sections']; chips=[]; blocks=[]
AR='٠١٢٣٤٥٦٧٨٩'

def html(value): return escape(str(value))
def price(value):
    label=f'{float(value):g}'
    return f'<bdi class="price">{label}</bdi>'
def ordinal(n):
    return ''.join(AR[int(d)] for d in f'{n:02d}')

for n,section in enumerate(sections,1):
    name=html(section['name']); key=html(section['id']); items=section['items']
    state=' aria-current="true"' if n==1 else ''
    label=html(section.get('short') or section['name'])
    chips.append(f'<a class="chip" href="#{key}"{state} aria-label="{name}">{label}</a>')
    rows=[]
    for item in items:
        name_=html(item['name']); value=price(item['price']) if item['price'] is not None else ''
        description=f'<p class="dish-desc">{html(item["description"])}</p>' if item['description'] else ''
        variants=''.join(f'<li><span>{html(o["name"])}</span>{price(o["price"])}</li>' for o in item['variants'])
        opts=f'<ul class="variants" aria-label="سعر كل حجم">{variants}</ul>' if variants else ''
        lead='<span class="leader" aria-hidden="true"></span>' if value else ''
        rows.append(f'<li class="menu-row"><div class="row-main"><span class="dish">{name_}</span>{lead}{value}</div>{description}{opts}</li>')
    tally=f'{len(items)} صنف'
    blocks.append(f'<section class="menu-category" id="{key}" aria-labelledby="{key}-title" tabindex="-1"><header class="category-head"><span class="category-no" aria-hidden="true">{ordinal(n)}</span><h3 id="{key}-title">{name}</h3><span class="category-tally">{tally}</span></header><ul class="items">{"".join(rows)}</ul></section>')
addr='المنصورة، شارع الجيش، جامع النصر، عمارة النبراوي'
mapurl='https://www.google.com/maps/search/?'+urlencode({'api':1,'query':addr})
text=(root/'template.html').read_text()
for k,v in {'COUNT':sum(len(s['items']) for s in sections),'SECTIONS':len(sections),'CHIPS':'\n'.join(chips),'MENU':'\n'.join(blocks),'MAP':html(mapurl)}.items(): text=text.replace(f'@@{k}@@',str(v))
(root/'index.html').write_text(text)
print('built', len(sections), 'sections', sum(len(s['items']) for s in sections), 'items')
