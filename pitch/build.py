#!/usr/bin/env python3
"""Pitch-prep course 26/1–14/2/2027 (G-CHALLENGE final). Data: data/pitch.json. Run: python3 build.py"""
import json, re, html, datetime as dt, time
VER = str(int(time.time()))
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'days'; OUT.mkdir(exist_ok=True)
P = json.loads((ROOT / 'data/pitch.json').read_text('utf-8'))
S = {s['no']: s for s in P['slides']}
QA = P['qa']
CATS = list(dict.fromkeys(q['cat'] for q in QA))
def qa_of(cat): return [i for i, q in enumerate(QA) if q['cat'] == cat]

KANJI = r'[\u3400-\u9fff々〆ヵヶ]+'
def ruby(s):
    s = html.escape(s)
    return re.sub(KANJI + r'\[([^\]]+)\]', lambda m: f'<ruby>{m.group(0).split("[")[0]}<rt>{m.group(1)}</rt></ruby>', s)
def plain(s): return re.sub(r'\[[^\]]*\]', '', s)
def esc(s): return html.escape(s, quote=True)
def say(s): return f'<button class="say" data-say="{esc(plain(s))}" title="Đọc">🔊</button>'
WD = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
def fdate(x): return f'{WD[x.weekday()]} {x.day}/{x.month}'

