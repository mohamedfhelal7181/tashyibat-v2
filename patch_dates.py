import io, re
p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new, n)

# ---- form: dates + daily log ----
rep("""    fld('ملاحظات','<textarea id="f-note" rows="2" placeholder="أي حاجة تحب تكتبها عن البند ده" style="width:100%;border:1px solid #dfe6e4;border-radius:10px;padding:9px 11px;font-family:inherit;font-size:13.5px;resize:vertical">'+esc(it.note||'')+'</textarea>')+""",
"""    fld('ملاحظات','<textarea id="f-note" rows="2" placeholder="أي حاجة تحب تكتبها عن البند ده" style="width:100%;border:1px solid #dfe6e4;border-radius:10px;padding:9px 11px;font-family:inherit;font-size:13.5px;resize:vertical">'+esc(it.note||'')+'</textarea>')+
    '<div style="display:flex;gap:8px"><div style="flex:1">'+fld('بداية العمل','<input id="f-sd" type="date" value="'+esc(it.sd||'')+'" style="width:100%">')+'</div>'+
    '<div style="flex:1">'+fld('نهاية العمل','<input id="f-ed" type="date" value="'+esc(it.ed||'')+'" style="width:100%">')+'</div></div>'+
    '<div class="tiny" style="font-weight:800;margin:2px 2px 6px">سجل الأيام — كل يوم بسطر</div>'+
    '<div id="f-logs" class="card tight" style="padding:8px 10px">'+lgRowsHTML(it)+'</div>'+
    '<button type="button" class="btn sm ghost" data-act="lg-add" style="width:100%;margin:6px 0 12px;font-size:12.5px">＋ ضيف يوم</button>'+""")

# ---- helpers ----
rep("""function ulPlaces(it){""",
"""function lgToday(){var d=new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
function lgRowHTML(d,t){
  return '<div class="lg-row" style="display:flex;gap:6px;align-items:center;margin-bottom:6px">'+
    '<input class="lg-d" type="date" value="'+esc(d||lgToday())+'" style="width:130px;height:38px;border:1px solid #cbd5e1;border-radius:10px;padding:0 6px;font-family:inherit;font-size:12px">'+
    '<input class="lg-t" type="text" value="'+esc(t||'')+'" placeholder="عملت إيه النهارده" style="flex:1;height:38px;border:1px solid #cbd5e1;border-radius:10px;padding:0 8px;font-family:inherit;font-size:13px">'+
    '<button type="button" class="btn sm ghost" data-act="lg-del" style="padding:5px 8px;font-size:12px;color:#b42318">✕</button></div>';
}
function lgRowsHTML(it){
  var ls=(it&&it.logs&&it.logs.length)?it.logs:[{d:lgToday(),t:''}];
  return ls.map(function(x){return lgRowHTML(x.d,x.t)}).join('');
}
function lgRead(){
  var box=document.getElementById('f-logs');if(!box)return [];
  var out=[];
  [].slice.call(box.querySelectorAll('.lg-row')).forEach(function(r){
    var d=r.querySelector('.lg-d'),t=r.querySelector('.lg-t');
    var dv=d?String(d.value||'').trim():'';
    var tv=t?String(t.value||'').trim():'';
    if(!tv)return;
    out.push({d:dv||lgToday(),t:tv});
  });
  return out;
}
function ulPlaces(it){""")

# ---- save ----
rep("""    try{var _nt2=document.getElementById('f-note');if(_nt2)rec.note=_nt2.value||''}catch(e){}""",
"""    try{var _nt2=document.getElementById('f-note');if(_nt2)rec.note=_nt2.value||''}catch(e){}
    try{var _sd=document.getElementById('f-sd');if(_sd)rec.sd=_sd.value||''}catch(e){}
    try{var _ed=document.getElementById('f-ed');if(_ed)rec.ed=_ed.value||''}catch(e){}
    try{rec.logs=lgRead()}catch(e){}""")

# ---- handlers ----
rep("""  if(act==='ul-add'){""",
"""  if(act==='lg-add'){
    var _lb=document.getElementById('f-logs');
    if(_lb){var _d=document.createElement('div');_d.innerHTML=lgRowHTML(lgToday(),'');_lb.appendChild(_d.firstChild);
      var _ins=_lb.querySelectorAll('.lg-t');if(_ins.length)_ins[_ins.length-1].focus();}
    return;
  }
  if(act==='lg-del'){
    var _lr=t.closest?t.closest('.lg-row'):null;
    if(_lr&&_lr.parentNode)_lr.parentNode.removeChild(_lr);
    return;
  }
  if(act==='ul-add'){""")

# ---- row display ----
rep("""        (it.note?'<div class="tiny" style="line-height:1.8;color:#334155;margin:2px 0">📝 '+esc(it.note)+'</div>':'')+""",
"""        (it.note?'<div class="tiny" style="line-height:1.8;color:#334155;margin:2px 0">📝 '+esc(it.note)+'</div>':'')+
        ((it.sd||it.ed)?'<div class="tiny muted" style="margin:2px 0">📅 '+(it.sd?esc(fmtDate(it.sd)):'—')+' ← '+(it.ed?esc(fmtDate(it.ed)):'—')+'</div>':'')+
        ((it.logs&&it.logs.length)?'<div class="tiny muted" style="margin:2px 0">🗓 '+it.logs.length+' يوم مسجل — آخرها '+esc(fmtDate(it.logs[it.logs.length-1].d))+'</div>':'')+""")

s = s.replace('var TPL_VER=288;', 'var TPL_VER=289;', 1)
s = s.replace('<meta name="tplver" content="288">', '<meta name="tplver" content="289">', 1)
io.open(p, 'w', encoding='utf-8').write(s)
for i, tag in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)):
    io.open('/tmp/ii%d.js' % i, 'w', encoding='utf-8').write(tag)
print('ok')
