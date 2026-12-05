# 동사 뿌수기 데이터 (data/verbs_es.json)

스페인어 동사 117개 × 시제 8개(현재·점과거·선과거·미래·가능법·접속법 현재 + 과거분사·현재분사). 현재완료·대과거는 앱이 `haber + 과거분사`로 만든다.

- `verbs.tsv` — 동사 목록과 뜻(ko·ja·en). 동사를 늘릴 때는 여기에 한 줄 더하고 `python3 gen.py`.
- `engine.py` — 규칙 + 불규칙 덮어쓰기로 활용형을 만드는 엔진(RAE 2010 표기: rio, hui, huis, riais).
- `gen.py` — 엔진으로 `data/verbs_es.json` 생성. `x` = 규칙에서 벗어난 칸(활용표 노란 칸, 「규칙대로 만든 오답」 보기), `a` = 정답으로 같이 받는 옛 표기(rió, riáis, huí, huís, haber의 hay).
- `cmp.py` — 독립 라이브러리 verbecc(`pip install verbecc`)와 전부 대조. 2026-12-04 결과: 117개 중 차이는 아래뿐이고 모두 엔진 쪽이 맞음.
  - verbecc가 완료형에 형용사형 분사를 씀: elegir→electo, despertar→despierto, nacer→nato, comprender→comprenso (실제 완료형은 elegido·despertado·nacido·comprendido)
  - reír·sonreír의 rió/riáis (RAE 2010 이후 rio/riais, 옛 표기도 정답 처리)
  - haber 현재 3인칭: 조동사 ha (존재의 hay도 정답 처리)
  - verbecc가 pasar에서 오류로 멈춤(규칙 동사라 엔진 결과 그대로)
