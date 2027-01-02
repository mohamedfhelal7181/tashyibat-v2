import io, re
p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new, n)

# ul-add must not read a <select> any more
rep("""      var sel=box.querySelector('.ul-p');
      var pl=sel?[].slice.call(sel.options).map(function(o){return o.value}):UL_PLACES;
      var d=document.createElement('div');d.innerHTML=ulRowHTML(pl[0],'',pl);box.appendChild(d.firstChild);""",
"""      var pl=UL_PLACES;
      var d=document.createElement('div');d.innerHTML=ulRowHTML('','',pl,'');box.appendChild(d.firstChild);""")

# read the note where the name is read (always runs)
rep("""    if(it.ul||(it.lines&&it.lines.length&&!it.fl)){""",
"""    try{var _nt2=document.getElementById('f-note');if(_nt2)rec.note=_nt2.value||''}catch(e){}
    if(it.ul||(it.lines&&it.lines.length&&!it.fl)){""")

io.open(p, 'w', encoding='utf-8').write(s)
for i, tag in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)):
    io.open('/tmp/ee%d.js' % i, 'w', encoding='utf-8').write(tag)
print('ok')
