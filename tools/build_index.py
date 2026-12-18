#!/usr/bin/env python3
"""Build the GitHub Pages index.html — one page, five 구분 tabs, tag filter, search."""
import json
import os
from collections import Counter

ROOT = "/workspace"  # the user workspace; the mini-app sources live there
REPO = os.path.join(ROOT, "work", "gh-content-archive-clone")
items = json.load(open(os.path.join(REPO, "tools", "items.json"), encoding="utf-8"))

KINDS = ["인사이트", "고반응 레퍼런스", "일본 글감", "소셜 이슈", "학습·서재"]
ACCENT = {
    "인사이트": "#1E5F5B", "고반응 레퍼런스": "#A83824", "일본 글감": "#3E4C7C",
    "소셜 이슈": "#7A3B6B", "학습·서재": "#6B5220",
}
EMOJI = {
    "인사이트": "💡", "고반응 레퍼런스": "🔥", "일본 글감": "🇯🇵",
    "소셜 이슈": "⚖️", "학습·서재": "📚",
}

items.sort(key=lambda d: (KINDS.index(d["kind"]), d["date"], d["title"]), reverse=False)
items_sorted = sorted(items, key=lambda d: d["date"], reverse=True)
items_sorted.sort(key=lambda d: KINDS.index(d["kind"]))

kind_counts = Counter(d["kind"] for d in items)
tag_counts = Counter(t for d in items for t in d["tags"])

tag_counts_sorted = [t for t, _ in tag_counts.most_common()]

cards = []
for d in items_sorted:
    tags = "".join(f'<span class="tag">{t}</span>' for t in d["tags"])
    cards.append(f"""    <a class="card" href="reports/{d['slug']}.html" data-kind="{d['kind']}" data-tags="{'|'.join(d['tags'])}"
       data-search="{((d['title'] + ' ' + d['author'] + ' ' + d['summary'] + ' ' + ' '.join(d['tags']))).replace('"', '&quot;').lower()}">
      <div class="thumb"><img src="thumbs/{d['slug']}.png" alt="{d['title'][:60]}" loading="lazy"></div>
      <div class="body">
        <div class="row"><span class="kind" style="color:{ACCENT[d['kind']]}">{d['kind']}</span><span class="date">{d['date']}</span></div>
        <h3>{d['title']}</h3>
        <p class="meta">{d['platform']} · {d['author']}</p>
        <div class="tags">{tags}</div>
      </div>
    </a>""")

tabs = [f'<button class="tab active" data-kind="all">전체 <b>{len(items)}</b></button>']
for k in KINDS:
    tabs.append(f'<button class="tab" data-kind="{k}" style="--c:{ACCENT[k]}">{EMOJI[k]} {k} <b>{kind_counts[k]}</b></button>')

chips = ['<button class="chip active" data-tag="all">전체 태그</button>']
for t in tag_counts_sorted:
    chips.append(f'<button class="chip" data-tag="{t}">#{t} <b>{tag_counts[t]}</b></button>')

