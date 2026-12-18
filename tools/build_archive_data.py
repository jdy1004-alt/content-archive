#!/usr/bin/env python3
"""Build the unified archive dataset (68 items) for GitHub Pages + Notion.

Reads the five mini-apps, normalises every item into one schema, writes the
report HTML files into work/gh-content-archive-clone/reports/ and dumps the
master list to work/gh-content-archive-clone/tools/items.json.
"""
import json
import os
import re
import sys
import html as H

ROOT = "/workspace"  # the user workspace; the mini-app sources live there
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from js_extract import load  # noqa: E402

REPO = os.path.join(ROOT, "work", "gh-content-archive-clone")
REPORTS = os.path.join(REPO, "reports")
os.makedirs(REPORTS, exist_ok=True)

KIND = {
    "인사이트": dict(accent="#1E5F5B", soft="#E3EFEC", label="인사이트"),
    "고반응 레퍼런스": dict(accent="#A83824", soft="#F7E7E2", label="고반응 레퍼런스"),
    "일본 글감": dict(accent="#3E4C7C", soft="#E8EAF2", label="일본 글감"),
    "소셜 이슈": dict(accent="#7A3B6B", soft="#F1E6EE", label="소셜 이슈"),
    "학습·서재": dict(accent="#6B5220", soft="#F2EADA", label="학습·서재"),
}

SLUG_OVERRIDE = {
    "ig-mom-stage-muse7": "instagram-Dg7UI1AGl2j",
    "ig-lingrongdang-100m": "instagram-DhBoIx_GHZn",
    "yt-QIvLoo8ZeuE": "youtube-QIvLoo8ZeuE",
    "blog-kubkun-carrot-cpa": "blog-kubkun-carrot-cpa",
    "th-moneybook-lab-sidejobs-portfolio": "threads-DhCSOeZGveV",
}

PLATFORM_BY_PREFIX = [
    ("ig-", "인스타그램"),
    ("th-", "스레드"),
    ("threads-", "스레드"),
    ("yt-", "유튜브"),
    ("blog-", "네이버 블로그"),
    ("col-", "칼럼"),
]
PLATFORM_KO = {
    "instagram": "인스타그램",
    "threads": "스레드",
    "youtube": "유튜브",
    "blog": "네이버 블로그",
    "column": "칼럼",
    "칼럼": "칼럼",
    "인스타그램": "인스타그램",
    "스레드": "스레드",
    "유튜브": "유튜브",
    "네이버 블로그": "네이버 블로그",
    "pdf": "PDF·전자책",
    "research": "리서치",
    "리서치": "리서치",
    "PDF·전자책": "PDF·전자책",
}


def platform_of(it):
    p = it.get("platform") or it.get("typeLabel") or it.get("type")
    if p in PLATFORM_KO:
        return PLATFORM_KO[p]
    for pre, ko in PLATFORM_BY_PREFIX:
        if it["id"].startswith(pre):
            return ko
    return "리서치"


def tags_of(it):
    tags = it.get("tags") or ([it["tag"]] if it.get("tag") else [])
    out = []
    for t in tags:
        t = str(t).strip().lstrip("#").strip()
        if t and t not in out:
            out.append(t)
    return out


# ── 1. 콘텐츠 인사이트 아카이브 (57) ─────────────────────────────────────────
def load_archive():
    items = json.load(open(os.path.join(ROOT, "archive", "items.json"), encoding="utf-8"))
    reports = load(open(os.path.join(ROOT, "archive", "reports_data.js"), encoding="utf-8").read(),
                   "window.REPORTS_HTML =", open_ch="{")
    out = []
    for it in items:
        slug = SLUG_OVERRIDE.get(it["id"], it["id"])
        body = reports[it["id"]]
        open(os.path.join(REPORTS, slug + ".html"), "w", encoding="utf-8").write(body)
        out.append(dict(
            slug=slug,
            source="archive/" + it["id"],
            kind="인사이트",
            platform=platform_of(it),
            tags=tags_of(it),
            date=it.get("date") or "",
            author=it.get("author") or "",
            title=it["title"],
            summary=it.get("summary") or "",
            points=it.get("points") or [],
            url=it.get("url") or "",
            drive=it.get("driveUrl") or "",
            metrics="",
        ))
    return out