ALL = list(range(1, 21))
# (title, slides to learn, qa categories, extras, tasks)
PLAN = [
 ('Mở đầu + sứ mệnh', [1, 2], [], ['rescue'], ['Nghe ▶ cả đoạn 3 lần (lúc đi đường cũng được).', 'Đọc to từng câu 5 lần, kiểm tra trọng âm từ khó trên OJAD.', 'Bật "Chế độ thuộc lòng", nhìn tiếng Việt nói ra câu Nhật.', 'Ghi âm slide 1–2, đo giờ (mục tiêu ≤ 65 giây).']),
 ('Bối cảnh + vấn đề', [3, 4], [], [], ['Nghe ▶ 3 lần, đọc to từng câu 5 lần.', 'Luyện riêng các năm và số: 1958, 2003, 1.7%, 37,300トン, 148円.', 'Thuộc lòng slide 3–4, ghi âm (≤ 80 giây).', 'Ôn: nói lại slide 1–2 không nhìn.']),
 ('Nguyên nhân gốc + giải pháp', [5, 6], [], [], ['Nghe ▶ 3 lần, đọc to.', 'Slide 6 có 4 ý "第一に〜第四に": nhớ theo khung trước, câu sau.', 'Ghi âm slide 5–6 (≤ 75 giây).', 'Ôn: nói liền slide 1–4.']),
 ('Thành tích + vùng nuôi', [7, 8], [], [], ['Nghe ▶, đọc to.', 'Thuộc slide 7–8 (≤ 60 giây).', 'Chạy liền slide 1–8, đo giờ.']),
 ('Thị trường + mô hình kinh doanh', [9, 10], [], ['numbers'], ['Luyện bảng "Cách đọc số" phía dưới: che cột kana, tự đọc rồi bấm 🔊 kiểm tra.', 'Thuộc slide 9–10 (≤ 80 giây).', 'Ôn: slide 5–8.']),
 ('Lộ trình + tác động xã hội', [11, 12], [], [], ['Slide 11 là phần ban giám khảo quan tâm nhất: nói chậm, rõ câu "許可が出るまで、次の投資はしません".', 'Thuộc slide 11–12 (≤ 80 giây).', 'Ôn: slide 9–10, kèm các con số.']),
 ('Dòng tiền ngắn hạn', [13, 14, 15], [], ['numbers'], ['Nghe ▶, đọc to slide 13–15.', 'Luyện lại bảng số (phần 万円 / 億円).', 'Thuộc slide 13–15 (≤ 95 giây).']),
 ('Lợi thế cạnh tranh + đội ngũ', [16, 17], [], [], ['Thuộc slide 16–17 (≤ 70 giây).', 'Câu giới thiệu bản thân ở slide 17: nói tự nhiên như nói chuyện.', 'Chạy liền slide 9–17.']),
 ('Tài chính + rủi ro + kết', [18, 19, 20], [], [], ['Thuộc slide 18–20 (≤ 100 giây).', 'Lời kết slide 20: luyện 10 lần, nói chậm, nhìn khán giả.', 'Tối nay: chạy thử toàn bài lần đầu (nhìn kịch bản cũng được).']),
 ('Chạy toàn bài #1 + Q&A giấy phép', ALL, ['許認可・商業化の順序'], ['timer'], ['Bấm ⏱, chạy toàn bài không nhìn. Ghi lại tổng thời gian; nếu quá giờ thì bỏ các câu có nhãn "tuỳ chọn".', 'Q&A giấy phép: đọc câu hỏi, tự trả lời thành tiếng trước rồi mới lật thẻ.', 'Điền các chỗ 【…】 bằng thông tin thật (sau buổi mentoring).']),
 ('Q&A an toàn thực phẩm', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10], ['安全・品質管理'], ['timer'], ['Q&A an toàn: đây là điểm "sống còn" theo ban giám khảo. Trả lời to thành tiếng, mỗi câu ≤ 40 giây.', 'Chạy slide 1–10, đo giờ.']),
 ('Q&A thị trường + đối thủ', [11, 12, 13, 14, 15, 16, 17, 18, 19, 20], ['市場・顧客・競合'], ['timer'], ['Trả lời 5 câu thị trường thành tiếng, ghi âm 2 câu khó nhất.', 'Chạy slide 11–20, đo giờ.']),
 ('Chốt kịch bản + Q&A tài chính', ALL, ['財務'], ['timer', 'numbers'], ['Khoảng hôm nay phải nộp tài liệu chung kết: chốt slide, cập nhật số liệu trong kịch bản (sửa data/pitch.json rồi chạy lại build.py).', 'Q&A tài chính + luyện lại bảng số.', 'Chạy toàn bài #2.']),
 ('Q&A đội ngũ + cơ cấu vốn', [], ['チーム・資本政策'], ['rescue'], ['Điền đúng sự thật: vai trò toàn thời gian, tỷ lệ cổ phần (điều kiện của GLOBIS).', 'Luyện câu cứu nguy (rescue) cho tới khi bật ra không cần nghĩ.']),
 ('Q&A sứ mệnh cá nhân + tác động', ALL, ['社会的インパクト・ミッション'], ['timer'], ['Viết lại câu trả lời "sứ mệnh cá nhân" bằng câu chuyện thật của bạn (tiêu chí chấm Grand Prize).', 'Chạy toàn bài #3, ghi âm, nghe lại và đánh dấu câu vấp.']),
 ('Q&A ngẫu nhiên', ALL, CATS, ['rescue', 'timer'], ['Bấm "🎲 Câu hỏi ngẫu nhiên": trả lời ngay trong 30–40 giây, không chuẩn bị.', 'Chạy toàn bài #4, đứng thẳng, nhìn camera hoặc gương.']),
 ('Giao lưu (懇親会) + chạy bài', ALL, [], ['konshin', 'timer'], ['Luyện các câu 懇親会: đưa danh thiếp, mở lời, hẹn gặp lại.', 'Chạy toàn bài #5.']),
 ('Tổng duyệt với người Nhật', ALL, CATS, ['timer', 'rescue'], ['Đặt 1 buổi italki, hoặc nhờ đối tác Nhật nghe toàn bài, rồi hỏi 8–10 câu bất kỳ.', 'Ghi lại các câu họ không hiểu rồi sửa phát âm hoặc đổi cách nói.']),
 ('Nghỉ nhẹ', [1, 20], [], ['numbers'], ['Chỉ nghe lại bản ghi âm tốt nhất 1 lần.', 'Ôn mở đầu (slide 1) và lời kết (slide 20), cùng bảng số.', 'Chuẩn bị: danh thiếp, bản in kịch bản, nước. Ngủ sớm.']),
 ('NGÀY THI 14/2', [1, 20], [], ['rescue', 'konshin'], ['Sáng: khởi động giọng: đọc to slide 1 và 20 ba lần.', 'Đọc lại câu cứu nguy (rescue).', 'Trước khi lên: hít thở 4-4-4. Nói chậm hơn bạn nghĩ.', 'Sau khi thi: giao lưu (懇親会), xin danh thiếp, gửi email cảm ơn trong ngày.'])]
