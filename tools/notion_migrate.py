#!/usr/bin/env python3
"""Idempotently register every archive item as a row of the Notion 콘텐츠 인사이트 아카이브 DB.

State lives in work/notion_migrate_state.json: {"done": {slug: {"page": id, "embed": bool}}}.
A slug already recorded is skipped, so a failed or interrupted run can simply be
started again without creating duplicates.

Thumbnails are served from raw.githubusercontent.com, not GitHub Pages: Pages
answers image requests with a 403 while it is still building (and can keep
doing so for a Notion-side cached fetch), so the image URL in a page body points
at the raw file, which is live as soon as the push lands. Report links and the
<embed> block stay on GitHub Pages.

Deploy gate: a page is registered only once its thumbs/<slug>.png and
reports/<slug>.html actually answer HTTP 200 at the exact URLs Notion fetches
(raw for the thumbnail, Pages for the report). Notion fetches the image once,
when the page is created, and keeps the failure — a page created a few seconds
after `git push`, while Pages was still building, shows `오류 403` forever even
after the file goes live. Waiting (default 120s, polling) instead means a slow
deploy costs a wait, not a broken row.
"""
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request

ROOT = "/workspace"  # the user workspace; the mini-app sources live there
REPO = os.path.join(ROOT, "work", "gh-content-archive-clone")
ITEMS = json.load(open(os.path.join(REPO, "tools", "items.json"), encoding="utf-8"))
STATE_PATH = os.path.join(ROOT, "work", "notion_migrate_state.json")
BASE = "https://jdy1004-alt.github.io/content-archive"
# Thumbnails bypass Pages so a still-building deploy cannot bake an error image
# into a Notion page; reports and embeds keep using Pages (BASE).
THUMB_BASE = "https://raw.githubusercontent.com/jdy1004-alt/content-archive/main/thumbs"
SUMMARY = "콘텐츠 아카이브 항목을 노션 DB에 등록 (사용자 요청)"
# The target data source id is not kept in this public repo: it comes from the
# state file (written on the first run) or from the NOTION_ARCHIVE_DS variable.
DS_ENV = "NOTION_ARCHIVE_DS"
WAIT_TIMEOUT = 120  # seconds to wait for the GitHub Pages build before giving up
WAIT_INTERVAL = 5  # seconds between probes


