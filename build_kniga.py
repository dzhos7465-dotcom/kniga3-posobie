#!/usr/bin/env python3
"""«Живая книга»: src/kniga.html + lessons/urokN/{data.js,kniga.js} -> docs/kniga/N.html,
src/glavnaya.html -> docs/kniga/index.html (главная книги).
Отдельно от build.py: старый сайт (docs/index.html, docs/hw) не трогается.
Картинки и звук берутся из docs/a/N/ (их кладёт build.py), адреса с ?h= — как в основном сайте."""
import glob, hashlib, json, os, re, shutil, subprocess, tempfile
root = os.path.dirname(os.path.abspath(__file__))
def run_node(js):
    # код — через временный файл: в Windows команда не длиннее 32 767 знаков, а данные урока больше
    fd, path = tempfile.mkstemp(suffix='.js')
    try:
        with open(fd, 'w', encoding='utf-8', newline='\n') as f:
            f.write(js)
        return subprocess.run(['node', path], stdout=subprocess.PIPE, encoding='utf-8', check=True).stdout
    finally:
        os.remove(path)
os.makedirs(f'{root}/docs/kniga/fonts', exist_ok=True)
for f in glob.glob(f'{root}/tools/fonts/*.woff2'):
    shutil.copy(f, f'{root}/docs/kniga/fonts/')
book = open(f'{root}/lessons/book.js', encoding='utf-8').read()
src = open(f'{root}/src/kniga.html', encoding='utf-8').read()
def assets(d, n):
    # одинаковое имя у картинки и звука ломает урок (звук подменяется картинкой) — остановить сборку
    im = {os.path.splitext(os.path.basename(f))[0] for f in glob.glob(f'{d}/img/*')}
    au = {os.path.splitext(os.path.basename(f))[0] for f in glob.glob(f'{d}/audio/*')}
    if im & au:
        raise SystemExit(f'Урок {n}: одинаковые имена картинки и звука: {sorted(im & au)}')
    A = {}
    for f in sorted(glob.glob(f'{d}/img/*') + glob.glob(f'{d}/audio/*')):
        name = os.path.basename(f)
        A[os.path.splitext(name)[0]] = f'../a/{n}/{name}?h=' + hashlib.md5(open(f, 'rb').read()).hexdigest()[:8]
    return A
KN, SCENE, HWP = {}, {}, {}
# Превью ссылок урока и главной: node tools/make_kniga_previews.js -> docs/kniga/N.jpg, index.jpg (запускать до этой сборки).
KSITE = 'https://dzhos7465-dotcom.github.io/kniga3-posobie/kniga/'
def og(title, desc, page, jpg):
    f = f'{root}/docs/kniga/{jpg}'
    v = hashlib.md5(open(f, 'rb').read()).hexdigest()[:8] if os.path.exists(f) else '0'
    return (f'<meta property="og:title" content="{title}">\n<meta property="og:description" content="{desc}">\n'
            f'<meta property="og:type" content="website">\n<meta property="og:url" content="{KSITE}{page}">\n'
            f'<meta property="og:image" content="{KSITE}{jpg}?v={v}">\n<meta property="og:image:width" content="1200">\n'
            f'<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">')
for d in sorted(glob.glob(f'{root}/lessons/urok*')):
    n = int(re.search(r'urok(\d+)$', d).group(1))
    if not os.path.exists(f'{d}/data.js'):
        continue
    os.makedirs(f'{root}/docs/a/{n}', exist_ok=True)
    for f in glob.glob(f'{d}/img/*') + glob.glob(f'{d}/audio/*'):
        shutil.copy(f, f'{root}/docs/a/{n}/')
    A = assets(d, n)
    if 'scene' in A: SCENE[n] = A['scene']
    if 'scene' in A and os.path.exists(f'{d}/img/card.jpg'): SCENE[n] = A['scene'].replace('scene.jpg', 'card.jpg')  # своя картинка для карточки на главной
    js = "const LESSONS={},KNIGA={};" + book + open(f'{d}/data.js', encoding='utf-8').read()
    if os.path.exists(f'{d}/kniga.js'): js += open(f'{d}/kniga.js', encoding='utf-8').read()
    js += f"console.log(JSON.stringify({{t:LESSONS[{n}].meta.t,p:(BOOK[{n}-1]||{{}}).p||'',hw:(LESSONS[{n}].HW||[]).map(p=>p.t),pages:KNIGA[{n}]?[...new Set(KNIGA[{n}].spreads.flatMap(s=>s.halves.map(x=>x.p)))]:null}}))"
    info = json.loads(run_node(js))
    if info['hw']: HWP[n] = info['hw']
    if not info['pages']:
        continue
    KN[n] = {'pages': info['pages']}
    data = ['const LESSONS={},KNIGA={};', book, open(f'{d}/data.js', encoding='utf-8').read(), open(f'{d}/kniga.js', encoding='utf-8').read(),
            f'const N={n},ASSET=' + json.dumps(A, ensure_ascii=False, separators=(',', ':')) + ';']
    title = f'Живая книга · урок {n} · {info["t"]}'
    meta = og(f'Урок {n} · {info["t"]}', f'Живая книга · книга 3 · {info["p"]}', f'{n}.html', f'{n}.jpg')
    open(f'{root}/docs/kniga/{n}.html', 'w', encoding='utf-8', newline='\n').write(
        src.replace('/*TITLE*/', title, 1).replace('/*META*/', meta, 1).replace('/*DATA*/', '\n'.join(data)))
    print(f'docs/kniga/{n}.html')
