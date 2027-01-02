import io, re, json, os

p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new, n)

# 1) مباني -> one item, no places
old = '"s":"مباني","mains":[{"n":"تأسيس","subs":[{"n":"تأسيس مباني","u":"","ul":1}]},{"n":"فينش","subs":[{"n":"فينش مباني","u":"","ul":1}]}]'
assert s.count(old) == 1
s = s.replace(old, '"s":"مباني","mains":[{"n":"بنود","subs":[{"n":"مباني","u":"","ul":1,"np":1}]}]', 1)

# 2) pass np through the library filter
rep("return {n:x.n,u:x.u,g:x.g,dz:x.dz,ph:x.ph,", "return {n:x.n,u:x.u,g:x.g,dz:x.dz,ph:x.ph,np:x.np,")

# 3) rows without a place field when the item says so
rep("""function ulRowHTML(place,qty,places,floor){
  places=places||UL_PLACES;
  return '<div class="ul-row" style="display:flex;gap:6px;align-items:center;margin-bottom:6px">'+
    '<input class="ul-f" type="text" value="'+esc(floor||'')+'" placeholder="الدور" style="width:74px;height:40px;text-align:center;border:1px solid #cbd5e1;border-radius:10px;font-family:inherit;font-size:12.5px;font-weight:700;background:#f8fafc">'+
    '<input class="ul-p" type="text" list="ul-plist" value="'+esc(place||'')+'" placeholder="المكان" style="flex:1;height:40px;border:1px solid #cbd5e1;border-radius:10px;padding:0 8px;font-family:inherit;font-size:13.5px;font-weight:700">'+""",
"""function ulRowHTML(place,qty,places,floor,noPlace){
  places=places||UL_PLACES;
  return '<div class="ul-row" style="display:flex;gap:6px;align-items:center;margin-bottom:6px">'+
    '<input class="ul-f" type="text" value="'+esc(floor||'')+'" placeholder="الدور" style="width:74px;height:40px;text-align:center;border:1px solid #cbd5e1;border-radius:10px;font-family:inherit;font-size:12.5px;font-weight:700;background:#f8fafc">'+
    (noPlace?'':'<input class="ul-p" type="text" list="ul-plist" value="'+esc(place||'')+'" placeholder="المكان" style="flex:1;height:40px;border:1px solid #cbd5e1;border-radius:10px;padding:0 8px;font-family:inherit;font-size:13.5px;font-weight:700">')+""")

rep("""  var ls=(it&&it.lines&&it.lines.length)?it.lines:[{f:'',p:'',q:''}];
  var pl=ulPlaces(it);
  return '<datalist id="ul-plist">'+pl.map(function(v){return '<option value="'+v+'">'}).join('')+'</datalist>'+
    ls.map(function(x){return ulRowHTML(x.p||'',x.q,pl,x.f||'')}).join('')+
    '<div class="tiny muted" style="margin-top:2px;line-height:1.8">اكتب الدور والمكان بنفسك، أو اختار من المقترحات: '+pl.join(' · ')+'</div>';""",
"""  var ls=(it&&it.lines&&it.lines.length)?it.lines:[{f:'',p:'',q:''}];
  var pl=ulPlaces(it), noP=!!(it&&it.np);
  return (noP?'':'<datalist id="ul-plist">'+pl.map(function(v){return '<option value="'+v+'">'}).join('')+'</datalist>')+
    ls.map(function(x){return ulRowHTML(x.p||'',x.q,pl,x.f||'',noP)}).join('')+
    (noP?'<div class="tiny muted" style="margin-top:2px;line-height:1.8">البند ده بالدور بس — اكتب الدور والعدد.</div>'
        :'<div class="tiny muted" style="margin-top:2px;line-height:1.8">اكتب الدور والمكان بنفسك، أو اختار من المقترحات: '+pl.join(' · ')+'</div>');""")