def url_live(url, timeout=10):
    """True when the URL answers 2xx. HEAD first, GET as a fallback."""
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, method=method,
                                     headers={"User-Agent": "notion-migrate/1.0"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if 200 <= r.status < 300:
                    return True
            continue
        except urllib.error.HTTPError as e:
            if e.code in (403, 405, 501) and method == "HEAD":
                continue  # server dislikes HEAD; retry the same URL with GET
            return False
        except Exception:
            return False
    return False


def wait_deployed(it, timeout=WAIT_TIMEOUT, interval=WAIT_INTERVAL):
    """Block until both the thumbnail and the report answer HTTP 200.

    Probes the exact URLs Notion will fetch, so a stale CDN 404 also holds the
    registration back instead of baking an error image into the page.
    Returns (ok, message).
    """
    urls = [f"{THUMB_BASE}/{it['slug']}.png", f"{BASE}/reports/{it['slug']}.html"]
    started = time.time()
    pending = list(urls)
    while True:
        pending = [u for u in pending if not url_live(u)]
        if not pending:
            waited = round(time.time() - started)
            return True, ("live" if waited == 0 else f"live after {waited}s")
        if time.time() - started >= timeout:
            return False, (f"not live after {timeout}s: " + ", ".join(pending))
        time.sleep(interval)


def load_state():
    if os.path.exists(STATE_PATH):
        return json.load(open(STATE_PATH, encoding="utf-8"))
    return {"done": {}}


def save_state(s):
    json.dump(s, open(STATE_PATH, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def run(args):
    p = subprocess.run(args, capture_output=True, text=True)
    out = (p.stdout or "") + (p.stderr or "")
    i, j = out.find("{"), out.rfind("}")
    try:
        payload = json.loads(out[i:j + 1])
    except Exception:
        payload = {"ok": False, "code": "unparsed", "message": out.strip()[:300]}
    return payload


def body_md(it):
    report = f"{BASE}/reports/{it['slug']}.html"
    thumb = f"{THUMB_BASE}/{it['slug']}.png"
    lines = [f"![]({thumb})", "", it["summary"].strip(), ""]
    for p in it["points"][:5]:
        p = p.replace("\n", " ").strip()
        if p:
            lines.append(f"- {p}")
    lines.append("")
    link = f"[📄 HTML 리포트 보기]({report})"
    if it.get("url"):
        link += f" · [🔗 원문 보기]({it['url']})"
    lines.append(link)
    return "\n".join(lines)


def props(it):
    p = {
        "구분": it["kind"],
        "태그": it["tags"],
        "플랫폼": it["platform"],
        "작성자": it["author"][:200],
        "핵심 요약": it["summary"][:1900],
        "HTML 리포트": f"{BASE}/reports/{it['slug']}.html",
    }
    if it.get("date"):
        p["생성일"] = it["date"]
    if it.get("url"):
        p["원문 링크"] = it["url"]
    return p


def migrate_one(it, state, ds):
    rec = state["done"].get(it["slug"])
    if rec is None:
        if WAIT_TIMEOUT > 0:
            live, msg = wait_deployed(it, WAIT_TIMEOUT)
            if not live:
                return False, f"skipped, nothing registered — Pages {msg}"
        res = run(["notion", "pages", "create", "--parent-data-source", ds,
                   "--title", it["title"], "--set", json.dumps(props(it), ensure_ascii=False),
                   "--markdown", body_md(it), "--write-request-summary", SUMMARY])
        if not res.get("ok"):
            return False, f"create failed: {res.get('code')} {res.get('message')}"
        page = (res.get("data") or {}).get("page", {}).get("id") or (res.get("data") or {}).get("id")
        if not page:
            return False, f"create returned no page id: {json.dumps(res)[:200]}"
        rec = {"page": page, "embed": False}
        state["done"][it["slug"]] = rec
        save_state(state)
        time.sleep(0.35)
    if not rec.get("embed"):
        # the embed block caches a failed fetch the same way the image does
        if WAIT_TIMEOUT > 0:
            live, msg = wait_deployed(it, WAIT_TIMEOUT)
            if not live:
                return False, f"page {rec['page']} created, embed postponed — Pages {msg}"
        children = [{"object": "block", "type": "embed",
                     "embed": {"url": f"{BASE}/reports/{it['slug']}.html"}}]
        res = run(["notion", "blocks", "append", rec["page"], "--children",
                   json.dumps(children), "--write-request-summary", SUMMARY])
        if not res.get("ok"):
            return False, f"embed failed: {res.get('code')} {res.get('message')}"
        rec["embed"] = True
        save_state(state)
    return True, "ok"


def main():
    global WAIT_TIMEOUT
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else 10 ** 6
    if "--wait-timeout" in sys.argv:
        WAIT_TIMEOUT = int(sys.argv[sys.argv.index("--wait-timeout") + 1])
    if "--no-wait" in sys.argv:
        WAIT_TIMEOUT = 0
    state = load_state()
    ds = os.environ.get(DS_ENV) or state.get("ds")
    if not ds:
        print(f"no data source id: set {DS_ENV} or keep it in {STATE_PATH}")
        return 2
    todo = [it for it in ITEMS if it["slug"] not in state["done"] or not state["done"][it["slug"]].get("embed")]
    print("todo", len(todo), "already", len(state["done"]),
          "| deploy gate", f"{WAIT_TIMEOUT}s" if WAIT_TIMEOUT > 0 else "off")
    n = ok = 0
    for it in todo:
        if n >= limit:
            break
        n += 1
        good, msg = migrate_one(it, state, ds)
        ok += 1 if good else 0
        print(("OK  " if good else "FAIL"), it["slug"], msg, flush=True)
        time.sleep(0.35)
    print(f"batch done: {ok}/{n} · total recorded {len(state['done'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
