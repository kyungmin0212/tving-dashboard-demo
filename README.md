# TVING 데일리 코멘트 대시보드 — 데모

실습용으로 만든 TVING 데일리 성과 코멘트 대시보드의 **데모 버전**입니다.
실제 광고 성과 데이터는 전혀 포함하지 않으며, 모든 수치는 `mock_data.py`에서
날짜 기반 시드로 생성한 랜덤 값입니다. 실제 클라이언트 구글시트/키워드 리포트에는
접근하지 않습니다.

## 로컬 실행

```
pip install -r requirements.txt
streamlit run dashboard.py
```

## Streamlit Community Cloud 배포

1. 이 저장소를 GitHub에 push (Public)
2. https://share.streamlit.io 에서 "New app" → 이 저장소 선택 → Main file: `dashboard.py`
3. 배포되면 발급되는 URL로 접근 가능

## 실제 버전과의 차이

실제 운영 버전(`tving-dashboard/`, 비공개)은 Google Sheets API로 실제 TVING
캠페인 시트를 읽고, 매일 전달받는 실제 키워드 리포트 엑셀을 사용합니다.
이 데모는 그 구조/UI만 재현한 것입니다.
