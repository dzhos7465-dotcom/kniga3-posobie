// Превью ссылок «живой книги» книги 3 (WhatsApp / Telegram), 1200×630, оранжевые под обложку книги 3. Устроены как утверждённые Джо превью книги 2 (01.12.2026).
// Запуск: node tools/make_kniga_previews.js → docs/kniga/<N>.jpg (урок), docs/kniga/index.jpg (главная),
// docs/kniga/dz/l<N>-<часть>.jpg (домашка: оранжевый фон, красная лента «Домашнее задание», тетрадный лист, наклейка части).
// Потом python3 build_kniga.py (вписывает og:-теги с ?v=<хеш картинки>).
// Обложка урока — lessons/urokN/img/card.jpg (та же, что на карточке главной), если нет — scene.jpg; русские названия — RU из src/glavnaya.html.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const root = path.resolve(__dirname, '..');
const LESSONS = {}, KNIGA = {};
eval(fs.readFileSync(root + '/lessons/book.js', 'utf8') + ';globalThis.BOOK=BOOK');
const RU = eval('(' + fs.readFileSync(root + '/src/glavnaya.html', 'utf8').match(/const RU=(\{[^}]*\})/)[1] + ')');
const NUMS = [];
for (const d of fs.readdirSync(root + '/lessons')) {
  const m = d.match(/^urok(\d+)$/); if (!m || !fs.existsSync(`${root}/lessons/${d}/data.js`)) continue;
  eval(fs.readFileSync(`${root}/lessons/${d}/data.js`, 'utf8'));
  if (fs.existsSync(`${root}/lessons/${d}/kniga.js`)) { eval(fs.readFileSync(`${root}/lessons/${d}/kniga.js`, 'utf8')); NUMS.push(+m[1]); }
}
NUMS.sort((a, b) => a - b);
// повторения «هَلْ تَذْكُرُونَ؟»: lessons/povtorK -> docs/kniga/rK.jpg (коллаж из картинок слов повторения)
const REVS = []; // в книге 3 пока не используется
for (const d of fs.readdirSync(root + '/lessons')) {
  const m = d.match(/^povtor(\d+)$/); if (!m || !fs.existsSync(`${root}/lessons/${d}/data.js`)) continue;
  eval(fs.readFileSync(`${root}/lessons/${d}/data.js`, 'utf8')); REVS.push({ k: 'r' + m[1], dir: d });
}
const F = f => 'data:font/woff2;base64,' + fs.readFileSync(root + '/tools/fonts/' + f).toString('base64');
const sc = n => { const d = `${root}/lessons/urok${n}/img/`, f = fs.existsSync(d + 'card.jpg') ? 'card.jpg' : 'scene.jpg'; return 'data:image/jpeg;base64,' + fs.readFileSync(d + f).toString('base64'); };
const css = `@font-face{font-family:Lalezar;src:url(${F('lalezar-arabic-400-normal.woff2')});unicode-range:U+0600-06FF}
@font-face{font-family:Naskh;font-weight:700;src:url(${F('noto-naskh-arabic-arabic-700-normal.woff2')})}
@font-face{font-family:Nunito;font-weight:900;src:url(${F('nunito-cyrillic-900-normal.woff2')});unicode-range:U+0400-04FF}
@font-face{font-family:Nunito;font-weight:900;src:url(${F('nunito-latin-900-normal.woff2')});unicode-range:U+0000-03FF,U+2000-206F}
*{box-sizing:border-box;margin:0}
body{width:1200px;height:630px;overflow:hidden;position:relative;font-family:Nunito;background:linear-gradient(160deg,#ffc463 0%,#f8992c 30%,#ee7a12 64%,#b9530a 100%)}
.dots{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 3px,transparent 3px);background-size:38px 38px}
.gold{background:linear-gradient(180deg,#ffe07a,#ffc21a);color:#3b2a00;box-shadow:inset 0 4px 0 rgba(255,255,255,.6),0 8px 0 #c98a00,0 18px 30px rgba(60,20,0,.35)}
.num{background:linear-gradient(180deg,#7a3a10,#4a2008);color:#ffd34d;box-shadow:inset 0 3px 0 rgba(255,255,255,.18),0 8px 0 #2b1406,0 18px 30px rgba(60,20,0,.35)}
.ar{font-family:Naskh;font-weight:700;direction:rtl}
.btn{display:inline-block;padding:18px 34px;border-radius:24px;font:900 34px/1 Nunito}
.wh{color:#fff;text-shadow:0 5px 0 rgba(90,35,0,.3)}`;
const pg = body => `<!DOCTYPE html><html><head><meta charset="utf-8"><style>${css}</style></head><body><div class="dots"></div>${body}</body></html>`;
const lesson = n => { const b = BOOK[n - 1]; return pg(`
<div style="position:absolute;right:40px;top:70px;width:600px;height:450px;border-radius:44px;background:#fff;padding:14px;transform:rotate(3deg);box-shadow:0 30px 60px rgba(0,0,0,.3)">
<div style="width:100%;height:100%;border-radius:32px;background:url(${sc(n)}) center/cover"></div></div>
<div style="position:absolute;left:60px;top:56px;width:520px">
<div style="display:flex;align-items:center;gap:22px"><div class="num" style="width:110px;height:110px;border-radius:32px;display:grid;place-items:center;font:92px/1 Lalezar">${b.n}</div>
<div style="font:900 30px/1.25 Nunito;color:#fff">Живая книга<br><span style="opacity:.8">Книга 3 · урок ${n}</span></div></div>
<div class="ar wh" style="font-size:90px;line-height:1.3;text-align:left;margin-top:18px">${b.t}</div>
<div style="font:900 40px/1.2 Nunito;color:#fff;margin-top:2px">${RU[n]}</div>
<div style="font:900 30px/1.2 Nunito;color:#fff1d6;margin-top:6px">${b.p}</div>
<div class="btn gold" style="margin-top:26px">▶ Открыть урок</div></div>`); };
const dz = (n, part, sub) => { const b = BOOK[n - 1]; return pg(`
<div style="position:absolute;right:46px;top:66px;width:590px;height:460px;border-radius:40px;padding:16px 16px 16px 46px;transform:rotate(3deg);box-shadow:0 30px 60px rgba(0,0,0,.3);
 background:#fffdf4 repeating-linear-gradient(180deg,transparent 0 37px,#cfe0f5 37px 39px)">
<div style="position:absolute;left:26px;top:0;bottom:0;width:3px;background:#f08a8a"></div>
<div style="width:100%;height:100%;border-radius:28px;background:url(${sc(n)}) center/cover;border:5px solid #fff"></div>
<div style="position:absolute;right:-28px;top:-34px;width:150px;height:150px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#ff8a7a,#e5483a);border:7px solid #fff;
 box-shadow:0 12px 24px rgba(0,0,0,.3);display:grid;place-items:center;text-align:center;color:#fff;transform:rotate(-12deg)">
 <div><div style="font:900 24px/1 Nunito">часть</div><div style="font:900 72px/0.95 Nunito">${part}</div></div></div></div>
<div style="position:absolute;left:0;top:44px;padding:16px 34px 16px 60px;border-radius:0 26px 26px 0;background:linear-gradient(180deg,#ff8a7a,#e5483a);
 box-shadow:inset 0 3px 0 rgba(255,255,255,.35),0 8px 0 #b8322a,0 16px 26px rgba(0,0,0,.25);font:900 40px/1 Nunito;color:#fff;letter-spacing:2px">✏️ ДОМАШНЕЕ ЗАДАНИЕ</div>
<div style="position:absolute;left:60px;top:150px;width:500px">
<div style="display:flex;align-items:center;gap:20px"><div class="num" style="width:96px;height:96px;border-radius:28px;display:grid;place-items:center;font:80px/1 Lalezar;flex:none">${b.n}</div>
<div class="ar wh" style="font-size:80px;line-height:1.3">${b.t}</div></div>
<div style="font:900 36px/1.2 Nunito;color:#fff;margin-top:14px">Урок ${n} · ${RU[n]}</div>
<div style="font:900 30px/1.25 Nunito;color:#fff1d6;margin-top:8px">${sub.replace(/стр\. (\S+)$/, '<span style="white-space:nowrap">стр. $1</span>')}</div>
<div class="btn gold" style="margin-top:28px">▶ Начать домашку</div></div>`); };
// главная: название книги, цифра ٣, 8 плиток уроков; у урока без картинки — плитка цвета урока с названием (появится картинка — перезапустить)
const main = () => pg(`
<div style="position:absolute;left:0;right:0;top:30px;text-align:center;color:#fff">
<div style="display:flex;justify-content:center;align-items:center;gap:30px">
<div class="ar wh" style="font-size:80px;line-height:1.3">الْعَرَبِيَّةُ بَيْنَ يَدَيْ أَوْلَادِنَا</div>
<div class="num" style="width:120px;height:120px;border-radius:34px;display:grid;place-items:center;font:100px/1 Lalezar">٣</div></div>
<div style="font:900 36px/1.2 Nunito;margin-top:10px;text-shadow:0 3px 0 rgba(90,35,0,.25)">Живая книга · книга 3 · 8 уроков</div></div>
<div style="position:absolute;left:40px;right:40px;bottom:34px;display:grid;grid-template-columns:repeat(4,1fr);gap:18px;direction:rtl">
${BOOK.slice(0, 8).map((b, i) => { const has = NUMS.includes(i + 1);
 return `<div style="height:150px;border-radius:26px;${has ? `background:#fff url(${sc(i + 1)}) center/cover` : `background:linear-gradient(160deg,#fff8ec,#ffe6c4)`};border:5px solid #fff;box-shadow:0 10px 22px rgba(60,20,0,.25);position:relative;display:grid;place-items:center">
${has ? '' : `<div class="ar" style="font-size:${b.t.length > 16 ? 25 : 32}px;line-height:1.3;color:#7a3a10;padding:0 10px 0 64px;text-align:center">${b.t}</div>`}
<div style="position:absolute;left:10px;bottom:-14px;width:62px;height:62px;border-radius:20px;background:${b.c};border:5px solid #fff;display:grid;place-items:center;font:46px/1 Lalezar;color:#fff">${b.n}</div></div>` }).join('')}</div>`);
(async () => {
  const br = await chromium.launch({ executablePath: fs.existsSync('/usr/bin/google-chrome') ? '/usr/bin/google-chrome' : undefined }), p = await br.newPage({ viewport: { width: 1200, height: 630 } });
  const shot = async (html, out) => { await p.setContent(html); await p.waitForTimeout(200);
    await p.screenshot({ path: out, type: 'jpeg', quality: 84 }); console.log(path.relative(root, out)); };
  fs.mkdirSync(root + '/docs/kniga/dz', { recursive: true });
  for (const n of NUMS) await shot(lesson(n), `${root}/docs/kniga/${n}.jpg`);
  for (const n of Object.keys(LESSONS)) for (const [i, P] of (LESSONS[n].DZ || []).entries())
    await shot(dz(+n, i + 1, P.t), `${root}/docs/kniga/dz/l${n}-${i + 1}.jpg`);
  await shot(main(), `${root}/docs/kniga/index.jpg`);
  await br.close();
})();