# ---------- повторения «هَلْ تَذْكُرُونَ؟»: lessons/povtorK/{data.js,kniga.js,img,audio} -> docs/kniga/rK.html ----------
# Картинки и звук копируются в docs/a/rK/ (build.py их не знает, поэтому эта сборка — после build.py).
REV = {}
for d in sorted(glob.glob(f'{root}/lessons/povtor*')):
    if not os.path.exists(f'{d}/data.js'): continue
    n = 'r' + re.search(r'povtor(\d+)$', d).group(1)
    os.makedirs(f'{root}/docs/a/{n}', exist_ok=True)
    for f in glob.glob(f'{d}/img/*') + glob.glob(f'{d}/audio/*'):
        shutil.copy(f, f'{root}/docs/a/{n}/')
    A = assets(d, n)
    js = "const LESSONS={},KNIGA={};" + book + open(f'{d}/data.js', encoding='utf-8').read() + open(f'{d}/kniga.js', encoding='utf-8').read()
    js += f"const L=LESSONS[{json.dumps(n)}];console.log(JSON.stringify({{t:L.meta.t,ru:L.meta.ru,p:L.meta.p,pages:[...new Set(KNIGA[{json.dumps(n)}].spreads.flatMap(s=>s.halves.map(x=>x.p)))]}}))"
    info = json.loads(run_node(js))
    REV[n] = {'pages': info['pages'], 'ru': info['ru'], 'p': info['p']}
    data = ['const LESSONS={},KNIGA={};', book, open(f'{d}/data.js', encoding='utf-8').read(), open(f'{d}/kniga.js', encoding='utf-8').read(),
            f'const N={json.dumps(n)},ASSET=' + json.dumps(A, ensure_ascii=False, separators=(',', ':')) + ';']
    meta = og(f'{info["ru"]} · {info["t"]}', f'Живая книга · книга 3 · {info["p"]}', f'{n}.html', f'{n}.jpg')
    open(f'{root}/docs/kniga/{n}.html', 'w', encoding='utf-8', newline='\n').write(
        src.replace('/*TITLE*/', f'Живая книга · {info["ru"]}', 1).replace('/*META*/', meta, 1).replace('/*DATA*/', '\n'.join(data)))
    print(f'docs/kniga/{n}.html')
# ---------- домашка «живой книги»: LESSONS[N].DZ -> docs/kniga/dz/lN-i.html (src/domashka.html) ----------
# Превью ссылок: node tools/make_kniga_previews.js -> docs/kniga/dz/lN-i.jpg (запускать до этой сборки).
SITE = 'https://dzhos7465-dotcom.github.io/kniga3-posobie/kniga/dz/'
dzsrc = open(f'{root}/src/domashka.html', encoding='utf-8').read()
os.makedirs(f'{root}/docs/kniga/dz', exist_ok=True)
DZP, WL = {}, {}
for d in sorted(glob.glob(f'{root}/lessons/urok*')):
    n = int(re.search(r'urok(\d+)$', d).group(1))
    if not os.path.exists(f'{d}/data.js'): continue
    js = "const LESSONS={};" + book + open(f'{d}/data.js', encoding='utf-8').read() + \
         f"const L=LESSONS[{n}];console.log(JSON.stringify({{dz:L.DZ||null,meta:L.meta,words:L.words.map(w=>({{k:w.k,w:w.w,ru:w.ru}})),dialog:L.dialog,wk:L.WEEK||null,prev:L.PREV||null}}))"
    WL[n] = json.loads(run_node(js))
