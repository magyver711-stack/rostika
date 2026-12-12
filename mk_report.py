import json
d=json.load(open('/tmp/diff.json',encoding='utf-8'))
order=['فطائر روستيكا حادق','فطائر روستيكا حلو','فطير مشلتت','روستيكا كريب','روستيكا كريب حلو','روستيكا بيتزا','روستيكا مكرونات','روستيكا وجبات','روستيكا مشويات','روستيكا مقبلات']
old_order=['روستيكا كريب','روستيكا ساندويتش','بيتزا روستيكا','فطائر روستيكا حادق','ساندويتش فطير روستيكا','فطائر روستيكا حلو','فطير مشلتت','باستا روستيكا','فتة روستيكا','وجبات روستيكا','مشويات']
L=[]
L.append('# تقرير تعديل منيو روستيكا على الأسعار المطبوعة\n')
L.append('الأسعار القديمة من منيو MenusBee الأونلاين. الأسعار الجديدة من صور المنيو المطبوع اللي العميل بعتها (3 صفحات).\n')
L.append('**%d صنف اتغير سعره** · **%d صنف جديد** (موجود في المطبوع ومكانش في الصفحة) · **%d صنف اتشال** (كان في الأونلاين ومش موجود في المطبوع).\n' % (len(d['changes'])+len(d['sizeonly']),len(d['new']),len(d['removed'])))
L.append('\n## 1. أسعار اتغيرت\n')
for sec in order:
    rows=[c for c in d['changes'] if c['sec']==sec]+[c for c in d['sizeonly'] if c['sec']==sec]
    if not rows: continue
    L.append('\n### %s\n'%sec)
    L.append('| الصنف | القديم | الجديد |')
    L.append('|---|---|---|')
    for c in rows:
        o=' · '.join('%s %s'%(s,a) for s,a,b in c['diffs']) or '—'
        n=' · '.join('%s %s'%(s,b) for s,a,b in c['diffs']) or '—'
        note=[]
        if c['add']: note.append('أحجام جديدة: '+'، '.join(c['add']))
        if c['rem']: note.append('أحجام اتشالت: '+'، '.join(c['rem']))
        L.append('| %s%s | %s | %s |'%(c['name'],(' ('+'؛ '.join(note)+')') if note else '',o,n))
L.append('\n## 2. أصناف موجودة في المطبوع ومش موجودة في الصفحة القديمة\n')
for sec in order:
    rows=[n for n in d['new'] if n['sec']==sec]
    if not rows: continue
    L.append('\n### %s\n'%sec)
    for n in rows:
        L.append('- %s — %s'%(n['name'],'، '.join('%s %s'%(k,v) for k,v in n['p'].items())))
L.append('\n## 3. أصناف كانت في الصفحة القديمة ومش موجودة في المطبوع (اتشالت)\n')
for sec in old_order:
    rows=[n for n in d['removed'] if n['sec']==sec]
    if not rows: continue
    L.append('\n### %s (%d)\n'%(sec,len(rows)))
    for n in rows:
        L.append('- %s — %s'%(n['name'],'، '.join('%s %s'%(k,v) for k,v in n['p'].items())))
open('/downloads/rostika-price-report.md','w',encoding='utf-8').write('\n'.join(L)+'\n')
print('lines',len(L))
