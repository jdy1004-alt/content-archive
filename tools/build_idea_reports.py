#!/usr/bin/env python3
"""Generate magazine-article style HTML reports for 일본 글감 / 소셜 이슈 ideas."""
import json
import os

ROOT = "/workspace"  # the user workspace; the mini-app sources live there
REPO = os.path.join(ROOT, "work", "gh-content-archive-clone")
REPORTS = os.path.join(REPO, "reports")

CSS = """
:root{
  --paper:#F9F7F2; --paper2:#F3EFE6; --card:#FFFFFF; --ink:#181410; --ink2:#3A3128;
  --muted:#6B6055; --muted2:#8E8377; --line:#E7E0D3; --line2:#D6CCB9;
  --accent:__ACCENT__; --accent-soft:__SOFT__;
  --sans:'Pretendard',-apple-system,BlinkMacSystemFont,'Apple SD Gothic Neo','Noto Sans KR','Malgun Gothic',sans-serif;
  --serif:'Hahmlet','Nanum Myeongjo',Georgia,serif;
  --mono:'JetBrains Mono',ui-monospace,monospace;
}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink2);font-family:var(--sans);
  font-size:16.4px;line-height:1.78;letter-spacing:-.011em;-webkit-font-smoothing:antialiased}
.shell{max-width:820px;margin:0 auto;padding:0 22px 96px}
a{color:var(--accent)}
.mast{display:flex;justify-content:space-between;align-items:center;gap:12px;
  padding:22px 0 14px;border-bottom:1px solid var(--line2);font-family:var(--mono);
  font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:var(--muted2)}
.mast b{color:var(--accent)}
.hero{padding:44px 0 0}
.kicker{display:flex;flex-wrap:wrap;gap:8px 10px;align-items:center;font-family:var(--mono);
  font-size:11.4px;font-weight:700;letter-spacing:.1em;text-transform:uppercase;color:var(--muted2);margin:0 0 20px}
.kicker b{color:var(--accent)}
h1{font-family:var(--serif);font-size:clamp(28px,6.4vw,41px);line-height:1.32;letter-spacing:-.035em;
  font-weight:700;color:var(--ink);margin:0;text-wrap:balance}
.rule{height:1px;background:var(--line);margin:24px 0 20px}
.deck{font-size:clamp(15.6px,3.7vw,17.4px);color:var(--muted);margin:0 0 22px;max-width:64ch}
.deck strong{color:var(--ink);font-weight:680}
.metabar{display:flex;flex-wrap:wrap;gap:7px;margin:0 0 24px;padding:0;list-style:none}
.metabar li{font-size:12.6px;color:var(--muted);background:#fff;border:1px solid var(--line);
  padding:5px 11px;border-radius:999px;font-variant-numeric:tabular-nums}
.metabar li span{color:var(--muted2);font-size:10.8px;letter-spacing:.04em;margin-right:5px}
.metabar li.hot{background:var(--accent-soft);border-color:var(--line2);color:var(--accent)}
a.cta{display:inline-flex;align-items:center;gap:9px;background:var(--ink);color:#FBF9F4;text-decoration:none;
  font-size:14.2px;font-weight:650;padding:12px 19px;border-radius:11px}
section{margin-top:48px}
.sec-label{display:flex;align-items:center;gap:10px;font-family:var(--mono);font-size:10.8px;font-weight:700;
  letter-spacing:.13em;text-transform:uppercase;color:var(--accent);margin:0 0 10px}
.sec-label::after{content:"";flex:1;height:1px;background:var(--line)}
h2{font-family:var(--serif);font-size:clamp(21px,4.7vw,28px);line-height:1.38;letter-spacing:-.03em;
  font-weight:700;color:var(--ink);margin:0 0 14px;text-wrap:balance}
h2 em{font-style:normal;color:var(--accent)}
h3{font-size:16.6px;line-height:1.46;font-weight:730;color:var(--ink);margin:24px 0 8px;letter-spacing:-.02em}
p{margin:0 0 14px}
strong{color:var(--ink);font-weight:680}
.stats{display:grid;grid-template-columns:repeat(2,1fr);gap:12px;margin:20px 0 0}
@media(min-width:660px){.stats{grid-template-columns:repeat(4,1fr)}}
.stat{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:16px 15px 14px}
.stat .num{font-family:var(--mono);font-size:clamp(19px,4.4vw,25px);font-weight:700;letter-spacing:-.045em;color:var(--accent)}
.stat .num small{font-size:.55em;margin-left:2px;color:var(--muted2)}
.stat .lbl{font-size:12.2px;color:var(--muted);line-height:1.55;margin-top:6px}
.tl{list-style:none;margin:20px 0 0;padding:0}
.tl li{position:relative;padding:0 0 20px 26px;border-left:2px solid var(--line2)}
.tl li:last-child{border-left-color:transparent;padding-bottom:0}
.tl li::before{content:"";position:absolute;left:-7px;top:6px;width:12px;height:12px;border-radius:50%;
  background:#fff;border:2px solid var(--line2)}
.tl li.now::before{background:var(--accent);border-color:var(--accent)}
.tl .d{font-family:var(--mono);font-size:11.6px;font-weight:700;letter-spacing:.05em;color:var(--accent)}
.tl p{margin:3px 0 0;font-size:15px;line-height:1.7}
.callout{background:var(--accent-soft);border:1px solid var(--line2);border-radius:14px;padding:18px 20px 6px;margin:18px 0 0}
.callout h3{margin:0 0 8px;color:var(--accent);font-size:15px}
.callout p{font-size:14.6px;line-height:1.74;color:var(--ink2)}
.angle{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:17px 18px;margin:12px 0 0;
  box-shadow:0 1px 2px rgba(24,20,16,.04),0 10px 26px -18px rgba(24,20,16,.22)}
.angle p{margin:0;font-size:15.1px;line-height:1.76}
.angle .n{font-family:var(--mono);font-size:11px;font-weight:700;letter-spacing:.1em;color:var(--muted2);
  text-transform:uppercase;display:block;margin-bottom:6px}
.quote{border-left:3px solid var(--line2);padding:4px 0 4px 18px;margin:22px 0;font-family:var(--serif);
  font-size:17px;line-height:1.8;color:var(--ink);letter-spacing:-.02em}
.src{display:flex;flex-wrap:wrap;gap:8px;margin:18px 0 0;padding:0;list-style:none}
.src li a{display:inline-block;font-size:13px;text-decoration:none;background:#fff;border:1px solid var(--line2);
  border-radius:999px;padding:6px 13px;color:var(--ink2)}
.foot{margin-top:56px;padding-top:20px;border-top:1px solid var(--line2);font-size:12.8px;color:var(--muted2);line-height:1.75}
.foot b{color:var(--muted)}
@media print{body{background:#fff;font-size:11pt}.shell{max-width:none;padding:0}a.cta{display:none}}
"""


