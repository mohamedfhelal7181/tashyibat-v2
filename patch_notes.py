import io, re, json
p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new, n)

# 1) every new library item uses the rows editor
lib = json.loads(re.search(r'var TPL_LIB=(\[.*?\]);var TPL_VER', s, re.S).group(1))
for sec in lib:
    for m in sec['mains']:
        for sub in m['subs']:
            sub['ul'] = 1
s = re.sub(r'var TPL_LIB=(\[.*?\]);var TPL_VER',
           lambda m: 'var TPL_LIB=' + json.dumps(lib, ensure_ascii=False, separators=(',', ':')) + ';var TPL_VER',
           s, count=1, flags=re.S)

# 2) notes field on the item form
rep("""    fld('اسم البند','<input id="f-name" type="text" value="'+esc(it.name||'')+'" placeholder="مثال: محارة حوائط وأسقف">')+""",
"""    fld('اسم البند','<input id="f-name" type="text" value="'+esc(it.name||'')+'" placeholder="مثال: محارة حوائط وأسقف">')+
    fld('ملاحظات','<textarea id="f-note" rows="2" placeholder="أي حاجة تحب تكتبها عن البند ده" style="width:100%;border:1px solid #dfe6e4;border-radius:10px;padding:9px 11px;font-family:inherit;font-size:13.5px;resize:vertical">'+esc(it.note||'')+'</textarea>')+""")

# save it
rep("""      try{var _in=document.getElementById('f-inote');if(_in)rec.note=_in.value||''}catch(e){}""",
"""      try{var _in=document.getElementById('f-inote');if(_in)rec.note=_in.value||''}catch(e){}
      try{var _nt=document.getElementById('f-note');if(_nt)rec.note=_nt.value||''}catch(e){}""")

# show it on the item row
rep("""        (it.dz?'<div class="tiny" style="line-height:1.8;color:#475569;margin:2px 0">'+esc(it.dz)+'</div>':'')+""",
"""        (it.dz?'<div class="tiny" style="line-height:1.8;color:#475569;margin:2px 0">'+esc(it.dz)+'</div>':'')+
        (it.note?'<div class="tiny" style="line-height:1.8;color:#334155;margin:2px 0">📝 '+esc(it.note)+'</div>':'')+""")

s = s.replace('var TPL_VER=286;', 'var TPL_VER=287;', 1)
s = s.replace('<meta name="tplver" content="286">', '<meta name="tplver" content="287">', 1)
io.open(p, 'w', encoding='utf-8').write(s)
for i, tag in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)):
    io.open('/tmp/dd%d.js' % i, 'w', encoding='utf-8').write(tag)
print('ok')
