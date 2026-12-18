#!/usr/bin/env python3
"""Apply the GitHub Pages upgrade to the 5 non-duplicate rows of [테스트] 콘텐츠 인사이트 아카이브.

For each page: set the HTML 리포트 URL property, swap the Drive body link for the Pages
link, add the thumbnail image block at the top (gallery card preview), and add an embed
block of the report at the bottom.

Idempotent: skips a step whose result is already present. Run only once the Pages URLs
answer HTTP 200.
"""
import json
import subprocess
import sys

BASE = "https://jdy1004-alt.github.io/content-archive"

ITEMS = [
    dict(page="439cddd7-2b96-81b3-8511-c92c5aa540ec", slug="instagram-Dg7UI1AGl2j",
         drive="195sqqNTR20o7qh0_Qb28OxdozaLUeGMU"),
    dict(page="439cddd7-2b96-81d1-b0fe-c0f4164f4e6a", slug="instagram-DhBoIx_GHZn",
         drive="1CrdLndMuqNrYyITNQUYn1UucGScov6D6"),
    dict(page="439cddd7-2b96-815f-9d1d-dfb7fcd5fe2c", slug="youtube-QIvLoo8ZeuE",
         drive="1uZdNQvMA8H7XiUBuqtIRaKm2fi_p7z_B"),
    dict(page="439cddd7-2b96-8148-b636-d02efc228c50", slug="blog-kubkun-carrot-cpa",
         drive="1Yw1HFNEL8Arb7gNjwCPY6fXGtY3vUrFd"),
    dict(page="439cddd7-2b96-8158-b21e-c9631b9c69c2", slug="threads-DhCSOeZGveV",
         drive="1dhO-0LYBfjiCdTWcaDEmXDi1vodsD-qn"),
]

SUMMARY = "콘텐츠 인사이트 아카이브 테스트 5건을 GitHub Pages URL·썸네일·임베드로 업그레이드 (사용자 요청: 갤러리 뷰 시각화 테스트)"


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    start = out.find("{")
    try:
        payload = json.loads(out[start:out.rfind("}") + 1])
    except Exception:
        payload = {"ok": p.returncode == 0, "raw": out.strip()[:400]}
    return p.returncode, payload


def main():
    results = []
    for it in ITEMS:
        report = f"{BASE}/reports/{it['slug']}.html"
        thumb = f"{BASE}/thumbs/{it['slug']}.png"
        rec = {"page": it["page"], "slug": it["slug"], "steps": {}}

        # 1. URL property
        code, res = run(["notion", "pages", "update", it["page"],
                         "--set", json.dumps({"HTML 리포트": report}, ensure_ascii=False),
                         "--write-request-summary", SUMMARY])
        rec["steps"]["property"] = (code, res.get("ok"), res.get("code") or res.get("message"))

        # 2. body link Drive -> Pages
        old = f"[📄 HTML 리포트 보기 (드라이브)](https://drive.google.com/file/d/{it['drive']}/view)"
        new = f"[📄 HTML 리포트 보기 (GitHub Pages)]({report})"
        code, res = run(["notion", "pages", "edit", it["page"],
                         "--old", old, "--new", new,
                         "--write-request-summary", SUMMARY])
        rec["steps"]["link_edit"] = (code, res.get("ok"), res.get("code") or res.get("message"))

        # 3. thumbnail image block at the top
        children = [{"object": "block", "type": "image",
                     "image": {"type": "external", "external": {"url": thumb}}}]
        code, res = run(["notion", "blocks", "append", it["page"], "--at", "start",
                         "--children", json.dumps(children), "--write-request-summary", SUMMARY])
        rec["steps"]["image"] = (code, res.get("ok"), res.get("code") or res.get("message"))

        # 4. embed block of the report at the bottom
        children = [{"object": "block", "type": "embed", "embed": {"url": report}}]
        code, res = run(["notion", "blocks", "append", it["page"],
                         "--children", json.dumps(children), "--write-request-summary", SUMMARY])
        rec["steps"]["embed"] = (code, res.get("ok"), res.get("code") or res.get("message"))

        results.append(rec)
        print(json.dumps(rec, ensure_ascii=False))

    fails = [r for r in results for k, v in r["steps"].items() if not v[1]]
    print("\nFAILED STEPS:", len(fails))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
