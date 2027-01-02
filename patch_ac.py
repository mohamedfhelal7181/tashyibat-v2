import io, re, json, os, urllib.parse, urllib.request, concurrent.futures

p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new, n)

# ---- library: تكييف ----
lib = json.loads(re.search(r'var TPL_LIB=(\[.*?\]);var TPL_VER', s, re.S).group(1))
for sec in lib:
    if sec['s'] == 'تكييف':
        for m in sec['mains']:
            for sub in m['subs']:
                if sub['n'] == 'تأسيس تكييف':
                    sub['dz'] = 'نحاس التكييف ومساره من الوحدة الداخلية للخارجية.'
                if sub['n'] == 'فينش تكييف':
                    sub['dz'] = 'تركيب الوحدات الداخلية والخارجية والتجربة والتشغيل.'
                    sub['o'] = ['تركيب وحدات سبليت', 'تركيب كونسيلد', 'تجربة وتشغيل']
    if sec['s'] == 'إدارة الموقع':
        subs = sec['mains'][0]['subs']
        if not any(x['n'] == 'دكت وفتحات' for x in subs):
            subs.append({'n': 'دكت وفتحات', 'u': '', 'ul': 1, 'dz': 'دكت التكييف وفتحاته قبل التشطيب.'})

s = re.sub(r'var TPL_LIB=(\[.*?\]);var TPL_VER',
           lambda m: 'var TPL_LIB=' + json.dumps(lib, ensure_ascii=False, separators=(',', ':')) + ';var TPL_VER',
           s, count=1, flags=re.S)

# ---- calculator: تكييفات section ----
rep("""  var secs=[['masonry','مباني'],['concrete','خرسانة']].concat(TAF.map(function(t,si){return ['taf'+si,t.sec]}));""",
"""  var secs=[['masonry','مباني'],['concrete','خرسانة'],['ac','تكييفات']].concat(TAF.map(function(t,si){return ['taf'+si,t.sec]}));""")

rep("""  if(QC.sec==='masonry'){""",
"""  if(QC.sec==='ac'){
    var _a=QC.ac||{};
    h+='<div class="tiny muted" style="margin-bottom:8px;line-height:1.9">عدد الوحدات، والحصان لكل وحدة، ومتر النحاس لكل وحدة، ونوع الوحدة.</div>';
    h+='<div class="grid2">'+
       fld('عدد الوحدات','<input id="ac-u" type="text" inputmode="numeric" value="'+esc(_a.u||'')+'" placeholder="مثال: 4">')+
       fld('الحصان لكل وحدة','<input id="ac-h" type="text" inputmode="decimal" value="'+esc(_a.h||'')+'" placeholder="مثال: 1.5">')+
       '</div>';
    h+='<div class="grid2">'+
       fld('متر النحاس للوحدة','<input id="ac-c" type="text" inputmode="decimal" value="'+esc(_a.c||'')+'" placeholder="مثال: 5">')+
       fld('نوع الوحدة','<select id="ac-t"><option'+(String(_a.t||'سبليت')==='سبليت'?' selected':'')+'>سبليت</option><option'+(String(_a.t||'')==='كونسيلد'?' selected':'')+'>كونسيلد</option></select>')+
       '</div>';
    h+='<button class="btn" data-act="ac-calc" style="width:100%">احسب التكييفات</button>';
    h+='<div id="ac-out" class="card" style="margin-top:10px;line-height:2">'+acOut(_a)+'</div>';
    h+='</div>';
    h+='<div style="height:18px"></div>';
    return h;
  }
  if(QC.sec==='masonry'){""")

# helper + handler
rep("""function calcBodyHTML(p){""",
"""function acOut(a){
  a=a||{};
  var u=num(a.u),hp=num(a.h),c=num(a.c);
  if(!u)return '<span class="tiny muted">اكتب عدد الوحدات الأول.</span>';
  var cu=u*c;
  return '<div style="font-weight:800;font-size:14px">'+arNum(u)+' وحدة '+(a.t||'سبليت')+'</div>'+
    '<div class="tiny muted">الحصان للوحدة: '+arNum(hp||0)+' · إجمالي الأحصنة: '+arNum(Math.round(u*hp*10)/10)+'</div>'+
    '<div class="tiny muted">النحاس: '+arNum(c||0)+' متر للوحدة · الإجمالي '+arNum(Math.round(cu*10)/10)+' متر</div>';
}
function calcBodyHTML(p){""")

rep("""  if(act==='lg-add'){""",
"""  if(act==='ac-calc'){
    var _u=num((el('ac-u')||{}).value),_h=num((el('ac-h')||{}).value),_c=num((el('ac-c')||{}).value),_t=(el('ac-t')||{}).value||'سبليت';
    QC.ac={u:_u,h:_h,c:_c,t:_t};
    var _o=el('ac-out');if(_o)_o.innerHTML=acOut(QC.ac);
    try{toast('اتحسب: '+arNum(Math.round(_u*_c*10)/10)+' متر نحاس')}catch(e){}
    return;
  }
  if(act==='lg-add'){""")

s = s.replace('var TPL_VER=295;', 'var TPL_VER=296;', 1)
s = s.replace('<meta name="tplver" content="295">', '<meta name="tplver" content="296">', 1)
io.open(p, 'w', encoding='utf-8').write(s)

# ---- audio ----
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

def url(t):
    return 'https://code.responsivevoice.org/getvoice.php?t=' + urllib.parse.quote(t) + '&tl=ar&sv=g1&vn=&c=mp3'

texts = set(['الملاحظات مش هتتقرا من غير نت', 'تقرير المشروع', 'البنود', 'الصوت المحفوظ', 'صوت النت'])
for sec in lib:
    texts.add(sec['s'])
    for m in sec['mains']:
        for sub in m['subs']:
            texts.add(sub['n'] + ('. ' + sub['dz'] if sub.get('dz') else ''))

todo = []
for t in texts:
    fp = '/workspace/tashyibat-v2/audio/%s.mp3' % h(t)
    if not (os.path.exists(fp) and os.path.getsize(fp) > 1000):
        todo.append((h(t), t))

def fetch(item):
    k, t = item
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url(t), headers={'User-Agent': 'Mozilla/5.0'}), timeout=40)
            d = r.read()
            if r.status == 200 and len(d) > 1000:
                io.open('/workspace/tashyibat-v2/audio/%s.mp3' % k, 'wb').write(d)
                return 1
        except Exception:
            pass
    return 0

ok = 0
if todo:
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        ok = sum(ex.map(fetch, todo))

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
    io.open('/tmp/qq%d.js' % i, 'w', encoding='utf-8').write(tag)
print(json.dumps({'items': sum(len(m['subs']) for x in lib for m in x['mains']), 'new_clips': ok, 'clips': len(keys)}))