# ── 2. 고반응 콘텐츠 분석 랩 (4) ─────────────────────────────────────────────
VIRAL = [
    dict(
        id="ig-myo-bird", date="2026-12-16", platform="인스타그램",
        author="@myo.saedek · 묘새댁 (인증 · 결혼준비·재테크·체험단)",
        title="댓글 2,240개가 달린 카드뉴스 — ‘버드’ 6장의 바이럴 5단 설계도",
        metrics="💬2,240+ · 🔁26",
        summary="터진 핵심 이유 — 표지에서 대상과 감정을 못 박고, 2장에서 차단 공포를 세운 뒤, 마지막에 고정댓글로 댓글을 두 번 요구했다.",
        points=[
            "구성: 밈+스포일러 표지 → 차단 캡처 → 공식 대안 → 시연 영상 → Q&A 2장",
            "댓글 ÷ 리포스트 = 86:1 — 요구한 행동에만 반응이 몰림",
            "고정댓글 2건: 정답 퀴즈(지식) + 피클·뮤즈·버드 비교(취향)",
        ],
        tags=["밈·호기심", "리드마그넷", "비교·논쟁"],
        url="https://www.instagram.com/p/DhAg2IhE7kr/",
    ),
    dict(
        id="th-sonax-wonju", date="2026-12-16", platform="스레드",
        author="@sonax_dankye · 소낙스 원주 단계점 (팔로워 42)",
        title="팔로워 42명 계정이 조회 1만 — 원주 세차집 딸의 4문장",
        metrics="👀1만 · 💬31 · ❤️86",
        summary="터진 핵심 이유 — 사람 → 사정 → 지역 요청의 4문장. 광고 문법 없이 지역 명사를 세 번 써서, 팔로워 밖 원주 사람에게 먼저 도달했다.",
        points=[
            "구성: 부모님 가게 · 2년 · 비 와서 조용함 · 원주면 연락줘",
            "조회 1만 ÷ 팔로워 42 = 238배 — 추천·토픽 배포로 팔로워 밖 도달",
            "댓글 31 중 위치·저장·견적 문의 3건 — 공개 답글이 곧 안내판",
        ],
        tags=["실전사례", "로컬·비주얼"],
        url="https://www.threads.com/@sonax_dankye/post/DhAHlcQEhb_",
    ),
    dict(
        id="th-pinkdolphinne-109m", date="2026-11-10", platform="스레드",
        author="@pinkdolphinne · INFP 벤틸 공간 (팔로워 131)",
        title="팔로워 131명 계정이 조회 109.8만 — 실명 폭로 9줄의 문법",
        metrics="👀109.8만 · 💬1.7천 · 🔁286",
        summary="터진 핵심 이유 — 실명·학교·아파트로 좌표를 박고, 한우·정장·현금으로 장면을 그린 뒤, “엄마도 줬다”는 자기고백 반전과 두 글자 욕설로 끝낸다. 공분이 인용과 답글로 터진다.",
        points=[
            "구성: 실명 좌표 → 구체 장면(한우·정장) → 비꼬기 → 체벌 고발 → 자기고백 반전 → “ㅆ년”",
            "조회 109.8만 ÷ 팔로워 131 = 8,382배 — 팔로워 밖 추천·재배포로 확산",
            "답글 1.7천 ÷ 좋아요 1.3만 = 13.1% · 공유 392 > 리포스트 286 — 분노가 행동으로 전환",
        ],
        tags=["공분·폭로"],
        url="https://www.threads.com/@pinkdolphinne",
    ),
    dict(
        id="ig-lodie-muse", date="2026-12-15", platform="인스타그램",
        author="@lodieathome · 로디앳홈 | 그릇·리빙 셀렉샵 (게시물 585 · 팔로워 8,411)",
        title="댓글 1,030개를 부른 표지 한 줄 — 계정 5개·맡긴 일 9가지의 11장",
        metrics="💬1,030+ · 🔁22+ · 👥8,411",
        summary="터진 핵심 이유 — 표지 하단에서 먼저 댓글을 청하고, 11장에서 같은 문장으로 한 번 더 청했다. 사이 7장은 요구가 아니라 증거이고, 읽고 있는 캐러셀 자체가 증거로 쓰였다.",
        points=[
            "구성: 표지(하단 CTA) → 계정 5개 공개 → 9가지 목차 → 기능 7장 → 마무리 청유",
            "댓글 1,030 ÷ 리포스트 22 = 46.8:1 — 부탁한 행동에만 반응이 몰림",
            "댓글 1,030 ÷ 팔로워 8,411 = 12.2% · ‘아무 댓글이나 + 무료 10억 토큰’으로 장벽 제거",
        ],
        tags=["리드마그넷", "실전사례"],
        url="https://www.instagram.com/p/Dg-TSJwEiDY/",
    ),
]


