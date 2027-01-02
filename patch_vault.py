import io, re
p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90])
    s = s.replace(old, new, n)

# ---------- A. byte-aware chunking + parts-first, index-last ----------
rep("""  function writeEnvDoc(envStr){
    var bad=envBad(envStr);
    if(bad)return Promise.reject({status:bad,code:bad,doc:'vaults/'+V.uid,step:'validate'});
    var n=Math.ceil(envStr.length/MAXDOC);
    var first=envStr.slice(0,MAXDOC);
    return patchField('env',{stringValue:first},'env').then(function(r){
      var got=docEnvLen(r);
      if(got!==first.length)throw{status:'shortwrite',doc:'vaults/'+V.uid,step:'env',sent:first.length,got:got};
      return patchField('parts',{integerValue:String(n)},'parts');
    }).then(function(){
      return patchField('len',{integerValue:String(envStr.length)},'len');
    }).then(function(){
      var chain=Promise.resolve();
      for(var k=1;k<n;k++){
        (function(idx){
          chain=chain.then(function(){
            var seg=envStr.slice(idx*MAXDOC,(idx+1)*MAXDOC);
            return api('PATCH','vaults/'+V.uid+'/parts/'+idx+'?updateMask.fieldPaths=d',{fields:{d:{stringValue:seg}}}).catch(function(e){throw{status:(e&&e.status)||'net',doc:'vaults/'+V.uid+'/parts/'+idx,step:'part'+idx,server:(e&&e.body&&e.body.error&&e.body.error.message)||''}}).then(function(rr){
              var got=rr&&rr.fields&&rr.fields.d?rr.fields.d.stringValue.length:0;
              if(got!==seg.length)throw{status:'shortwrite',doc:'vaults/'+V.uid+'/parts/'+idx,step:'part'+idx,sent:seg.length,got:got};
            });
          });
        })(k);
      }
      return chain;
    });
  }""",
"""  /* التقسيم بالبايت الحقيقي (UTF-8) مش بعدد الحروف، والكتابة بالترتيب:
     الأجزاء الأول، والـdocument الرئيسي في الآخر — فلو أي كتابة فشلت تفضل النسخة القديمة سليمة. */
  var ENC8=null;
  function utf8Len(str){
    try{ if(!ENC8)ENC8=new TextEncoder(); return ENC8.encode(str).length; }catch(e){ return str.length*2; }
  }
  function splitBytes(str,maxBytes){
    var out=[],cur='',curBytes=0;
    for(var i=0;i<str.length;i++){
      var ch=str.charAt(i);
      var b=utf8Len(ch);
      if(curBytes+b>maxBytes&&cur){out.push(cur);cur='';curBytes=0}
      cur+=ch;curBytes+=b;
    }
    if(cur)out.push(cur);
    return out;
  }
  var MAXBYTES=560000;
  function writeEnvDoc(envStr){
    var bad=envBad(envStr);
    if(bad)return Promise.reject({status:bad,code:bad,doc:'vaults/'+V.uid,step:'validate'});
    var segs=splitBytes(envStr,MAXBYTES);
    var n=segs.length;
    var chain=Promise.resolve();
    for(var k=1;k<n;k++){
      (function(idx){
        chain=chain.then(function(){
          var seg=segs[idx];
          return api('PATCH','vaults/'+V.uid+'/parts/'+idx+'?updateMask.fieldPaths=d',{fields:{d:{stringValue:seg}}}).catch(function(e){throw{status:(e&&e.status)||'net',doc:'vaults/'+V.uid+'/parts/'+idx,step:'part'+idx,server:(e&&e.body&&e.body.error&&e.body.error.message)||''}}).then(function(rr){
            var got=rr&&rr.fields&&rr.fields.d?rr.fields.d.stringValue.length:0;
            if(got!==seg.length)throw{status:'shortwrite',doc:'vaults/'+V.uid+'/parts/'+idx,step:'part'+idx,sent:seg.length,got:got};
          });
        });
      })(k);
    }
    return chain.then(function(){
      return patchField('env',{stringValue:segs[0]},'env');
    }).then(function(r){
      var got=docEnvLen(r);
      if(got!==segs[0].length)throw{status:'shortwrite',doc:'vaults/'+V.uid,step:'env',sent:segs[0].length,got:got};
      return patchField('parts',{integerValue:String(n)},'parts');
    }).then(function(){
      return patchField('len',{integerValue:String(envStr.length)},'len');
    });
  }""")

# ---------- B. library archive out of the synced state (device-local in IndexedDB) ----------
rep("""  if(!Array.isArray(S.libArch))S.libArch=[];
  var n=0,now=Date.now();""",
"""  var n=0,now=Date.now();
  var _arch=libArchLoad();""")
