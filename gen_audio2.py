import io, os, json, urllib.parse, urllib.request, concurrent.futures

LIB = json.load(io.open('/workspace/tashyibat-v2/lib_final.json', encoding='utf-8'))
OUT = '/workspace/tashyibat-v2/audio'

def h(t):
    x = t or ''
    v = 5381
    for ch in x:
        v = ((v << 5) + v + ord(ch)) & 0xFFFFFFFF
        if v >= 2**31:
            v -= 2**32
    v &= 0xFFFFFFFF
    digits = '0123456789abcdefghijklmnopqrstuvwxyz'
    s = ''
    n = v
    if n == 0:
        s = '0'
    while n:
        s = digits[n % 36] + s
        n //= 36
    return 'v1_%d_%s' % (len(x), s)

def url(t):
    return 'https://code.responsivevoice.org/getvoice.php?t=' + urllib.parse.quote(t) + '&tl=ar&sv=g1&vn=&c=mp3'

KEEP_EXTRA = ['الملاحظات مش هتتقرا من غير نت', 'تقرير المشروع', 'البنود', 'الصوت المحفوظ', 'صوت النت']

texts = set(KEEP_EXTRA)
for sec in LIB:
    texts.add(sec['s'])
    for m in sec['mains']:
        for sub in m['subs']:
            texts.add(sub['n'])

newkeys = set(h(t) for t in texts)
# number clips stay
for f in os.listdir(OUT):
    if not f.endswith('.mp3'):
        continue
    k = f[:-4]
    if k.startswith('d') and k[1:].isdigit():
        newkeys.add(k)
    elif k.startswith('n') and k[1:].isdigit():
        newkeys.add(k)

# remove retired clips
removed = 0
for f in os.listdir(OUT):
    if not f.endswith('.mp3'):
        continue
    k = f[:-4]
    if k not in newkeys:
        os.remove(os.path.join(OUT, f))
        removed += 1

todo = []
for t in texts:
    k = h(t)
    path = os.path.join(OUT, k + '.mp3')
    if not (os.path.exists(path) and os.path.getsize(path) > 1000):
        todo.append((k, t))

def fetch(item):
    k, t = item
    for _ in range(3):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url(t), headers={'User-Agent': 'Mozilla/5.0'}), timeout=40)
            d = r.read()
            if r.status == 200 and len(d) > 1000:
                io.open(os.path.join(OUT, k + '.mp3'), 'wb').write(d)
                return 1
        except Exception:
            pass
    return 0

ok = 0
if todo:
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:
        ok = sum(ex.map(fetch, todo))

keys = sorted(f[:-4] for f in os.listdir(OUT) if f.endswith('.mp3'))
io.open('/workspace/tashyibat-v2/audio_keys.json', 'w').write(json.dumps(keys, separators=(',', ':')))
total = sum(os.path.getsize(os.path.join(OUT, k + '.mp3')) for k in keys)
print(json.dumps({'generated': ok, 'removed': removed, 'clips': len(keys), 'mb': round(total / 1048576, 2)}))