START = dt.date(2027, 1, 26)
DAYS = [dict(n=i + 1, date=START + dt.timedelta(days=i), title=t, slides=s, cats=c, extra=e, tasks=k) for i, (t, s, c, e, k) in enumerate(PLAN)]
def pid(n): return f'p{n:02d}'

def slide_block(s, full=True):
    lines = ''.join(f'<div class="line{" opt" if l.get("opt") else ""}">{say(l["ja"])}<span class="jp">{ruby(l["ja"])}</span>{"<span class=optt>tuỳ chọn</span>" if l.get("opt") else ""}<div class="vi">{esc(l["vi"])}</div></div>' for l in s['lines'])
    words = ''.join(f'<span class="wd">{ruby(w)} <small>{esc(m)}</small></span>' for w, m in s['words']) if full else ''
    return f'''<div class="card slide" id="s{s['no']}"><div class="ph"><span class="pat">Slide {s['no']}</span><span class="mean">{esc(s['title'])}</span><small class="muted">≈ {s['sec']} giây</small>
<button data-playall>▶ Nghe cả slide</button></div>{lines}{f'<div class="words">{words}</div>' if words else ''}</div>'''

def qa_card(i):
    q = QA[i]
    fill = f'<div class="fill">✏️ {esc(q["fill"])}</div>' if q.get('fill') else ''
    star = '★' * (4 - q['pri'])
    return f'''<div class="card qa" data-item="qa{i}"><div class="ph"><span class="mean">{esc(q['cat'])}</span><span class="muted">{star}</span></div>
<div class="ex">{say(q['q'])}<span class="jp">{ruby(q['q'])}</span></div><div class="vi">{esc(q['qvi'])}</div>
<details><summary>Xem câu trả lời mẫu</summary><div class="ex">{say(q['a'])}<span class="jp">{ruby(q['a'])}</span></div><div class="vi">{esc(q['avi'])}</div></details>{fill}
<div class="mk"><button data-mark="ok">✓ Trả lời được</button><button data-mark="no">✗ Cần luyện</button></div></div>'''

def table(rows, cols=('Câu', 'Nghĩa')):
    return '<div class="flips">' + ''.join(f'<div class="flip"><div class="q">{say(a)}{ruby(a)}</div><div class="a">{esc(b)}</div></div>' for a, b in rows) + '</div>'

def numbers():
    return '<table class="num"><tr><th>Số</th><th>Cách đọc</th><th>Nghĩa</th></tr>' + ''.join(f'<tr><td><b>{esc(n)}</b> {say(r)}</td><td class="kana">{esc(r)}</td><td>{esc(v)}</td></tr>' for n, r, v in P['numbers']) + '</table><p><label><input type="checkbox" id="hideKana"> Che cột cách đọc</label></p>'

def review(d):
    out = []
    prev = sorted({s for x in DAYS[:d['n'] - 1] for s in x['slides']} - set(d['slides']))
    if prev:
        cards = ''.join(f'<div class="flip"><div class="q"><b>Slide {n}</b> · {esc(S[n]["lines"][0]["vi"])}</div><div class="a">{say(S[n]["lines"][0]["ja"])}{ruby(S[n]["lines"][0]["ja"])}</div></div>' for n in prev)
        out.append(f'<h3>A. Câu mở đầu các slide đã học: nhìn tiếng Việt, nói tiếng Nhật</h3><div class="flips">{cards}</div>')
    pq = [i for x in DAYS[:d['n'] - 1] for c in x['cats'] for i in qa_of(c)]
    pq = [i for i in dict.fromkeys(pq) if QA[i]['cat'] not in d['cats']][:8]
    if pq:
        out.append('<h3>B. Q&A đã học</h3><div class="flips">' + ''.join(f'<div class="flip"><div class="q">{ruby(QA[i]["q"])}</div><div class="a">{ruby(QA[i]["a"])}</div></div>' for i in pq) + '</div>')
    if not out: out.append('<p class="muted">Ngày đầu tiên. Ngày mai sẽ có bài ôn.</p>')
    return '<section id="review"><h2>🔁 Ôn tập</h2>' + ''.join(out) + '</section>'