def load_viral():
    r1 = load(open(os.path.join(ROOT, "viral-lab", "reports_data.js"), encoding="utf-8").read(),
              "window.REPORTS_HTML =", open_ch="{")
    inline = load(open(os.path.join(ROOT, "viral-lab", "index.html"), encoding="utf-8").read(),
                  "Object.assign(window.REPORTS_HTML,", open_ch="{")
    r1.update(inline)
    out = []
    for v in VIRAL:
        body = r1[v["id"]]
        open(os.path.join(REPORTS, v["id"] + ".html"), "w", encoding="utf-8").write(body)
        out.append(dict(
            slug=v["id"], source="viral-lab/" + v["id"], kind="고반응 레퍼런스",
            platform=v["platform"], tags=v["tags"], date=v["date"], author=v["author"],
            title=v["title"], summary=v["summary"], points=v["points"],
            url=v["url"], drive="", metrics=v["metrics"],
        ))
    return out


# ── 3. 학습·서재 (3) ────────────────────────────────────────────────────────
def load_library():
    items = json.load(open(os.path.join(ROOT, "library", "items.json"), encoding="utf-8"))
    reports = load(open(os.path.join(ROOT, "library", "reports_data.js"), encoding="utf-8").read(),
                   "window.LIBRARY_HTML =", open_ch="{")
    out = []
    for it in items:
        open(os.path.join(REPORTS, it["id"] + ".html"), "w", encoding="utf-8").write(reports[it["id"]])
        out.append(dict(
            slug=it["id"], source="library/" + it["id"], kind="학습·서재",
            platform=PLATFORM_KO.get(it["platform"], "리서치"),
            tags=tags_of(it), date=it["date"], author=it["author"], title=it["title"],
            summary=it["summary"], points=it.get("points") or [], url=it.get("url") or "",
            drive=it.get("driveUrl") or "", metrics="",
        ))
    return out


# ── 4·5. 일본 글감 / 소셜 이슈 ──────────────────────────────────────────────
def load_ideas(path, kind, prefix):
    src = open(os.path.join(ROOT, path, "index.html"), encoding="utf-8").read()
    ideas = load(src, "const IDEAS =")
    return [dict(
        slug=i["id"], source=f"{path}/" + i["id"], kind=kind, platform=i["platform"],
        tags=tags_of(i), date=i["date"], author=i["author"], title=i["title"],
        summary=i["summary"], points=i.get("angles") or [], url=i.get("url") or "",
        drive="", metrics=i.get("metrics", ""), raw=i,
    ) for i in ideas]


def main():
    data = load_archive() + load_viral() + load_library()
    data += load_ideas("japan-ideas", "일본 글감", "jp")
    data += load_ideas("issue-ideas", "소셜 이슈", "issue")

    # duplicate check
    seen_url, dupes = {}, []
    for d in data:
        u = d["url"]
        if u and u in seen_url:
            dupes.append((u, seen_url[u], d["slug"]))
        elif u:
            seen_url[u] = d["slug"]

    out = os.path.join(REPO, "tools", "items.json")
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    from collections import Counter
    print("total", len(data))
    print(Counter(d["kind"] for d in data))
    print(Counter(d["platform"] for d in data))
    print("dup urls", dupes)
    print("no url", [d["slug"] for d in data if not d["url"]])
    print("wrote", out)
    # report files present?
    missing = [d["slug"] for d in data if not os.path.exists(os.path.join(REPORTS, d["slug"] + ".html"))]
    print("missing reports", missing)


if __name__ == "__main__":
    main()
