# 인용 문맥과 반대 근거

[Deep Research Kit](https://github.com/parkjui92/deep-research-kit) 결과 ZIP에서 `review-evidence.json`을 꺼낸 뒤 새 원장을 만든다.

```bash
python3 scripts/fv.py import-review review-evidence.json -o review.fv.json
# 아래 절차에 따라 원문 대조와 반례 검토를 마친 뒤 실행
python3 scripts/fv.py check review.fv.json --final && python3 scripts/fv.py report review.fv.json -o review.md
```

이미 있는 원장은 덮어쓰지 않는다. 이관된 값은 모두 PENDING이므로 검증 전 마지막 명령은 실패해야 한다. `matrix.id`는 비교표 근거 ID이고 `locators`는 PDF 쪽과 원문 발췌다. 비교표 채택은 연구자가 그 값을 추출에 사용하기로 한 결정이다. 원문을 검증자가 다시 확인하고 [원장의 checks](ledger.md)를 작성한다. 인용 위치와 PDF 해시를 함께 대조한다.

## 핵심 주장 점검

1. 결론을 바꾸는 주장에는 `critical: true`를 표시한다. 일반 원장의 예전 항목은 그대로 읽을 수 있다.
2. 각 대조의 `relation`은 support(지지), oppose(반박), method(방법 차용), background(배경), uncertain(판단 유보) 중 하나다. 방법·배경 인용은 효과의 증거로 세지 않는다. 반대 결과가 다른 연도·대상에서 나왔으면 모집단 차이를 기록한다.
3. 결론에 가장 불리한 가설을 먼저 세운다. 같은 대상·기간·지표에서 반대 결과, 무효과, 정정 공지를 검색한다. 가령 “기술이전액이 실제 수입으로 이어졌다”의 반례는 미수령 마일스톤이나 해지 계약이다. 조사자가 아래와 같이 탐색 기록을 주장에 넣는다. 이 명령은 검색이나 문맥 판정을 대신하지 않는다.

```json
{"counter":{"status":"not_found_in_scope","query":"계약 해지 OR 미수령","scope":"가상 자료 2025년 표 2·3","limits":"입금 명세와 2026년 변경계약은 미확인"}}
```

4. 미검색은 pending, 접근 실패는 blocked, 범위 안에서 찾지 못하면 not_found_in_scope다. found이면 source(원장 ID), locator(위치), excerpt(발췌)를 추가한다. 미검색·접근 실패·상충 근거가 남은 채 VERIFIED로 내보내지 않는다. 원문에 접근하지 못하면 NEEDS_REVIEW와 사유·후속 조치를 남긴다.
5. 요약에는 근거가 허용하는 범위만 남긴다. 발췌문·검색어·근거 한계가 외부로 나가는지 내보내기 전에 확인한다.