rep("""          S.libArch.push({id:'arc'+now.toString(36)+'_'+(n++),kind:k,sec:String(sec.s||''),main:String(m.n||''),si:si,mi:mi,xi:xi,sub:JSON.parse(JSON.stringify(x)),at:now,keep:1});""",
"""          _arch.push({id:'arc'+now.toString(36)+'_'+(n++),kind:k,sec:String(sec.s||''),main:String(m.n||''),si:si,mi:mi,xi:xi,sub:JSON.parse(JSON.stringify(x)),at:now,keep:1});""")
rep("""  S.tpl={};S.tplV=0;S.libGen=2;
  try{save()}catch(e){}
  return n;""",
"""  S.tpl={};S.tplV=0;S.libGen=2;
  libArchSave(_arch);
  try{save()}catch(e){}
  return n;""")

# archive accessors + IDB store
rep("""function libArchMigrate(){""",
"""var LIBARCH=null;
function libArchLoad(){
  if(Array.isArray(LIBARCH))return LIBARCH;
  LIBARCH=[];
  try{
    var raw=localStorage.getItem('tashyibat2.libarch.v1');
    if(raw){var a=JSON.parse(raw);if(Array.isArray(a))LIBARCH=a}
  }catch(e){}
  return LIBARCH;
}
function libArchSave(arr){
  LIBARCH=Array.isArray(arr)?arr:(LIBARCH||[]);
  try{
    while(true){
      try{localStorage.setItem('tashyibat2.libarch.v1',JSON.stringify(LIBARCH));break}
      catch(e){
        if(LIBARCH.length>40){LIBARCH=LIBARCH.slice(Math.floor(LIBARCH.length/2));continue}
        break;
      }
    }
  }catch(e){}
  return LIBARCH;
}
function libArchMigrate(){""")

# reads/writes of S.libArch -> archive store
rep("    var _arch=(S.libArch||[]);", "    var _arch=libArchLoad();")
rep("    var _aa=(S.libArch||[]).filter(function(x){return x.id===id})[0];", "    var _aa=libArchLoad().filter(function(x){return x.id===id})[0];")
rep("      S.libArch=(S.libArch||[]).filter(function(x){return x.id!==_aa.id});", "      libArchSave(libArchLoad().filter(function(x){return x.id!==_aa.id}));")
rep("""        if(!Array.isArray(S.libArch))S.libArch=[];
        S.libArch.push({id:'arc'+Date.now().toString(36)+'_'+Math.random().toString(36).slice(2,6),kind:TPLV.k,sec:String(cur[dS].s||''),main:String(cur[dS].mains[dM].n||''),si:dS,mi:dM,xi:dX,sub:JSON.parse(JSON.stringify(gone)),at:Date.now(),keep:1});""",
"""        var _ar=libArchLoad();
        _ar.push({id:'arc'+Date.now().toString(36)+'_'+Math.random().toString(36).slice(2,6),kind:TPLV.k,sec:String(cur[dS].s||''),main:String(cur[dS].mains[dM].n||''),si:dS,mi:dM,xi:dX,sub:JSON.parse(JSON.stringify(gone)),at:Date.now(),keep:1});
        libArchSave(_ar);""")

# ---------- C. prune library copies that equal the built-in library ----------
rep("""  var snapshot=JSON.stringify(S);""",
"""  try{
    if(S&&S.tpl&&typeof S.tpl==='object'){
      Object.keys(S.tpl).forEach(function(k){
        try{
          if(JSON.stringify(S.tpl[k])===JSON.stringify(tplFilter(k)))delete S.tpl[k];
        }catch(e){}
      });
    }
  }catch(e){}
  var snapshot=JSON.stringify(S);""")

# ---------- D. show the server message in the sync error line ----------
rep("""  if(st==='400')return 'السحابة رفضت الرفع (400)'+at+' — النسخة كبيرة أو فيها خطأ';""",
"""  if(st==='400'){var srv=(window.CLOUDLASTERR&&window.CLOUDLASTERR.server)||'';return 'السحابة رفضت الرفع (400)'+at+' — النسخة كبيرة أو فيها خطأ'+(srv?(' · '+srv):'')}""")

s = s.replace('var TPL_VER=283;', 'var TPL_VER=284;', 1)
s = s.replace('<meta name="tplver" content="283">', '<meta name="tplver" content="284">', 1)
s = s.replace("var BUILD_STAMP='٠٩:٠٠ م';", "var BUILD_STAMP='٠٩:٢٠ م';", 1)
io.open(p, 'w', encoding='utf-8').write(s)
for i, tag in enumerate(re.findall(r'<script[^>]*>(.*?)</script>', s, re.S)):
    io.open('/tmp/u%d.js' % i, 'w', encoding='utf-8').write(tag)
print('patched')