for n, L in WL.items():
    if not L['dz']: continue
    d = f'{root}/lessons/urok{n}'
    A = {k: '../' + v for k, v in assets(d, n).items()}
    PV = []
    if n - 1 in WL:
        pa = {k: '../' + v for k, v in assets(f'{root}/lessons/urok{n-1}', n - 1).items()}
        PV = [{'k': 'p_' + w['k'], 'w': w['w'], 'img': pa['w_' + w['k']], 'aud': pa['a_' + w['k']]} for w in WL[n - 1]['words'] if 'w_' + w['k'] in pa and 'a_' + w['k'] in pa]
    elif L.get('prev'):  # урок 1 книги 3: прошлый урок — урок 8 книги 2; его картинки pv_*.jpg и звук pva_*.mp3 лежат в папке урока
        PV = [{'k': 'p_' + w['k'], 'w': w['w'], 'ru': w.get('ru', ''), 'img': A['pv_' + w['k']], 'aud': A['pva_' + w['k']]} for w in L['prev'] if 'pv_' + w['k'] in A and 'pva_' + w['k'] in A]
    D = {'n': L['meta']['n'], 'num': n, 't': L['meta']['t'], 'ru': L['meta']['t'], 'words': L['words'], 'dialog': L['dialog'], 'wk': L.get('wk')}
    DZP[n] = [p['t'] for p in L['dz']]
    for i, P in enumerate(L['dz'], 1):
        P = dict(P, i=i)
        name = f'l{n}-{i}'
        jpg = f'{root}/docs/kniga/dz/{name}.jpg'
        v = hashlib.md5(open(jpg, 'rb').read()).hexdigest()[:8] if os.path.exists(jpg) else '0'
        title = f'Домашка · урок {n} · часть {i}'
        meta = (f'<meta property="og:title" content="{title}">\n<meta property="og:description" content="{P["t"]}">\n'
                f'<meta property="og:type" content="website">\n<meta property="og:url" content="{SITE}{name}.html">\n'
                f'<meta property="og:image" content="{SITE}{name}.jpg?v={v}">\n<meta property="og:image:width" content="1200">\n'
                f'<meta property="og:image:height" content="630">\n<meta name="twitter:card" content="summary_large_image">')
        data = 'const D=' + json.dumps(D, ensure_ascii=False, separators=(',', ':')) + ',P=' + json.dumps(P, ensure_ascii=False, separators=(',', ':')) + \
               ',A=' + json.dumps(A, ensure_ascii=False, separators=(',', ':')) + ',PV=' + json.dumps(PV, ensure_ascii=False, separators=(',', ':')) + ';'
        open(f'{root}/docs/kniga/dz/{name}.html', 'w', encoding='utf-8', newline='\n').write(
            dzsrc.replace('/*TITLE*/', title).replace('/*META*/', meta).replace('/*DATA*/', data))
    print(f'docs/kniga/dz/l{n}-*.html', len(L['dz']))
