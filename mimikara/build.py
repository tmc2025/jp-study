#!/usr/bin/env python3
"""Build the Mimikara N3→N1 study site: index.html + days/dayNN.html.
Data: data/n3.json, n2a.json, n2b.json, n1.json, optional data/videos.tsv
(level|pattern|videoId|startSeconds|title). Run: python3 build.py"""
import json, re, html, datetime as dt, time
VER = str(int(time.time()))
from pathlib import Path

ROOT = Path(__file__).resolve().parent
D = ROOT / 'data'
OUT = ROOT / 'days'
OUT.mkdir(exist_ok=True)

def load(n): return json.loads((D / f'{n}.json').read_text('utf-8'))

n3, n2, n1 = load('n3'), load('n2a') + load('n2b'), load('n1')

# ---- book mapping (改訂版 耳から覚える, see research/mimikara_toc.md) ----
G_UNITS = {'N2': [12, 11, 13, 12, 12, 12, 14, 12, 12], 'N1': [13, 13, 13, 13, 12, 13, 14, 17, 12]}
V_UNITS = {
 'N2': ['名詞A','動詞A','形容詞A','名詞B','カタカナA','副詞A＋接続詞','名詞C','動詞B','カタカナB','形容詞B','名詞D','動詞C','副詞B＋連体詞'],
 'N1': ['名詞A','動詞A','形容詞A','名詞B','複合動詞','カタカナA','副詞A＋接続詞','名詞C','動詞B','カタカナB','形容詞B','名詞D','動詞C','副詞B＋連体詞']}
V_TOTAL = {'N2': 1160, 'N1': 1170}

def gunit(level, num):
    acc = 0
    for i, s in enumerate(G_UNITS[level]):
        acc += s
        if num <= acc: return i + 1
    return len(G_UNITS[level])