rep("""    out.push({f:String((f&&f.value)||'').trim(),p:String(p.value||'').trim(),q:n});""",
"""    out.push({f:String((f&&f.value)||'').trim(),p:p?String(p.value||'').trim():'',q:n});""")

rep("""  return ls.map(function(x){return arNum(x.q)+' '+x.p+(x.f?' — '+x.f:'')}).join(' + ');""",
"""  return ls.map(function(x){return arNum(x.q)+(x.p?(' '+x.p):'')+(x.f?' — '+x.f:'')}).join(' + ');""")

rep("""      var pl=UL_PLACES;
      var d=document.createElement('div');d.innerHTML=ulRowHTML('','',pl,'');box.appendChild(d.firstChild);""",
"""      var pl=UL_PLACES;
      var noP=!!(box.getAttribute('data-np')==='1');
      var d=document.createElement('div');d.innerHTML=ulRowHTML('','',pl,'',noP);box.appendChild(d.firstChild);""")

s = s.replace('var TPL_VER=287;', 'var TPL_VER=288;', 1)
s = s.replace('<meta name="tplver" content="287">', '<meta name="tplver" content="288">', 1)
io.open(p, 'w', encoding='utf-8').write(s)

# 4) audio: add «مباني» clip, drop retired مباني item clips
def h(t):
    v = 5381
    for ch in (t or ''):
        v = ((v << 5) + v + ord(ch)) & 0xFFFFFFFF
        if v >= 2**31:
            v -= 2**32
    v &= 0xFFFFFFFF
    d = '0123456789abcdefghijklmnopqrstuvwxyz'
    out = ''
    n = v
    if n == 0:
        out = '0'
    while n:
        out = d[n % 36] + out
        n //= 36
    return 'v1_%d_%s' % (len(t or ''), out)

import urllib.parse, urllib.request
need = ['مباني']
for t in need:
    fp = '/workspace/tashyibat-v2/audio/%s.mp3' % h(t)
    if not os.path.exists(fp):
        u = 'https://code.responsivevoice.org/getvoice.php?t=' + urllib.parse.quote(t) + '&tl=ar&sv=g1&vn=&c=mp3'
        dd = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read()
        io.open(fp, 'wb').write(dd)

# rebuild key set from current library
lib = json.loads(re.search(r'var TPL_LIB=(\[.*?\]);var TPL_VER', s, re.S).group(1))
texts = {'الملاحظات مش هتتقرا من غير نت', 'تقرير المشروع', 'البنود', 'الصوت المحفوظ', 'صوت النت'}
for sec in lib:
    texts.add(sec['s'])
    for m in sec['mains']:
        for sub in m['subs']:
            texts.add(sub['n'])
keys = set(h(t) for t in texts)
for f in os.listdir('/workspace/tashyibat-v2/audio'):
    if not f.endswith('.mp3'):
        continue
    k = f[:-4]
    if (k.startswith('d') and k[1:].isdigit()) or (k.startswith('n') and k[1:].isdigit()):
        keys.add(k)
        continue
    if k not in keys:
        os.remove('/workspace/tashyibat-v2/audio/' + f)
keys = sorted(keys)
io.open('/workspace/tashyibat-v2/audio_keys.json', 'w').write(json.dumps(keys, separators=(',', ':')))
nums = sorted(int(k[1:]) for k in keys if re.fullmatch(r'n\d+', k))
newjs = "var AUD_KEYS={};" + "".join("AUD_KEYS['%s']=1;" % k for k in keys) + "var AUD_NUMS=[%s];" % ",".join(str(x) for x in nums)
m = re.search(r"var AUD_KEYS=\{\};.*?var AUD_NUMS=\[[^\]]*\];", s, re.S)
s = s[:m.start(0)] + newjs + s[m.end(0):]
io.open(p, 'w', encoding='utf-8').write(s)
for i, tag in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)):
    io.open('/tmp/ff%d.js' % i, 'w', encoding='utf-8').write(tag)
print('ok clips', len(keys))