HEAD = '<!DOCTYPE html><html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title><link rel="stylesheet" href="{r}mimikara/assets/style.css?v={VER}"><link rel="stylesheet" href="{r}pitch/pitch.css?v={VER}"></head><body data-page="{p}">'
FOOT = '<script src="{r}mimikara/assets/app.js?v={VER}"></script><script src="{r}pitch/pitch.js?v={VER}"></script></body></html>'

for d in DAYS:
    n = d['n']; r = '../../'
    nav = f'<nav class="dnav">{f"<a href={pid(n-1)}.html>← Ngày {n-1}</a>" if n > 1 else "<span></span>"}<a href="../index.html">☰ Tổng quan thuyết trình</a>{f"<a href={pid(n+1)}.html>Ngày {n+1} →</a>" if n < 20 else "<span></span>"}</nav>'
    full = len(d['slides']) > 3
    sl = ''.join(slide_block(S[s], not full) for s in d['slides'])
    total = sum(S[s]['sec'] for s in d['slides'])
    parts = [f'<section><h2>✅ Việc hôm nay</h2><ol>{"".join(f"<li>{esc(t)}</li>" for t in d["tasks"])}</ol></section>']
    if 'timer' in d['extra']:
        parts.append('<section class="timer"><h2>⏱ Bấm giờ</h2><div class="clock" id="clock">0:00</div><button id="tStart">Bắt đầu</button> <button id="tLap">Đánh dấu slide</button> <button id="tReset">Đặt lại</button><ol id="laps" class="muted"></ol></section>')
    if sl:
        parts.append(f'<section><h2>🎤 Kịch bản ({len(d["slides"])} slide, ≈ {total//60}:{total%60:02d})</h2><p><button data-playall="all">▶ Nghe tất cả</button> <button id="stopAll">■ Dừng</button> <label><input type="checkbox" id="memo"> Chế độ thuộc lòng (ẩn tiếng Nhật, chạm câu để hiện)</label> <label><input type="checkbox" id="furi" checked> Furigana</label></p>{sl}</section>')
    if d['cats']:
        ids = [i for c in d['cats'] for i in qa_of(c)]
        rnd = '<p><button id="rand">🎲 Câu hỏi ngẫu nhiên</button></p>' if len(d['cats']) > 1 else ''
        parts.append(f'<section><h2>❓ Q&A dự kiến ({len(ids)})</h2><p class="muted">Đọc câu hỏi, tự trả lời to thành tiếng trước, sau đó mới mở câu trả lời mẫu. Cấu trúc nên dùng: kết luận, lý do, ví dụ hoặc số liệu. Chỗ ✏️ là phần bạn phải tự điền bằng thông tin thật.</p>{rnd}<div class="qalist">{"".join(qa_card(i) for i in ids)}</div></section>')
    if 'numbers' in d['extra']: parts.append('<section><h2>🔢 Cách đọc số</h2>' + numbers() + '</section>')
    if 'rescue' in d['extra']: parts.append('<section><h2>🛟 Câu cứu nguy khi Q&A</h2>' + table(P['rescue']) + '</section>')
    if 'konshin' in d['extra']: parts.append('<section><h2>🍻 Câu dùng ở 懇親会</h2>' + table(P['konshin']) + '</section>')
    parts.append(review(d))
    page = HEAD.format(VER=VER, t=f'Thuyết trình · Ngày {n}: {d["title"]}', r=r, p=pid(n)) + nav + f'<header class="dh"><span class="lv P">PITCH</span><h1>Ngày {n}: {esc(d["title"])}</h1><p class="muted">{fdate(d["date"])} · còn {(dt.date(2027,2,14)-d["date"]).days} ngày tới chung kết · 60–90 phút</p></header>' + ''.join(parts) + f'<section class="done"><label class="big"><input type="checkbox" data-done="{pid(n)}"> Đã xong ngày {n}</label></section>' + nav + FOOT.format(VER=VER, r=r)
    (OUT / f'{pid(n)}.html').write_text(page, 'utf-8')