# ---------- экзамен «اِخْتِبَارٌ»: lessons/ekzamen/data.js + src/ekzamen.html -> docs/kniga/ekzamen.html и peresdacha.html ----------
# Превью: node tools/make_kniga_previews.js -> docs/kniga/ekzamen.jpg, peresdacha.jpg (запускать до этой сборки).
# Звук и картинки — из docs/a/N/ (кладёт build.py), ключи в данных «урок/имя файла».
EKZ = None
if os.path.exists(f'{root}/lessons/ekzamen/data.js'):
    ed = open(f'{root}/lessons/ekzamen/data.js', encoding='utf-8').read()
    refs = json.loads(run_node(ed + ";const r=new Set();EKZ.forEach(q=>q.v.forEach(v=>{['au','rau','rau2'].forEach(k=>v[k]&&r.add(v[k]));(v.o||[]).forEach(o=>/^\\d+\\//.test(o)&&r.add(o));(v.m||[]).forEach(p=>/^\\d+\\//.test(p[1])&&r.add(p[1]))}));console.log(JSON.stringify({r:[...r],min:EKZ_MINUTES,n:EKZ.length}))"))
    AL, EA = {}, {}
    for r in refs['r']:
        n, f = r.split('/')
        if n not in AL: AL[n] = assets(f'{root}/lessons/urok{n}', int(n))
        if f not in AL[n]: raise SystemExit(f'экзамен: нет файла {r}')
        EA[r] = AL[n][f]
    th = re.search(r"const TEACH_H='([0-9a-f]+)'", open(f'{root}/src/glavnaya.html', encoding='utf-8').read()).group(1)
    esrc = open(f'{root}/src/ekzamen.html', encoding='utf-8').read()
    for mode, name, title, desc in [('exam', 'ekzamen', 'Экзамен · книга 3 · اِخْتِبَارٌ', f'{refs["n"]} вопросов · {refs["min"]} минут · уроки 1–8'),
                                    ('retake', 'peresdacha', 'Пересдача экзамена · книга 3 · اِخْتِبَارٌ', f'Пересдача · {refs["n"]} вопросов · {refs["min"]} минут')]:
        data = '\n'.join([book, ed, f"const MODE='{mode}',TEACH_H='{th}',ASSET=" + json.dumps(EA, ensure_ascii=False, separators=(',', ':')) + ';'])
        open(f'{root}/docs/kniga/{name}.html', 'w', encoding='utf-8', newline='\n').write(
            esrc.replace('/*TITLE*/', title, 1).replace('/*META*/', og(title, desc, f'{name}.html', f'{name}.jpg'), 1).replace('/*DATA*/', data, 1))
        print(f'docs/kniga/{name}.html')
    EKZ = 1
# ---------- пробный экзамен для урока (Zoom): lessons/proba/data.js + src/proba.html -> docs/kniga/proba.html ----------
# Превью: node tools/make_kniga_previews.js -> docs/kniga/proba.jpg. Ссылка — только в учительском окне «🔗 Домашки» на главной.
PROBA = None
if os.path.exists(f'{root}/lessons/proba/data.js'):
    pd = open(f'{root}/lessons/proba/data.js', encoding='utf-8').read()
    prefs = json.loads(run_node(pd + ";const r=new Set();PROBA.forEach(q=>q.v.forEach(v=>{['au','rau','rau2'].forEach(k=>v[k]&&r.add(v[k]));(v.o||[]).forEach(o=>/^\\d+\\//.test(o)&&r.add(o));(v.m||[]).forEach(p=>/^\\d+\\//.test(p[1])&&r.add(p[1]))}));console.log(JSON.stringify({r:[...r],n:PROBA.length}))"))
    AL, PA = {}, {}
    for r in prefs['r']:
        n, f = r.split('/')
        if n not in AL: AL[n] = assets(f'{root}/lessons/urok{n}', int(n))
        if f not in AL[n]: raise SystemExit(f'пробный экзамен: нет файла {r}')
        PA[r] = AL[n][f]
    title = 'Пробный экзамен · книга 3 · اِخْتِبَارٌ'
    data = '\n'.join([pd, 'const ASSET=' + json.dumps(PA, ensure_ascii=False, separators=(',', ':')) + ';'])
    open(f'{root}/docs/kniga/proba.html', 'w', encoding='utf-8', newline='\n').write(
        open(f'{root}/src/proba.html', encoding='utf-8').read().replace('/*TITLE*/', title, 1)
        .replace('/*META*/', og(title, f'Пробуем вместе · {prefs["n"]} видов вопросов · 3 варианта', 'proba.html', 'proba.jpg'), 1).replace('/*DATA*/', data, 1))
    print('docs/kniga/proba.html')
    PROBA = 1
g = open(f'{root}/src/glavnaya.html', encoding='utf-8').read()
J = lambda o: json.dumps({str(k): v for k, v in o.items()}, ensure_ascii=False, separators=(',', ':'))
g = g.replace('/*META*/', og('Живая книга · «العربية بين يدي أولادنا» · книга 3', 'Все уроки книги 3: слушай, смотри, читай', '', 'index.jpg'), 1)
g = g.replace('/*DATA*/', book + f'\nconst KN={J(KN)},SCENE={J(SCENE)},HWP={J({**HWP, **DZP})},DZN={json.dumps(list(DZP))},REV={json.dumps(REV, ensure_ascii=False)},EKZON={1 if EKZ else 0},PROBAON={1 if PROBA else 0};')
open(f'{root}/docs/kniga/index.html', 'w', encoding='utf-8', newline='\n').write(g)
print('docs/kniga/index.html', list(KN), list(SCENE), list(HWP))
