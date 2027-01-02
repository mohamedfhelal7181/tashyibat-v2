import io, re
p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

old = """/* No service worker. The app registers nothing, so no saved copy can pin an old
   version on a phone. If an older install left a worker behind, let go of it here. */
if('serviceWorker' in navigator){
  window.addEventListener('load',function(){
    try{
      navigator.serviceWorker.getRegistrations().then(function(rs){
        for(var i=0;i<rs.length;i++){try{rs[i].unregister()}catch(e){}}
      }).catch(function(){});
    }catch(e){}
    try{
      if(window.caches&&caches.keys){caches.keys().then(function(ks){
        for(var i=0;i<ks.length;i++){try{caches.delete(ks[i])}catch(e){}}
      }).catch(function(){});}
    }catch(e){}
  });
}"""

new = r"""/* ===== service worker: التطبيق والمقاطع الصوتية بيشتغلوا من غير نت =====
   النسخة الجديدة بتتشاف أول ما النت يكون موجود، وبنعرض «تحديث» بدل ما نعمل reload تحت إيده.
   الكاش بيتسمى باسم TPL_VER فكل نشر بيمسح القديم، والبيانات (localStorage / IndexedDB) مش بتتمس. */
var SWU={reg:null,ready:false};
function swBar(){
  if(document.getElementById('sw-upd'))return;
  var d=document.createElement('div');
  d.id='sw-upd';
  d.style.cssText='position:fixed;inset-inline:10px;bottom:14px;z-index:9999;background:#0f766e;color:#fff;border-radius:14px;padding:11px 13px;display:flex;align-items:center;gap:10px;box-shadow:0 8px 24px rgba(0,0,0,.25);font-family:inherit';
  d.innerHTML='<div style="flex:1;font-size:13px;font-weight:700">فيه نسخة جديدة من التطبيق</div>'+
    '<button id="sw-upd-go" style="background:#fff;color:#0f766e;border:0;border-radius:10px;padding:8px 14px;font-weight:800;font-family:inherit">تحديث</button>';
  document.body.appendChild(d);
  document.getElementById('sw-upd-go').addEventListener('click',function(){
    try{
      if(SWU.reg&&SWU.reg.waiting)SWU.reg.waiting.postMessage({type:'skip'});
      var done=false;
      navigator.serviceWorker.addEventListener('controllerchange',function(){if(!done){done=true;location.reload()}});
      setTimeout(function(){if(!done){done=true;location.reload()}},1500);
    }catch(e){location.reload()}
  });
}
if('serviceWorker' in navigator){
  window.addEventListener('load',function(){
    try{
      navigator.serviceWorker.register('sw.js?v='+TPL_VER,{scope:'./'}).then(function(reg){
        SWU.reg=reg;SWU.ready=true;
        if(reg.waiting&&navigator.serviceWorker.controller)swBar();
        reg.addEventListener('updatefound',function(){
          var nw=reg.installing;if(!nw)return;
          nw.addEventListener('statechange',function(){
            if(nw.state==='installed'&&navigator.serviceWorker.controller)swBar();
          });
        });
        try{reg.update()}catch(e){}
        setInterval(function(){try{reg.update()}catch(e){}},30*60*1000);
        navigator.serviceWorker.ready.then(function(r){
          var urls=Object.keys(AUD_KEYS||{}).map(function(k){return 'audio/'+k+'.mp3'});
          if(urls.length&&r.active)r.active.postMessage({type:'precache',urls:urls});
        }).catch(function(){});
      }).catch(function(){});
    }catch(e){}
  });
  window.addEventListener('online',function(){try{if(SWU.reg)SWU.reg.update()}catch(e){}});
}"""

assert s.count(old) == 1
s = s.replace(old, new, 1)

# version on screen in the footer line
old2 = "return '<div class=\"tiny muted center\" style=\"margin:16px 0 6px;opacity:.75;letter-spacing:.2px\">الإصدار '+BUILD_STAMP+'</div>';"
assert s.count(old2) == 1
s = s.replace(old2, "return '<div class=\"tiny muted center\" style=\"margin:16px 0 6px;opacity:.75;letter-spacing:.2px\">الإصدار '+BUILD_STAMP+' · نسخة '+TPL_VER+'</div>';", 1)

s = s.replace('var TPL_VER=282;', 'var TPL_VER=283;', 1)
s = s.replace("var BUILD_STAMP='٠٨:٤٥ م';", "var BUILD_STAMP='٠٩:٠٠ م';", 1)
io.open(p, 'w', encoding='utf-8').write(s)
for i, tag in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)):
    io.open('/tmp/s%d.js' % i, 'w', encoding='utf-8').write(tag)
print('patched')