# index
li = ''.join(f'<li data-day="{pid(d["n"])}"><a href="days/{pid(d["n"])}.html"><span class="dn">Ngày {d["n"]}</span><span class="dd">{fdate(d["date"])}</span><span class="dt">{esc(d["title"])}</span><span class="st"></span></a></li>' for d in DAYS)
full = ''.join(slide_block(S[n]) for n in ALL)
qall = ''.join(qa_card(i) for i in range(len(QA)))
tot = sum(s['sec'] for s in P['slides']); opt = sum(1 for s in P['slides'] for l in s['lines'] if l.get('opt'))
idx = HEAD.format(VER=VER, t='Luyện thuyết trình G-CHALLENGE 14/2', r='../', p='pindex') + f'''
<nav class="dnav"><a href="../mimikara/index.html">← Lộ trình 耳から覚える</a><a href="../Lo_trinh_hoc_tieng_Nhat.html">Lộ trình thuyết trình tổng</a></nav>
<header class="hero"><h1>Luyện thuyết trình chung kết G-CHALLENGE · 14/2/2027</h1>
<p>20 ngày (26/1 → 14/2) · kịch bản 20 slide (≈ {tot//60} phút {tot%60} giây, có {opt} câu "tuỳ chọn" để cắt nếu thiếu giờ) · {len(QA)} câu hỏi dự kiến</p>
<p class="muted">Soạn theo CaNoc_GChallenge2026_BusinessPlan_JA.pdf và phiếu nhận xét vòng sơ khảo. Hai điểm ban giám khảo đã báo trước là sẽ hỏi: <b>trình tự giấy phép → doanh thu</b> và <b>an toàn thực phẩm ở nước ngoài</b>. Slide sửa sau buổi mentoring thì sửa data/pitch.json rồi chạy lại build.py.</p>
<div class="stats"><div><b id="pDone">0/20</b><span>ngày đã xong</span></div><div><b id="pQa">0</b><span>Q&A trả lời được</span></div><div><b id="pNo">0</b><span>Q&A cần luyện</span></div><div><b id="pLeft">–</b><span>ngày tới 14/2</span></div></div></header>
<section><h2>Lịch 20 ngày</h2><ol class="days">{li}</ol></section>
<section><h2>Mốc cần nhớ</h2><ul><li>Mentoring (05, 06, 14 hoặc 27/1): mang bản lộ trình 1 trang "giấy phép → doanh thu", rồi cập nhật câu trả lời Q&A số 1–3.</li><li>Khoảng 7/2: nộp tài liệu chung kết, chốt kịch bản (ngày 13).</li><li>Thuyết trình bằng tiếng Anh không bị trừ điểm: Q&A khó có thể xin bổ sung bằng tiếng Anh (xem câu cứu nguy).</li></ul></section>
<section><h2>📜 Toàn bộ kịch bản</h2><p><button data-playall="all">▶ Nghe tất cả</button> <button id="stopAll">■ Dừng</button> <label><input type="checkbox" id="memo"> Chế độ thuộc lòng</label> <label><input type="checkbox" id="furi" checked> Furigana</label></p>{full}</section>
<section><h2>❓ Toàn bộ Q&A dự kiến</h2><p><button id="rand">🎲 Câu hỏi ngẫu nhiên</button></p><div class="qalist">{qall}</div></section>
<section><h2>🔢 Cách đọc số</h2>{numbers()}</section>
<section><h2>🛟 Câu cứu nguy</h2>{table(P['rescue'])}</section><section><h2>🍻 懇親会</h2>{table(P['konshin'])}</section>''' + FOOT.format(VER=VER, r='../')
(ROOT / 'index.html').write_text(idx, 'utf-8')
json.dump([{'id': pid(d['n']), 'date': d['date'].isoformat(), 'title': d['title']} for d in DAYS], open(ROOT / 'data/days.json', 'w'), ensure_ascii=False)
print('pitch pages:', len(DAYS), '| script sec', tot)
