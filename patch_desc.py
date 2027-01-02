import io, re, json, os, urllib.parse, urllib.request, concurrent.futures

DESC = {
 'تكسير': 'هدم الحوائط والأرضيات وإزالة القديم وتنزيل المخلفات.',
 'مباني': 'بناء الطوب والحوائط والأعتاب والحلوق وقفل الفتحات.',
 'تأسيس محارة': 'طرطشة وبؤج وأوتار وتخشين وأركان قبل الضهارة.',
 'فينش محارة': 'الضهارة والاستلام وضبط الزوايا والمناسيب.',
 'تأسيس تغذية وصرف': 'مواسير المية والصرف من الخزان لكل نقطة، والمحابس والفك الصحي.',
 'بيارة وغرفة تفتيش': 'البيارة أو غرفة التفتيش وغطاها، والوصل على صرف العمومي.',
 'مصيدة زيوت المطبخ': 'مصيدة زيوت على صرف المطبخ قبل البيارة، بغطاها وتنضيفها.',
 'فينش سباكة': 'تركيب الأطقم والخلاطات والسخان والإكسسوار وتجربة كل نقطة.',
 'تأسيس كهرباء': 'مواسير وعلب وأسلاك من اللوحة لكل نقطة، ولوحة التوزيع والتأريض.',
 'فينش كهرباء': 'تركيب المفاتيح والبريزات والكشافات والنجف ولوحة التوزيع.',
 'تأسيس دهانات': 'معجون وسنفرة وبطانة وبرايمر قبل اللون.',
 'فينش دهانات': 'البلاستيك واللون النهائي، ودهان الحديد والأخشاب.',
 'تركيب بلاط ورخام': 'المونة والمنسوب والتركيب والوزرة والجلي.',
 'تأسيس عزل': 'عزل الرطوبة والحرارة قبل البلاط وقبل الدفن.',
 'فينش عزل': 'اختبار العزل والحماية والطبقة النهائية فوقه.',
 'تأسيس جبس بورد وأسقف': 'الهيكل والتعليق والتقوية وبيت الستارة.',
 'فينش جبس بورد وأسقف': 'الألواح والمعجنة والكرانيش والتشطيب.',
 'تأسيس نجارة': 'الحلوق والفتحات وتأسيس الخزائن والمطبخ، والفك.',
 'فينش نجارة': 'الدرف والخزائن والإكسسوار والتشطيب.',
 'تأسيس ألوميتال وزجاج': 'رفع المقاسات وتأسيس الفتحات والتثبيت.',
 'فينش ألوميتال وزجاج': 'الشبابيك والشيش والزجاج والتشطيب.',
 'تأسيس شتر': 'علبة الشتر ومجاريه قبل المحارة.',
 'فينش شتر': 'تركيب الشتر والموتور والتشغيل.',
 'تأسيس تكييف': 'النحاس والصرف والكهربا والفتحات وقاعدة الوحدة.',
 'فينش تكييف': 'تركيب الوحدات والتجربة والتشغيل.',
 'فينش ستاير': 'تركيب الستاير والمجرى والتشغيل.',
 'تأسيس سمارت هوم': 'السلك والشبكة والنقاط والوحدات قبل التشطيب.',
 'فينش سمارت هوم': 'البرمجة والربط والتشغيل.',
 'تأسيس واجهات': 'الشبك والتخشين قبل التكسية.',
 'فينش واجهات': 'التكسية والدهان الخارجي.',
 'تأسيس زراعة ولاندسكيب': 'التربة والري والكهربا وتأسيس الجاردن.',
 'فينش زراعة ولاندسكيب': 'الزراعة والممرات والإنارة.',
 'تأسيس حمام سباحة وشلالات': 'الحفر والخرسانة والعزل والمواسير وغرفة المعدات.',
 'فينش حمام سباحة وشلالات': 'الموزاييك والمعدات والتشغيل.',
 'تأسيس مصعد': 'بئر المصعد والكهربا والتهوية.',
 'فينش مصعد': 'الكابينة والأبواب والتشغيل.',
 'إدارة الموقع': 'تجهيز الموقع وحمايته وتشوين الخامات والسقالات والمخلفات.',
 'تسليم': 'المراجعة النهائية والنظافة وتسليم المشروع.',
}

p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()
lib = json.loads(re.search(r'var TPL_LIB=(\[.*?\]);var TPL_VER', s, re.S).group(1))
missing = []
for sec in lib:
    for m in sec['mains']:
        for sub in m['subs']:
            d = DESC.get(sub['n'])
            if not d:
                missing.append(sub['n'])
            else:
                sub['dz'] = d
s = re.sub(r'var TPL_LIB=(\[.*?\]);var TPL_VER',
           lambda m: 'var TPL_LIB=' + json.dumps(lib, ensure_ascii=False, separators=(',', ':')) + ';var TPL_VER',
           s, count=1, flags=re.S)

s = s.replace('var TPL_VER=289;', 'var TPL_VER=290;', 1)
s = s.replace('<meta name="tplver" content="289">', '<meta name="tplver" content="290">', 1)
io.open(p, 'w', encoding='utf-8').write(s)

# ---- audio: item text is now name + '. ' + description ----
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
    io.open('/tmp/kk%d.js' % i, 'w', encoding='utf-8').write(tag)
print(json.dumps({'missing_desc': missing, 'new_clips': ok, 'clips': len(keys)}))
