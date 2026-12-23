# content-archive

콘텐츠 인사이트 아카이브 — 링크·PDF로 받은 자료를 읽고 정리한 매거진 아티클 리포트 모음입니다.
블로그·스레드·인스타그램·유튜브·칼럼·전자책 자료 **110건**을 주제별 리포트로 정리해 쌓아 둡니다.

- 사이트: https://jdy1004-alt.github.io/content-archive/
- 같은 항목을 노션 `콘텐츠 인사이트 아카이브` 데이터베이스에도 정리해 둡니다.

## 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 110건 목록 — 구분 탭(인사이트/고반응/일본 글감/소셜 이슈/학습·서재), 태그 필터, 검색 |
| `reports/<slug>.html` | 리포트 원문 110편 (단일 완결형 HTML, 외부 자산 없음) |
| `thumbs/<slug>.png` | 1200×675 갤러리 썸네일 110장 |
| `tools/items.json` | 110건 마스터 목록 (제목·구분·플랫폼·태그·생성일·작성자·요약·포인트·URL) |
| `tools/*.py` | 아래 파이프라인 스크립트 |

## 썸네일 규칙 (2026-12-18 기준)

- 우측 반투명 인덱스 숫자(`01~05`)는 넣지 않습니다. 대신 **생성일(`2026.12.17`)** 을 우측 상단에 크게 표기합니다.
- 구분별 포인트 컬러: 인사이트 `#1E5F5B` · 고반응 `#A83824` · 일본 글감 `#3E4C7C` · 소셜 이슈 `#7A3B6B` · 학습·서재 `#6B5220`.
- 상단 컬러 바 + `구분 · 플랫폼` 배지 + `#태그` 배지 + 큰 제목(자동 축소·줄바꿈) + 핵심 포인트/수치(검정 알약) + 작성자.

## 쓰기 규칙 (공개 저장소)

- **공개 GitHub Pages 저장소이므로 리포트·썸네일에 개인 이름·개인 브랜드명·개인 사업 구상(전자책 제목 등)을 넣지 않는다.** 개인에게 옮기는 부분은 `내 계정`·`운영자`·`브랜드 계정`·`니치 채널`·`디지털 상품` 같은 일반 표현으로 쓰고, 원문 작성자가 밝힌 이름·상호·지명은 원문 내용이므로 그대로 둔다.

## 새 자료를 추가하는 절차

1. 리포트 HTML을 `reports/<slug>.html`로 넣고, `tools/items.json`에 한 건 추가
   (`slug, source, kind, platform, tags, date, author, title, summary, points, url, metrics`).
2. `python3 tools/make_thumbs.py` — 썸네일 생성(생성일 자동 표기).
3. `python3 tools/build_index.py` — 목록 페이지 재생성(탭·태그·검색 카운트 자동).
4. `git add -A && git commit -m "add <slug>" && git push` — Pages 반영(보통 30~60초).
5. `python3 tools/notion_migrate.py` — 노션 DB에 행 추가.
   `work/notion_migrate_state.json`에 처리한 slug를 기록하므로 **여러 번 실행해도 중복이 생기지 않습니다.**
   이미 등록된 slug는 건너뛰고, 생성만 되고 임베드가 빠진 행은 임베드만 채웁니다.
   **배포 대기:** 썸네일과 리포트 URL이 HTTP 200이 될 때까지(기본 120초, 5초 간격 확인) 기다린 뒤에
   등록합니다. GitHub Pages 빌드가 끝나기 전에 행을 만들면 노션이 실패한 이미지 요청을 캐시해
   `오류 403`이 계속 남기 때문입니다. 시간이 모자라면 아무것도 등록하지 않고 실패로 끝나므로,
   배포가 끝난 뒤 다시 실행하면 됩니다(`--wait-timeout 300`으로 늘리거나 `--no-wait`로 끌 수 있습니다).
   대상 데이터 소스 id는 저장소에 두지 않고 `work/notion_migrate_state.json` 또는 `NOTION_ARCHIVE_DS` 환경변수에서 읽습니다.

## 전체를 다시 만드는 절차

`tools/build_archive_data.py` (기존 모음 자료 → `tools/items.json` + `reports/`) →
`tools/build_idea_reports.py` (일본 글감·소셜 이슈 매거진 HTML 생성) →
`tools/make_thumbs.py` → `tools/build_index.py`.

업로드 이미지와 썸네일은 모두 Pillow로 생성하며, 한글은 Noto Sans CJK KR
(`NotoSansCJKkr-Regular.ttf`)로 그립니다.