def book_ref(level, k, ndays):
    """k = 1-based day index within the level."""
    total = sum(G_UNITS[level])
    a, b = (k - 1) * total // ndays + 1, k * total // ndays
    ua, ub = gunit(level, a), gunit(level, b)
    gu = f'Unit {ua:02d}' + (f'–{ub:02d}' if ub != ua else '') + f' (mẫu #{a}–{b})'
    vt = V_TOTAL[level]; names = V_UNITS[level]
    va, vb = (k - 1) * vt // ndays + 1, k * vt // ndays
    ui = min(len(names), (k - 1) * len(names) // ndays + 1)
    vu = f'Unit {ui:02d} {names[ui-1]} (≈ từ #{va}–{vb})'
    return gu, vu, (ua, ub), (ui, ui)

# ---- schedule ----
days = []
def add(level, items, start, ref_fn=None):
    for k, it in enumerate(items, 1):
        d = dict(it); d['level'] = level; d['date'] = start + dt.timedelta(days=k - 1)
        if ref_fn: d['gu'], d['vu'], d['gr'], d['vr'] = ref_fn(k, len(items))
        d['title'] = re.sub(r'^Ngày\s*\d+\s*[:：]\s*', '', d['title'])
        days.append(d)
add('N3', n3, dt.date(2026, 12, 25))
add('N2', n2, dt.date(2026, 12, 27), lambda k, n: book_ref('N2', k, n))
add('N1', n1, dt.date(2027, 2, 16), lambda k, n: book_ref('N1', k, n))
for i, d in enumerate(days, 1): d['n'] = i
days[0]['gr'], days[0]['vr'] = (1, 5), (1, 6)
days[1]['gr'], days[1]['vr'] = (6, 10), (7, 12)

# ---- book audio videos (data/books.tsv: book|edition|unit|from|to|id|start|title) ----
books = []
bf = D / 'books.tsv'
if bf.exists():
    for line in bf.read_text('utf-8').splitlines():
        if line.startswith('#'): continue
        x = [c.strip() for c in line.split('|')]
        if len(x) >= 8 and x[2].isdigit() and re.fullmatch(r'[\w-]{11}', x[5]) and x[6].isdigit():
            books.append(dict(book=x[0], ed=x[1], unit=int(x[2]), fr=x[3], to=x[4], id=x[5], t=int(x[6]), title=x[7]))
def book_links(level, kind, rng, per_unit):
    out = []
    for u in range(rng[0], rng[1] + 1):
        c = [b for b in books if b['book'] == kind + level and b['unit'] == u]
        c.sort(key=lambda b: (b['ed'] != '改訂版', b['t'] == 0))
        for b in c[:per_unit]:
            ts = f"{b['t']//60}:{b['t']%60:02d}"
            rng_s = f" #{b['fr']}–{b['to']}" if b['fr'] else ''
            out.append(f'<li><a target="_blank" href="https://www.youtube.com/watch?v={b["id"]}&t={b["t"]}s">▶ Unit {u}{rng_s} · ⏱ {ts}</a> <span class="ed">{esc(b["ed"])}</span> <small class="muted">{esc(b["title"])}</small></li>')
    if not out: return '<p class="muted">Chưa tìm được video cho phần này.</p>'
    return '<ul class="blinks">' + ''.join(out) + '</ul>'


# ---- videos ----
def norm(p): return re.sub(r'[\[［].*?[\]］]|[〜～~\s（）()・…/／]', '', p)
videos = []
vf = D / 'videos.tsv'
if vf.exists():
    for line in vf.read_text('utf-8').splitlines():
        parts = [x.strip() for x in line.split('|')]
        if len(parts) >= 5 and re.fullmatch(r'[\w-]{11}', parts[2]) and parts[3].isdigit():
            videos.append({'lv': parts[0].upper(), 'p': parts[1], 'k': norm(parts[1]), 'id': parts[2], 't': int(parts[3]), 'title': parts[4]})

def items(p):
    return {norm(x) for x in re.split(r'[、・,，／/]|\s+vs\s+|ＶＳ|VS', re.sub(r'[\[［].*?[\]］]', '', p)) if norm(x)}

def day_videos(d):
    hits = []
    for g in d['g']:
        pi = items(g['p'])
        for v in videos:
            if pi & items(v['p']):
                hits.append({**v, 'p': g['p']}); break
    if not hits:  # fall back to level compilations
        return [v for v in videos if v['lv'] == d['level'] and v['t'] == 0 and ('1時間' in v['title'] or 'Complete' in v['title'])][:2], False
    return hits, True

# ---- html helpers ----
KANJI = r'[\u3400-\u9fff々〆ヵヶ]+'
def ruby(s):
    s = html.escape(s)
    return re.sub(KANJI + r'\[([^\]]+)\]', lambda m: f'<ruby>{m.group(0).split("[")[0]}<rt>{m.group(1)}</rt></ruby>', s)
def plain(s): return re.sub(r'\[[^\]]*\]', '', s)
def esc(s): return html.escape(s, quote=True)
def say(s): return f'<button class="say" data-say="{esc(plain(s))}" title="Đọc">🔊</button>'
WD = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
def fdate(x): return f'{WD[x.weekday()]} {x.day}/{x.month}'
def did(d): return f'day{d["n"]:02d}'

HEAD = '''<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{t}</title><link rel="stylesheet" href="{r}assets/style.css?v={VER}"></head><body data-page="{p}">'''
FOOT = '<script src="{r}assets/app.js?v={VER}"></script></body></html>'

def gcard(g, gid):
    return f'''<div class="card g" data-item="{gid}">
<div class="ph"><span class="pat">{ruby(g["p"])}</span><span class="mean">{esc(g["m"])}</span></div>
<div class="note">{esc(g.get("note",""))}</div>
<div class="ex">{say(g["ex"])}<span class="jp">{ruby(g["ex"])}</span></div>
<div class="vi">{esc(g["vi"])}</div>
<div class="mk"><button data-mark="ok">✓ Nhớ rồi</button><button data-mark="no">✗ Cần ôn</button></div></div>'''

def vrow(v, vid):
    ex = f'<div class="vex">{say(v["ex"])}{ruby(v["ex"])}</div>' if v.get('ex') else ''
    return f'''<div class="vrow" data-item="{vid}"><div class="vw">{say(v["w"])}<span class="jp">{ruby(v["w"])}</span></div>
<div class="vm">{esc(v["m"])}</div>{ex}
<div class="mk"><button data-mark="ok">✓</button><button data-mark="no">✗</button></div></div>'''

def video_block(d):
    vs, exact = day_videos(d)
    srch = ' · '.join(f'<a target="_blank" href="https://www.youtube.com/results?search_query={esc(plain(g["p"]).replace("〜",""))}+{d["level"]}+文法">{ruby(g["p"])}</a>' for g in d['g'])
    if not vs:
        return f'<section class="video"><h2>🎬 Video</h2><p class="muted">Chưa có video đã kiểm mốc cho ngày này. Tìm nhanh trên YouTube: {srch}</p></section>'
    first = vs[0]
    btns = ''.join(f'<button class="jump" data-id="{v["id"]}" data-t="{v["t"]}">⏱ {ruby(v["p"])} <small>{v["t"]//60}:{v["t"]%60:02d}</small></button>' for v in vs)
    links = ''.join(f'<li><a target="_blank" href="https://www.youtube.com/watch?v={v["id"]}&t={v["t"]}s">{ruby(v["p"])} — {esc(v["title"])} ({v["t"]//60}:{v["t"]%60:02d})</a></li>' for v in vs)
    note = '' if exact else '<p class="muted">Không có video riêng cho mẫu hôm nay, đây là video tổng hợp cùng cấp độ.</p>'
    return f'''<section class="video"><h2>🎬 Video bài giảng</h2>{note}
<div class="yt"><iframe id="yt" src="https://www.youtube-nocookie.com/embed/{first["id"]}?start={first["t"]}&rel=0" title="YouTube" allow="encrypted-media; picture-in-picture" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>
<div class="jumps">{btns}</div>
<details><summary>Video không phát? Mở thẳng trên YouTube</summary><ul>{links}</ul><p class="muted">Mở trang bằng <b>Mo_trang_hoc.command</b> để video nhúng chạy ổn định. Tìm thêm: {srch}</p></details></section>'''

def review_block(d):
    out = []
    for back, label in [(1, 'Hôm qua'), (3, '3 ngày trước'), (7, '1 tuần trước'), (14, '2 tuần trước'), (30, '1 tháng trước')]:
        j = d['n'] - back
        if j < 1: continue
        p = days[j - 1]
        cards = ''.join(f'<div class="flip" data-item="{did(p)}g{i}"><div class="q">{ruby(g["p"])}</div><div class="a">{esc(g["m"])}<br>{say(g["ex"])}<span class="jp">{ruby(g["ex"])}</span><br><small>{esc(g["vi"])}</small></div></div>' for i, g in enumerate(p['g']))
        vc = ''.join(f'<div class="flip" data-item="{did(p)}v{i}"><div class="q">{ruby(v["w"])}</div><div class="a">{esc(v["m"])}</div></div>' for i, v in enumerate(p['v'][:6]))
        out.append(f'<h3>{label} — <a href="{did(p)}.html">Ngày {p["n"]}: {esc(p["title"])}</a></h3><div class="flips">{cards}{vc}</div>')
    today = ''.join(f'<div class="flip"><div class="q">{esc(g["vi"])}</div><div class="a">{say(g["ex"])}<span class="jp">{ruby(g["ex"])}</span><br><b>{ruby(g["p"])}</b></div></div>' for g in d['g'])
    vt = ''.join(f'<div class="flip"><div class="q">{esc(v["m"])}</div><div class="a">{ruby(v["w"])}</div></div>' for v in d['v'])
    speak = ''.join(f'<li>Dùng <b>{ruby(g["p"])}</b> nói 1 câu về công việc / cá nóc / bản thân. Nói to, ghi âm bằng điện thoại, nghe lại.</li>' for g in d['g'][:2])
    spaced = ''.join(out) or '<p class="muted">Ngày đầu tiên, chưa có bài cũ để ôn.</p>'
    return f'''<section id="review"><h2>🔁 Ôn tập</h2>
<p class="muted">Chạm vào thẻ để lật. Tự nhớ trước, rồi mới lật xem đáp án.</p>
<h3>A. Hôm nay: nhìn câu Việt, nói ra câu Nhật</h3><div class="flips">{today}</div>
<h3>B. Hôm nay: nhìn nghĩa, nhớ từ</h3><div class="flips">{vt}</div>
<h3>C. Ôn ngắt quãng (bài cũ)</h3>{spaced}
<h3>D. Nói</h3><ol>{speak}</ol></section>'''

def day_page(d):
    n = d['n']; r = '../'
    prev = f'<a href="{did(days[n-2])}.html">← Ngày {n-1}</a>' if n > 1 else '<span></span>'
    nxt = f'<a href="{did(days[n])}.html">Ngày {n+1} →</a>' if n < len(days) else '<span></span>'
    nav = f'<nav class="dnav">{prev}<a href="../index.html">☰ Tổng quan</a>{nxt}</nav>'
    gs = ''.join(gcard(g, f'{did(d)}g{i}') for i, g in enumerate(d['g']))
    vs = ''.join(vrow(v, f'{did(d)}v{i}') for i, v in enumerate(d['v']))
    return (HEAD.format(VER=VER, t=f'Ngày {n} · {d["level"]} · {plain(d["title"])}', r=r, p=did(d)) + f'''
{nav}<header class="dh"><span class="lv {d['level']}">{d['level']}</span><h1>Ngày {n}: {esc(d['title'])}</h1>
<p class="muted">Gợi ý: {fdate(d['date'])} · khoảng 35–45 phút · <label><input type="checkbox" id="furi" checked> Hiện furigana</label></p></header>
{video_block(d)}
<section class="book"><h2>📗 Sách hôm nay (耳から覚える {d['level']})</h2><ul>
<li><b>文法トレーニング:</b> {esc(d.get('gu',''))}: nghe audio 2 lượt, lượt 2 nói nhại theo (shadowing).</li>
<li><b>語彙トレーニング:</b> {esc(d.get('vu',''))}: nghe từ + câu ví dụ, đánh dấu từ chưa biết.</li></ul>
<details open><summary>🎧 Video đọc sách 文法 trên YouTube</summary>{book_links(d['level'], '文法', d['gr'], 1 if d['level']=='N3' else 2)}</details>
<details open><summary>🎧 Video đọc sách 語彙 trên YouTube</summary>{book_links(d['level'], '語彙', d['vr'], 1 if d['level']=='N3' else 2)}</details>
<p class="muted">Video do người dùng YouTube tải lên, phần lớn là bản cũ (旧版), nên số Unit có thể lệch với sách 改訂版 và video có thể bị gỡ. Audio chính chủ: app booco hoặc ALC Download Center.</p></section>
<section><h2>📝 Mẫu ngữ pháp trọng điểm ({len(d['g'])})</h2><p class="muted">🔊 đọc câu bằng giọng máy. Bấm "Cần ôn" thì mẫu sẽ hiện trong danh sách ôn ở trang tổng quan.</p>{gs}</section>
<section><h2>📚 Từ vựng trọng điểm ({len(d['v'])})</h2><div class="vlist">{vs}</div></section>
{review_block(d)}
<section class="done"><label class="big"><input type="checkbox" data-done="{did(d)}"> Đã học xong ngày {n}</label></section>
{nav}''' + FOOT.format(VER=VER, r=r))

for d in days:
    (OUT / f'{did(d)}.html').write_text(day_page(d), 'utf-8')


# ---- calendar (mimikara + pitch) ----
import calendar as _cal
ev = {}
for d in days: ev[d['date']] = (did(d), d['level'], f'days/{did(d)}.html', f'#{d["n"]}')
pj = ROOT.parent / 'pitch' / 'data' / 'days.json'
pdays = json.loads(pj.read_text('utf-8')) if pj.exists() else []
for x in pdays:
    dd = dt.date.fromisoformat(x['date']); ev[dd] = (x['id'], 'P', f'../pitch/days/{x["id"]}.html', 'P' + x['id'][1:].lstrip('0'))
def month_html(y, m):
    cells = ''.join('<div></div>' for _ in range(dt.date(y, m, 1).weekday()))
    for day in range(1, _cal.monthrange(y, m)[1] + 1):
        x = dt.date(y, m, day); e = ev.get(x)
        pitch = ' pitchday' if x == dt.date(2027, 2, 14) else ''
        if e:
            cells += f'<a class="c {e[1]}{pitch}" data-key="{e[0]}" data-date="{x.isoformat()}" href="{e[2]}"><b>{day}</b><span>{e[3]}</span></a>'
        else:
            cells += f'<div class="c off{pitch}" data-date="{x.isoformat()}"><b>{day}</b></div>'
    return f'<div class="month"><h3>Tháng {m}/{y}</h3><div class="wk">{"".join(f"<span>{w}</span>" for w in WD)}</div><div class="grid">{cells}</div></div>'
cal_html = '<section id="cal"><h2>📅 Lịch học và tiến độ</h2><div class="bars">' + ''.join(
    f'<div class="bar" data-ph="{k}"><span class="lv {k}">{k if k!="P" else "PITCH"}</span><div class="track"><div class="fillb"></div></div><small></small></div>' for k in ['N3', 'N2', 'P', 'N1']) + \
    '</div><div class="months">' + ''.join(month_html(y, m) for y, m in [(2026, 12), (2027, 1), (2027, 2), (2027, 3)]) + \
    '</div><p class="muted">Ô có màu là ngày có bài: bấm để mở. ✅ là ngày đã học xong, viền đậm là hôm nay, 🎤 là ngày chung kết 14/2. Ngày học xong vẫn có thể muộn hơn ngày gợi ý.</p></section>'

# ---- index ----
PH = [('N3', 'Tổng ôn N3 (2 ngày)', 'Lấy lại nền: thể động từ, điều kiện, bị động/sai khiến, kính ngữ. Đọc lướt toàn bộ sách N3, chỉ nghe kỹ phần quên.'),
      ('N2', 'N2 (30 ngày, 27/12 → 25/1)', 'Mỗi ngày ~4 mẫu + ~39 từ trong sách. Từ 26/1 đến 14/2 chuyển sang khóa luyện thuyết trình 20 ngày (../pitch/index.html); chỉ mở mục "Cần ôn" 10 phút mỗi ngày.'),
      ('N1', 'N1 (20 ngày, từ 16/2)', 'Sau buổi thuyết trình: ~5–6 mẫu + ~58 từ mỗi ngày, ưu tiên mẫu dùng trong văn bản và đàm phán.')]
def li(d): return f'<li data-day="{did(d)}"><a href="days/{did(d)}.html"><span class="dn">Ngày {d["n"]}</span><span class="dd">{fdate(d["date"])}</span><span class="dt">{esc(d["title"])}</span><span class="st"></span></a></li>'
phases = ''.join(f'<section class="phase"><h2><span class="lv {lv}">{lv}</span> {t}</h2><p class="muted">{esc(desc)}</p><ol class="days">{"".join(li(d) for d in days if d["level"]==lv)}</ol></section>' for lv, t, desc in PH)
itemmap = {}
for d in days:
    for i, g in enumerate(d['g']): itemmap[f'{did(d)}g{i}'] = [d['n'], plain(g['p']), g['m']]
    for i, v in enumerate(d['v']): itemmap[f'{did(d)}v{i}'] = [d['n'], plain(v['w']), v['m']]
ng = sum(len(d['g']) for d in days); nv = sum(len(d['v']) for d in days)
idx = HEAD.format(VER=VER, t='Lộ trình 耳から覚える N3→N1', r='', p='index') + f'''
<header class="hero"><h1>Lộ trình 耳から覚える N3 → N2 → N1</h1>
<p>{len(days)} ngày · {ng} mẫu ngữ pháp · {nv} từ trọng điểm · bám theo bộ 改訂版 耳から覚える (アルク) 文法・語彙トレーニング</p>
<div class="stats"><div><b id="sDone">0</b><span>ngày đã xong</span></div><div><b id="sNext">–</b><span>học tiếp</span></div><div><b id="sNo">0</b><span>mục cần ôn</span></div><div><b id="sPitch">–</b><span>ngày tới 14/2</span></div></div>
<p><a class="cta" id="cta" href="days/day01.html">▶ Học tiếp</a> <a class="cta alt" href="../pitch/index.html">🎤 Luyện thuyết trình 14/2</a></p></header>
{cal_html}<section><h2>Cách học mỗi ngày (35–45 phút)</h2><ol>
<li><b>Video (5–10'):</b> xem đoạn có mốc ⏱ ở đầu trang ngày.</li>
<li><b>Nghe sách (10–15'):</b> audio 文法 + 語彙 của phần được giao. Nghe lần 1, lần 2 nói nhại theo. Nghe lúc đi đường cũng được.</li>
<li><b>Đọc thẻ mẫu và từ trọng điểm (10'):</b> bấm 🔊, đọc to theo, đánh dấu ✓ hoặc ✗.</li>
<li><b>Ôn tập (10'):</b> lật thẻ hôm nay và bài cũ (hôm qua, 3 ngày, 1 tuần, 2 tuần, 1 tháng trước), rồi nói 2 câu của bạn.</li>
<li>Tích "Đã học xong". Lỡ một ngày thì học tiếp từ ngày đang dở, không cần bù.</li></ol>
<p class="muted">Ngày trên lịch chỉ là gợi ý. Lộ trình này chạy song song với <a href="../Lo_trinh_hoc_tieng_Nhat.html">lộ trình thuyết trình 14/2</a>; thuyết trình luôn được ưu tiên.</p></section>
<section id="weak"><h2>✗ Danh sách cần ôn</h2><p class="muted">Các mục bạn đã bấm "Cần ôn" ở trang ngày.</p><ul id="weakList"></ul></section>
{phases}
<section><h2>Sách và nguồn</h2><ul>
<li>改訂版 耳から覚える 文法トレーニング N3 (10 Unit, 110 mẫu), N2 (9 Unit, 110 mẫu), N1 (9 Unit, 120 mẫu)</li>
<li>改訂版 耳から覚える 語彙トレーニング N3 (12 Unit, 876 từ), N2 (13 Unit, 1.160 từ), N1 (14 Unit, 1.170 từ)</li>
<li>Audio MP3: ALC Download Center (alc.co.jp) hoặc app <b>booco</b>, nhập mã sách.</li>
<li>Số mẫu và số từ trong sách ở mỗi ngày là gợi ý chia đều; các Unit từ vựng chưa rõ số từ. Nếu sách thực tế lệch, cứ theo sách.</li></ul>
<p><button id="reset">Xoá tiến độ</button></p></section>
<script>window.ITEMS={json.dumps(itemmap, ensure_ascii=False)};window.NDAYS={len(days)};</script>''' + FOOT.format(VER=VER, r='')
(ROOT / 'index.html').write_text(idx, 'utf-8')
print(len(days), 'days;', len(videos), 'videos;', sum(1 for d in days if day_videos(d)[1]), 'days with matched video')
