import json,re
def norm(s):
    s=re.sub(r'[\u064B-\u0652\u0670]','',s)
    s=s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ى','ي').replace('ة','ه')
    return re.sub(r'\s+',' ',s).strip()
def flat(d):
    out={}
    for sec in d['sections']:
        for it in sec['items']:
            m={}
            for v in it.get('variants') or []: m[v['name']]=v['price']
            if it.get('price') is not None: m['سعر واحد']=it['price']
            out[norm(it['name'])]={'sec':sec['name'],'name':it['name'],'p':m}
    return out
old=flat(json.load(open('menu-clean.online.json',encoding='utf-8')))
new=flat(json.load(open('menu-clean.json',encoding='utf-8')))
pairs={ # printed name -> online name
'فطيرة السجق بلدي':'فطيرة سجق','فطيرة السوسيس':'فطيرة سوسيس','فطيرة البسطرمة':'فطيرة بسطرمة',
'فطيرة استانلي':'فطيرة ستالي','فطيرة جمبري بلدي':'فطيرة جمبري',
'فطيرة الشيكولاته':'فطيرة شيكولاتة','فطيرة اللوتس':'فطيرة لوتس','فطيرة البلح':'فطيرة بلح',
'فطيرة السكر':'فطيرة سكر','فطيرة الكاستر':'فطيرة كاستر','فطيرة البلاك فروست':'فطيرة بلاك فورست',
'فطير مشلتت فلاحي سادة':'فطير مشلتت سادة','فطير مشلتت فلاحي بالبلح':'فطير مشلتت بالبلح',
'كريب كريبسي':'كريب كريسبي','كريب شيش طاووق':'كريب شيش','كريب سوبر بويكا':'كريب سوبر بويكا',
'كريب فاهيتا فراخ':'كريب فاهيتا','كريب جمبري بانيه':'كريب جمبري','كريب كرانشي':'كريب سوبر كرانشي',
'بيتزا سوبر سوبريم':'بيتزا سوبر سوبرسم','بيتزا بويكا':'بيتزا بويكا','بيتزا تشيكن BBQ':'بيتزا تشيكن باربيكيو',
'مكرونة سموكي':'مكرونة سموكي','مكرونة ميكس فراخ':'مكرونة مشكل فراخ','مكرونة تشيكن فجيتريان':'مكرونة تشيكن فيجيتريان',
'مكرونة ميكس لحوم':'مكرونة مشكل لحوم','مكرونة جمبري':'سباجتي جمبري','بيتزا بافلو برجر':'بيتزا بافلو بورجر',
'وجبة استربس':'وجبة ستربس','وجبة الجمبري':'وجبة جمبري','وجبة تكا نص':'وجبة تكا',
'فرخة مشويه':'فرخة مشوية على الفحم','شيش طاووق':'شيش مشوي على الفحم','كفتة على الفحم':'كفتة مشوية على الفحم',
}
used_old=set(); changes=[]; news=[]; sizes=[]
for k,v in new.items():
    if k in old: o=old[k]; used_old.add(k)
    elif v['name'] in pairs and norm(pairs[v['name']]) in old:
        o=old[norm(pairs[v['name']])]; used_old.add(norm(pairs[v['name']]))
    else: news.append(v); continue
    om,nm=o['p'],v['p']
    common=[s for s in nm if s in om]
    diffs=[(s,om[s],nm[s]) for s in common if om[s]!=nm[s]]
    same=[s for s in common if om[s]==nm[s]]
    add=[s for s in nm if s not in om]; rem=[s for s in om if s not in nm]
    if diffs: changes.append({'sec':v['sec'],'name':v['name'],'diffs':diffs,'add':add,'rem':rem,'same':same,'sizeswap':bool(add or rem)})
    elif add or rem: sizes.append({'sec':v['sec'],'name':v['name'],'diffs':[],'add':add,'rem':rem,'same':same,'sizeswap':True})
removed=[o for k,o in old.items() if k not in used_old]
json.dump({'changes':changes,'sizeonly':sizes,'new':news,'removed':removed},open('/tmp/diff.json','w'),ensure_ascii=False,indent=1)
order=['فطائر روستيكا حادق','فطائر روستيكا حلو','فطير مشلتت','روستيكا كريب','روستيكا كريب حلو','روستيكا بيتزا','روستيكا مكرونات','روستيكا وجبات','روستيكا مشويات','روستيكا مقبلات']
def f(m): return '، '.join(f"{s} {p}" for s,p in m.items())
L=[]
nch=sum(len(c['diffs']) for c in changes)+sum(len(s['diffs']) for s in sizes)
print('items with price changes:',len(changes),' size-set changes:',len(sizes),' new:',len(news),' removed:',len(removed))
for sec in order:
    rows=[c for c in changes if c['sec']==sec]
    if not rows: continue
    print('\n##',sec)
    for c in rows:
        line='، '.join(f"{s} {a}←{b}" for s,a,b in c['diffs'])
        extra=[]
        if c['add']: extra.append('أحجام جديدة: '+'، '.join(c['add']))
        if c['rem']: extra.append('أحجام اتشالت: '+'، '.join(c['rem']))
        print(f"  {c['name']}: {line}"+(' | '+' · '.join(extra) if extra else ''))
for s in sizes:
    print("  [حجم/وحدة] %s (%s): جديد=%s | مشيل=%s" % (s['name'],s['sec'],'، '.join(s['add']) or '-','، '.join(s['rem']) or '-'))
print()
print('## NEW (printed only)')
for n in news: print('  %s | %s | %s' % (n['sec'],n['name'],'، '.join('%s %s'%(k,v) for k,v in n['p'].items())))
print()
print('## REMOVED (online only)')
for n in removed: print('  %s | %s | %s' % (n['sec'],n['name'],'، '.join('%s %s'%(k,v) for k,v in n['p'].items())))
