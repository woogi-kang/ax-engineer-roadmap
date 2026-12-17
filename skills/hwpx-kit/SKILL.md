---
name: hwpx-kit
description: 순수 Python 표준 라이브러리로 한국 OWPML(.hwpx) 문서의 문단·표·조항 구조를 추출해 AI 판독용 Markdown/JSON으로 변환하고, 사내 양식 .hwpx 템플릿에 데이터를 채워 보고서를 생성한다.
---

# hwpx-kit

한컴오피스 같은 외부 데스크톱 바이너리 없이 Linux/macOS/Windows 서버 환경에서 `.hwpx`(KS X 6101 OWPML, ZIP+XML) 문서를 읽고 생성하는 순수 Python 스킬입니다.

## 언제 사용하나

- 시방서·계약서·사내 규정(`.hwpx`)을 AI 검색(RAG)이나 검토용으로 구조화할 때
- 표(Table), 줄바꿈(`<hp:lineBreak/>`), 탭(`<hp:tab/>`), 조항 번호(`제1조`, `제2조` 등)를 문서 순서대로 보존해 Markdown/JSON으로 뽑아야 할 때
- 검토 결과나 보고서 초안을 사내 결재용 `.hwpx` 양식 템플릿(`{{placeholder}}`)에 채워 파일로 내려줄 때 (여러 `<hp:run>`에 나뉜 플레이스홀더 치환 지원)

## CLI 사용법

### 1) HWPX 문서 파싱 (Markdown 또는 JSON 출력)

```bash
python3 skills/hwpx-kit/scripts/hwpx_tool.py parse path/to/doc.hwpx --format markdown
python3 skills/hwpx-kit/scripts/hwpx_tool.py parse path/to/doc.hwpx --format json
```

### 2) 새 HWPX 문서 생성

```bash
python3 skills/hwpx-kit/scripts/hwpx_tool.py create out.hwpx \
  --title "시방서 검토 보고서" \
  --paragraph "제1조 (목적) 본 문서는 입찰 시방서 검토 결과를 정리한다." \
  --paragraph "제2조 (주요 리스크) 납기 및 지체상금 조항 확인 필요."
```

### 3) 사내 양식 `.hwpx` 템플릿 채우기 (`{{placeholder}}` 치환)

```bash
python3 skills/hwpx-kit/scripts/hwpx_tool.py fill template.hwpx filled.hwpx \
  --data '{"project_name": "공공 AX 포털 구축", "reviewer": "김담당", "status": "초안(승인 대기)"}'
```

## 제한 사항과 경계

- 생성 결과물은 KS X 6101 / OWPML 구조(`mimetype`, `version.xml`, `META-INF/container.xml`, `Contents/content.hpf`, `Contents/header.xml` `<hh:refList>`, `Contents/section0.xml` `<hp:secPr>`) 준수를 목표로 합니다.
- LibreOffice는 `.hwpx`를 기본 네이티브 포맷으로 지원하지 않으므로, 생성 문서 확인에는 한컴오피스(한글) 또는 OWPML 호환 도구를 사용합니다.
- ZIP 폭탄 방어를 위해 파싱·템플릿 치환 시 항목당 20 MiB, 전체 50 MiB의 압축 해제 크기 상한을 적용합니다.
- 구형 바이너리 `.hwp`(OLE2)나 스캔 PDF·도면 이미지는 직접 XML 파싱이 불가능하므로, 상위 파이프라인의 변환 어댑터(예: `capstone/app/ingest.py`의 `DocumentConverterRegistry`)를 통해 텍스트/Markdown 또는 `.hwpx`로 전처리한 뒤 처리합니다.
