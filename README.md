# 🏹 K-Movie Strategic Insight Frontier

이 프로젝트는 한국 영화 시장의 흥행 지표를 통합 분석하고, 시나리오별 투자 전략을 도출하기 위한 데이터 기반 인터랙티브 대시보드입니다.

## 🌟 주요 기능 (Key Features)

- **글로벌 필터 및 요약 지표**: [명량], [기생충], [왕과 사는 남자] 등 천만 흥행작과 전체 시장 데이터를 선택하여 비교 분석할 수 있습니다.
- **4대 핵심 KPI 관리**:
  1. **누적 관객수**: 최종 흥행 규모의 척도
  2. **누적 매출액**: 비즈니스 성공의 실직적 지표
  3. **평균 ROI (%)**: 투자 대비 수익 효율성
  4. **2주차 드롭률 (%)**: 관객 유지력 및 장기 상영 여부 판단
- **심층 시각화**: 방사형 역량 분석, 시계열 추이, 리뷰 감성 키워드 클라우드, ROI 예측 히트맵 등 지원.

## 🛠️ 설치 및 실행 (Installation & Execution)

### 1. 환경 설정 (Virtual Environment)
본 프로젝트는 `uv`를 패키지 매니저로 사용합니다.
```bash
uv venv
source .venv/bin/activate
```

### 2. 패키지 설치 (Dependencies)
```bash
uv pip install -r requirements.txt
```

### 3. 대시보드 실행 (Run Dashboard)
```bash
streamlit run app.py
```

## 📊 데이터 구성 (Data Structure)

대시보드는 `project_all/data/` 폴더 내의 통합된 CSV 파일들을 기반으로 작동합니다.
- `movie_details_integrated.csv`: 영화별 메타데이터 및 기본 지표
- `boxoffice_timeseries_integrated.csv`: 일별 박스오피스 시계열 데이터
- `watcha_reviews_popular_integrated.csv`: 관객 리뷰 및 감성 텍스트
- `scenario_table_v2.csv`: 투자 시나리오 분석 데이터

---
© 2026 Movie Strategic Insight Lab. All Rights Reserved.
