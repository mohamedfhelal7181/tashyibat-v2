import io, re, json

LIB = [
 ("هدم وتجهيز الموقع", ["هدم وتجهيز الموقع"]),
 ("مباني", ["تأسيس مباني", "فينش مباني"]),
 ("محارة", ["تأسيس محارة", "فينش محارة"]),
 ("سباكة", ["تأسيس تغذية وصرف", "بيارة وغرفة تفتيش", "مصيدة زيوت المطبخ", "فينش سباكة"]),
 ("كهرباء", ["تأسيس كهرباء", "فينش كهرباء"]),
 ("دهانات", ["تأسيس دهانات", "فينش دهانات"]),
 ("بلاط ورخام", ["تركيب بلاط ورخام"]),
 ("عزل", ["تأسيس عزل", "فينش عزل"]),
 ("جبس بورد وأسقف", ["تأسيس جبس بورد وأسقف", "فينش جبس بورد وأسقف"]),
 ("نجارة", ["تأسيس نجارة", "فينش نجارة"]),
 ("ألوميتال وزجاج", ["تأسيس ألوميتال وزجاج", "فينش ألوميتال وزجاج"]),
 ("شتر", ["تأسيس شتر", "فينش شتر"]),
 ("تكييف", ["تأسيس تكييف", "فينش تكييف"]),
 ("ستاير", ["فينش ستاير"]),
 ("سمارت هوم", ["تأسيس سمارت هوم", "فينش سمارت هوم"]),
 ("واجهات وتشطيب خارجي", ["تأسيس واجهات", "فينش واجهات"]),
 ("زراعة ولاندسكيب", ["تأسيس زراعة ولاندسكيب", "فينش زراعة ولاندسكيب"]),
 ("حمام سباحة وشلالات", ["تأسيس حمام سباحة وشلالات", "فينش حمام سباحة وشلالات"]),
 ("مصعد", ["تأسيس مصعد", "فينش مصعد"]),
 ("إدارة الموقع", ["إدارة الموقع"]),
 ("تسليم", ["تسليم"]),
]

secs = []
for name, items in LIB:
    mains = []
    for label, test in (("تأسيس", lambda n: n.startswith("تأسيس ")), ("فينش", lambda n: n.startswith("فينش "))):
        subs = [{"n": it, "u": ""} for it in items if test(it)]
        if subs:
            mains.append({"n": label, "subs": subs})
    rest = [{"n": it, "u": ""} for it in items if not (it.startswith("تأسيس ") or it.startswith("فينش "))]
    if rest:
        mains.append({"n": "بنود", "subs": rest})
    secs.append({"s": name, "mains": mains})

newlib = json.dumps(secs, ensure_ascii=False, separators=(',', ':'))

p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new, n)

m = re.search(r'var TPL_LIB=(\[.*?\]);var TPL_VER', s, re.S)
s = s[:m.start(1)] + newlib + s[m.end(1):]

# bump library generation so the 194-item library is archived once and the new one loads
rep("  if((S.libGen||1)>=2)return 0;", "  if((S.libGen||1)>=3)return 0;")
rep("  S.tpl={};S.tplV=0;S.libGen=2;", "  S.tpl={};S.tplV=0;S.libGen=3;")

# rows: floor free text, place free text with quick picks, count free text
rep("""var FL_LIST=['أرضي','أول','تاني','روف','بدروم'];
function ulRowHTML(place,qty,places,floor){
  places=places||UL_PLACES;
  return '<div class="ul-row" style="display:flex;gap:6px;align-items:center;margin-bottom:6px">'+
    '<select class="ul-f" style="width:74px;height:40px;border:1px solid #cbd5e1;border-radius:10px;padding:0 6px;font-family:inherit;font-size:12.5px;font-weight:700;background:#f8fafc">'+
      FL_LIST.map(function(v){return '<option value="'+v+'"'+(v===(floor||'أرضي')?' selected':'')+'>'+v+'</option>'}).join('')+'</select>'+
    '<select class="ul-p" style="flex:1;height:40px;border:1px solid #cbd5e1;border-radius:10px;padding:0 8px;font-family:inherit;font-size:13.5px;font-weight:700">'+
      places.map(function(v){return '<option value="'+v+'"'+(v===place?' selected':'')+'>'+v+'</option>'}).join('')+'</select>'+""",
"""function ulRowHTML(place,qty,places,floor){
  places=places||UL_PLACES;
  return '<div class="ul-row" style="display:flex;gap:6px;align-items:center;margin-bottom:6px">'+
    '<input class="ul-f" type="text" value="'+esc(floor||'')+'" placeholder="الدور" style="width:74px;height:40px;text-align:center;border:1px solid #cbd5e1;border-radius:10px;font-family:inherit;font-size:12.5px;font-weight:700;background:#f8fafc">'+
    '<input class="ul-p" type="text" list="ul-plist" value="'+esc(place||'')+'" placeholder="المكان" style="flex:1;height:40px;border:1px solid #cbd5e1;border-radius:10px;padding:0 8px;font-family:inherit;font-size:13.5px;font-weight:700">'+""")

rep("""  var ls=(it&&it.lines&&it.lines.length)?it.lines:[{f:'أرضي',p:'حمام',q:''}];
  var pl=ulPlaces(it);
  return ls.map(function(x){return ulRowHTML(x.p||pl[0],x.q,pl,x.f||'أرضي')}).join('');""",
"""  var ls=(it&&it.lines&&it.lines.length)?it.lines:[{f:'',p:'',q:''}];
  var pl=ulPlaces(it);
  return '<datalist id="ul-plist">'+pl.map(function(v){return '<option value="'+v+'">'}).join('')+'</datalist>'+
    ls.map(function(x){return ulRowHTML(x.p||'',x.q,pl,x.f||'')}).join('')+
    '<div class="tiny muted" style="margin-top:2px;line-height:1.8">اكتب الدور والمكان بنفسك، أو اختار من المقترحات: '+pl.join(' · ')+'</div>';""")

rep("""    out.push({f:String((f&&f.value)||'أرضي'),p:String(p.value||''),q:n});""",
"""    out.push({f:String((f&&f.value)||'').trim(),p:String(p.value||'').trim(),q:n});""")

s = s.replace('var TPL_VER=285;', 'var TPL_VER=286;', 1)
s = s.replace('<meta name="tplver" content="285">', '<meta name="tplver" content="286">', 1)
s = s.replace("var BUILD_STAMP='٠٩:٢٠ م';", "var BUILD_STAMP='١٠:٢٠ م';", 1)

io.open(p, 'w', encoding='utf-8').write(s)
io.open('/workspace/tashyibat-v2/lib_final.json', 'w', encoding='utf-8').write(json.dumps(secs, ensure_ascii=False, indent=1))
for i, tag in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)):
    io.open('/tmp/z%d.js' % i, 'w', encoding='utf-8').write(tag)
print('patched; items', sum(len(m['subs']) for x in secs for m in x['mains']))