def esc(s):
    return (s or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def rich(s):
    """Allow the small subset of inline HTML the idea data already uses (<b>)."""
    s = esc(s)
    return s.replace("&lt;b&gt;", "<b>").replace("&lt;/b&gt;", "</b>")


def page(idea, accent, soft, kind_label, kicker_no):
    it = idea
    facts = it.get("facts") or []
    timeline = it.get("timeline") or []
    angles = it.get("angles") or []
    sources = it.get("sources") or []
    parts = []
    parts.append(f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<title>{esc(it['title'])} — {esc(kind_label)} {esc(it.get('code',''))}</title>
<meta name="description" content="{esc(it['summary'][:150])}">
<style>{CSS.replace("__ACCENT__", accent).replace("__SOFT__", soft)}</style>
</head>
<body>
<div class="shell">
<div class="mast"><span>{esc(kind_label)} · <b>{esc(it.get('code',''))}</b></span><span>{esc(it['date'])}</span></div>

<header class="hero">
  <div class="kicker"><b>{esc(kind_label)}</b><span>·</span><span>{esc(it['platform'])}</span><span>·</span><span>{esc(it['date'])}</span></div>
  <h1>{esc(it['title'])}</h1>
  <div class="rule"></div>
  <p class="deck">{esc(it['summary'])}</p>
  <ul class="metabar">
    <li><span>작성자</span> {esc(it['author'])}</li>
    {f'<li class="hot"><span>반응</span> {esc(it.get("metrics",""))}</li>' if it.get("metrics") else ''}
    {''.join(f'<li>#{esc(t.lstrip("#"))}</li>' for t in (it.get('tags') or []))}
  </ul>
  {f'<a class="cta" href="{esc(it["url"])}" target="_blank" rel="noopener">{esc(it.get("ctaLabel","원문 열기"))} ↗</a>' if it.get("url") else ''}
""")

    if facts:
        parts.append('<div class="stats">')
        for f in facts:
            parts.append(f'<div class="stat"><div class="num">{esc(f["value"])}<small>{esc(f.get("unit",""))}</small></div>'
                         f'<div class="lbl">{esc(f["label"])}</div></div>')
        parts.append("</div>")

    parts.append("</header>")

    # 01 왜 지금 이 소재인가
    parts.append(f"""
<section>
  <div class="sec-label">01 · 왜 이 소재인가</div>
  <h2>읽는 사람이 자기 일로 읽는 <em>한 문장</em>이 있다</h2>
  <p>{rich(it['summary'])}</p>
  {f'<p class="quote">“{esc(it["metrics"])}” — 원문 반응 기준.</p>' if it.get("metrics") else ''}
</section>""")

    if timeline:
        parts.append(f"""
<section>
  <div class="sec-label">02 · 흐름</div>
  <h2>{esc(it.get('timelineLabel','타임라인'))}</h2>
  <ul class="tl">
    {''.join(f'<li class="{"now" if t.get("now") else ""}"><span class="d">{esc(t["date"])}</span><p>{rich(t["text"])}</p></li>' for t in timeline)}
  </ul>
</section>""")

    if it.get("caution") or it.get("footnote"):
        body = ""
        if it.get("caution"):
            body += f'<p>{rich(it["caution"])}</p>'
        if it.get("footnote"):
            body += f'<p>{rich(it["footnote"])}</p>'
        parts.append(f"""
<section>
  <div class="sec-label">03 · 주의</div>
  <div class="callout"><h3>카드로 옮기기 전에 확인할 것</h3>{body}</div>
</section>""")

    if angles:
        cards = []
        for i, a in enumerate(angles, 1):
            cards.append(f'<div class="angle"><span class="n">앵글 {i:02d}</span><p>{rich(a)}</p></div>')
        parts.append(f"""
<section>
  <div class="sec-label">04 · 각색 포인트</div>
  <h2>이 소재로 쓸 수 있는 <em>세 가지 각도</em></h2>
  {''.join(cards)}
</section>""")

    if sources:
        items = "".join(f'<li><a href="{esc(s["url"])}" target="_blank" rel="noopener">{esc(s["label"])} ↗</a></li>' for s in sources)
        parts.append(f"""
<section>
  <div class="sec-label">05 · 출처</div>
  <h2>근거 자료</h2>
  <ul class="src">{items}</ul>
</section>""")

    parts.append(f"""
<div class="foot">
  <b>편집 노트</b> — {esc(kind_label)}({esc(it.get('code',''))}) · 원문 {esc(it['platform'])} · {esc(it['date'])} 수집,
  아카이브 통합 이관 시 정리. 수치·표현은 원문 게시물과 공개 출처에서 확인한 값이며,
  각색 포인트는 콘텐츠로 옮길 때의 제안입니다.
</div>
</div>
</body>
</html>
""")
    return "".join(parts)


def main():
    items = json.load(open(os.path.join(REPO, "tools", "items.json"), encoding="utf-8"))
    meta = {"일본 글감": ("#3E4C7C", "#E8EAF2"), "소셜 이슈": ("#7A3B6B", "#F1E6EE")}
    n = 0
    for it in items:
        if it["kind"] in meta and "raw" in it:
            accent, soft = meta[it["kind"]]
            html = page(it["raw"] | {"date": it["date"]}, accent, soft, it["kind"], "")
            path = os.path.join(REPORTS, it["slug"] + ".html")
            open(path, "w", encoding="utf-8").write(html)
            print(path, len(html))
            n += 1
    print("generated", n)


if __name__ == "__main__":
    main()