html = f"""<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="color-scheme" content="light">
<title>콘텐츠 인사이트 아카이브 — {len(items)}건</title>
<meta name="description" content="인스타그램·스레드·유튜브·블로그·칼럼·PDF 자료를 읽고 정리한 리포트 {len(items)}건의 통합 아카이브.">
<style>
:root{{
  --paper:#F9F7F2; --card:#FFFFFF; --ink:#181410; --ink2:#3A3128; --muted:#6B6055;
  --muted2:#8E8377; --line:#E7E0D3; --line2:#D6CCB9;
  --sans:'Pretendard',-apple-system,BlinkMacSystemFont,'Apple SD Gothic Neo','Noto Sans KR','Malgun Gothic',sans-serif;
  --serif:'Hahmlet','Nanum Myeongjo',Georgia,serif;
  --mono:'JetBrains Mono',ui-monospace,monospace;
}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--paper);color:var(--ink2);font-family:var(--sans);font-size:15.5px;
  line-height:1.62;letter-spacing:-.01em;-webkit-font-smoothing:antialiased}}
.wrap{{max-width:1180px;margin:0 auto;padding:26px 20px 80px}}
.mast{{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;
  border-bottom:2px solid var(--ink);padding-bottom:14px}}
.mast .kick{{font-family:var(--mono);font-size:10.5px;font-weight:700;letter-spacing:.16em;
  text-transform:uppercase;color:var(--muted2);margin:0 0 8px}}
h1{{font-family:var(--serif);font-size:clamp(24px,4.6vw,36px);line-height:1.26;letter-spacing:-.035em;
  margin:0;color:var(--ink)}}
.mast .n{{font-family:var(--mono);font-size:12px;color:var(--muted);letter-spacing:.04em}}
.lead{{font-size:14.6px;color:var(--muted);margin:16px 0 22px;max-width:70ch}}
.tabs{{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 12px}}
.tab{{font-family:var(--sans);font-size:13.4px;font-weight:650;color:var(--ink2);background:#fff;
  border:1px solid var(--line2);border-radius:999px;padding:8px 15px;cursor:pointer}}
.tab b{{font-family:var(--mono);font-size:11px;color:var(--muted2);margin-left:4px}}
.tab.active{{background:var(--ink);border-color:var(--ink);color:#FBF9F4}}
.tab.active b{{color:#C8BFAF}}
.chips{{display:flex;gap:7px;flex-wrap:wrap;margin:0 0 18px}}
.chip{{font-size:12.4px;background:transparent;border:1px solid var(--line);border-radius:999px;
  padding:5px 11px;color:var(--muted);cursor:pointer}}
.chip b{{font-family:var(--mono);font-size:10px;color:var(--muted2);margin-left:3px}}
.chip.active{{background:#fff;border-color:var(--ink2);color:var(--ink);font-weight:650}}
input.search{{width:100%;max-width:420px;font-family:var(--sans);font-size:14.5px;padding:11px 15px;
  border:1px solid var(--line2);border-radius:11px;background:#fff;color:var(--ink);margin:0 0 6px}}
input.search:focus{{outline:2px solid #D9CDB8;outline-offset:0}}
.count{{font-family:var(--mono);font-size:12px;color:var(--muted2);margin:10px 0 20px}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(318px,1fr));gap:20px}}
.card{{display:flex;flex-direction:column;background:var(--card);border:1px solid var(--line);
  border-radius:16px;overflow:hidden;text-decoration:none;color:inherit;
  box-shadow:0 1px 2px rgba(24,20,16,.04),0 14px 30px -22px rgba(24,20,16,.3);
  transition:transform .16s ease,box-shadow .16s ease}}
.card:hover{{transform:translateY(-2px);box-shadow:0 2px 6px rgba(24,20,16,.06),0 20px 34px -22px rgba(24,20,16,.4)}}
.thumb{{aspect-ratio:16/9;background:#F1EDE4;overflow:hidden}}
.thumb img{{width:100%;height:100%;object-fit:cover;display:block}}
.body{{padding:14px 16px 16px;display:flex;flex-direction:column;gap:7px;flex:1}}
.row{{display:flex;justify-content:space-between;align-items:center;gap:10px}}
.kind{{font-size:11.2px;font-weight:700;letter-spacing:.02em}}
.date{{font-family:var(--mono);font-size:11.2px;color:var(--muted2)}}
h3{{font-size:15.6px;line-height:1.44;letter-spacing:-.02em;font-weight:720;color:var(--ink);margin:0}}
.meta{{font-size:12.2px;color:var(--muted2);margin:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.tags{{display:flex;gap:5px;flex-wrap:wrap;margin-top:auto;padding-top:4px}}
.tag{{font-size:11px;color:var(--muted);background:#F4F0E8;border-radius:999px;padding:3px 8px}}
.empty{{grid-column:1/-1;text-align:center;color:var(--muted2);padding:60px 0;font-size:14px}}
.foot{{margin-top:50px;border-top:1px solid var(--line2);padding-top:16px;font-family:var(--mono);
  font-size:11px;letter-spacing:.06em;color:var(--muted2);display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}}
</style>
</head>
<body>
<div class="wrap">
  <header class="mast">
    <div>
      <p class="kick">Content Insight Archive · GitHub Pages</p>
      <h1>콘텐츠 인사이트 아카이브</h1>
    </div>
    <div class="n">{len(items)} REPORTS · {len(tag_counts_sorted)} TAGS</div>
  </header>
  <p class="lead">인스타그램·스레드·유튜브·네이버 블로그·칼럼·PDF 전자책을 대신 읽고 매거진 아티클로 정리한 리포트 모음입니다.
  구분 탭과 태그로 골라 보세요. 카드를 누르면 리포트가 바로 열립니다.</p>

  <div class="tabs">{''.join(tabs)}</div>
  <div class="chips" id="chips">{''.join(chips)}</div>
  <input class="search" id="q" type="search" placeholder="제목·작성자·태그로 검색…" aria-label="검색">
  <p class="count" id="count"></p>

  <div class="grid" id="grid">
{chr(10).join(cards)}
    <p class="empty" id="empty" hidden>조건에 맞는 리포트가 없습니다.</p>
  </div>

  <div class="foot"><span>jdy1004-alt.github.io/content-archive</span><span>UPDATED {max(d['date'] for d in items).replace('-', '.')}</span></div>
</div>
<script>
const tabs=[...document.querySelectorAll('.tab')],chips=[...document.querySelectorAll('.chip')];
const q=document.getElementById('q'),cards=[...document.querySelectorAll('.card')];
const count=document.getElementById('count'),empty=document.getElementById('empty');
let kind='all',tag='all',kw='';
function apply(){{
  let n=0;
  cards.forEach(c=>{{
    const ok=(kind==='all'||c.dataset.kind===kind)
      &&(tag==='all'||(c.dataset.tags||'').split('|').includes(tag))
      &&(!kw||c.dataset.search.includes(kw));
    c.hidden=!ok; if(ok) n++;
  }});
  empty.hidden=n>0;
  count.textContent=n+'건 표시 중 / 전체 '+cards.length+'건';
}}
tabs.forEach(t=>t.onclick=()=>{{tabs.forEach(x=>x.classList.remove('active'));t.classList.add('active');kind=t.dataset.kind;apply();}});
chips.forEach(c=>c.onclick=()=>{{chips.forEach(x=>x.classList.remove('active'));c.classList.add('active');tag=c.dataset.tag;apply();}});
q.oninput=e=>{{kw=e.target.value.trim().toLowerCase();apply();}};
apply();
</script>
</body>
</html>
"""

open(os.path.join(REPO, "index.html"), "w", encoding="utf-8").write(html)
print("index.html", len(html), "cards", len(cards), "tags", len(tag_counts_sorted))
