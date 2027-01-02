import io, re, json, os, urllib.parse, urllib.request, concurrent.futures

SURVEY = {
 'هدم وتجهيز الموقع': 'معاينة الموقع وتحديد اللي هيتشال ورفع المقاسات قبل التكسير.',
 'مباني': 'معاينة الحوائط والفتحات ورفع المقاسات قبل البناء.',
 'محارة': 'معاينة الأسطح والمناسيب ورفع مقاسات المحارة.',
 'سباكة': 'معاينة نقاط المية والصرف ورفع المقاسات قبل التأسيس.',
 'كهرباء': 'معاينة النقاط واللوحة ورفع المقاسات قبل التأسيس.',
 'دهانات': 'معاينة الأسطح وحالة المعجون ورفع المقاسات.',
 'بلاط ورخام': 'معاينة الأرضيات والمناسيب ورفع مقاسات البلاط.',
 'عزل': 'معاينة الأسطح والرطوبة ورفع مقاسات العزل.',
 'جبس بورد وأسقف': 'معاينة الأسقف والمناسيب ورفع المقاسات قبل الهيكل.',
 'نجارة': 'معاينة الفتحات والحلوق ورفع مقاسات الأبواب والخزائن.',
 'ألوميتال وزجاج': 'معاينة الفتحات ورفع مقاسات الشبابيك والألوميتال.',
 'شتر': 'معاينة الفتحات ورفع مقاسات الشتر قبل العلبة.',
 'تكييف': 'معاينة أماكن الوحدات والمسارات ورفع المقاسات.',
 'ستاير': 'معاينة الشبابيك ورفع مقاسات الستاير.',
 'سمارت هوم': 'معاينة النقاط والشبكة ورفع المقاسات قبل التأسيس.',
 'واجهات وتشطيب خارجي': 'معاينة الواجهة ورفع المقاسات قبل التكسية.',
 'زراعة ولاندسكيب': 'معاينة الجاردن ومصدر المية والكهربا ورفع المقاسات.',
 'حمام سباحة وشلالات': 'معاينة المكان والمنسوب ورفع مقاسات المسبح.',
 'مصعد': 'معاينة بئر المصعد والكهربا ورفع المقاسات.',
 'إدارة الموقع': 'معاينة الموقع وتحديد أماكن التشوين والسقالات والحماية.',
 'تسليم': 'معاينة نهائية ورفع ملاحظات التسليم ومقاساتها.',
}

p = '/workspace/tashyibat-v2/app.html'
s = io.open(p, encoding='utf-8').read()
lib = json.loads(re.search(r'var TPL_LIB=(\[.*?\]);var TPL_VER', s, re.S).group(1))

for sec in lib:
    desc = SURVEY.get(sec['s'], 'معاينة الموقع ورفع المقاسات قبل التنفيذ.')
    item = {'n': 'معاينة ورفع مقاسات', 'u': '', 'ul': 1, 'dz': desc}
    main = sec['mains'][0]
    if any(x.get('n') == 'معاينة ورفع مقاسات' for x in main['subs']):
        continue
    main['subs'] = [item] + main['subs']

s = re.sub(r'var TPL_LIB=(\[.*?\]);var TPL_VER',
           lambda m: 'var TPL_LIB=' + json.dumps(lib, ensure_ascii=False, separators=(',', ':')) + ';var TPL_VER',
           s, count=1, flags=re.S)
s = s.replace('var TPL_VER=292;', 'var TPL_VER=293;', 1)
s = s.replace('<meta name="tplver" content="292">', '<meta name="tplver" content="293">', 1)
io.open(p, 'w', encoding='utf-8').write(s)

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
    io.open('/tmp/nn%d.js' % i, 'w', encoding='utf-8').write(tag)
print(json.dumps({'items': sum(len(m['subs']) for x in lib for m in x['mains']), 'new_clips': ok, 'clips': len(keys)}))
