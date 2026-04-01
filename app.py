import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import koreanize_matplotlib
import os
import numpy as np

# 페이지 설정
st.set_page_config(
    page_title="K-Movie Strategic Insight Frontier",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 한글 폰트 설정
if os.path.exists("/System/Library/Fonts/Supplemental/AppleGothic.ttf"):
    FONT_PATH = "/System/Library/Fonts/Supplemental/AppleGothic.ttf"
elif os.path.exists("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"):
    FONT_PATH = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf"
else:
    FONT_PATH = None 

# --- [UI/UX] 프리미엄 글래스모피즘 스타일 ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Noto+Sans+KR:wght@300;400;700&display=swap');
    
    .stApp {
        background: radial-gradient(circle at top right, #1a202c, #0e1117);
        background-attachment: fixed;
        color: #f0f6fc;
        font-family: 'Inter', 'Noto Sans KR', sans-serif;
    }

    h1, h2, h3, h4, .stMarkdown, p, span, div {
        color: #f0f6fc !important;
    }
    
    .glass-card {
        background: rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 30px;
        box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
        margin-bottom: 25px;
    }

    [data-testid="stMetric"] {
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 15px;
        padding: 20px;
    }
    
    [data-testid="stMetricValue"] {
        color: #ffca28 !important;
    }
</style>
""", unsafe_allow_html=True)

# 데이터 로드 및 전처리 (all_1 통합 가이드라인 기반)
@st.cache_data
def load_and_prep():
    DATA_DIR = "project_all/data"
    
    def safe_read(file):
        p = os.path.join(DATA_DIR, file)
        return pd.read_csv(p, encoding='utf-8-sig') if os.path.exists(p) else None

    df_det = safe_read("movie_details_integrated.csv")
    df_ts = safe_read("boxoffice_timeseries_integrated.csv")
    df_rev = safe_read("watcha_reviews_popular_integrated.csv")
    df_scen = safe_read("scenario_table_v2.csv")
    
    GROUP_A_MOVIES = ["명량", "기생충", "왕과 사는 남자"]
    
    if df_det is not None:
        df_det['group'] = df_det['movieNm'].apply(lambda x: 'A (천만)' if x in GROUP_A_MOVIES else 'B (상업)')
        df_det['roi'] = ((df_det['revenue'] - df_det['budget']) / df_det['budget'] * 100).replace([np.inf, -np.inf, np.nan], 0)
        
    if df_ts is not None:
        df_ts['group'] = df_ts['movieNm'].apply(lambda x: 'A (천만)' if x in GROUP_A_MOVIES else 'B (상업)')
        drop_rates = []
        for m in df_ts['movieNm'].unique():
            m_df = df_ts[df_ts['movieNm'] == m].sort_values('date')
            w1 = m_df.iloc[0:7]['audiCnt'].sum() if len(m_df) >= 7 else 0
            w2 = m_df.iloc[7:14]['audiCnt'].sum() if len(m_df) >= 14 else 0
            rate = ((w2 - w1) / w1 * 100) if w1 > 0 else 0
            drop_rates.append({'movieNm': m, 'drop_rate': rate})
        df_drop = pd.DataFrame(drop_rates)
        if df_det is not None:
            df_det = df_det.merge(df_drop, on='movieNm', how='left')
            
    return df_det, df_ts, df_rev, df_scen

df_details, df_timeseries, df_reviews, df_scenarios = load_and_prep()

# --- 사이드바: 통합 필터 (Section 1 요구사항) ---
st.sidebar.title("🏛️ 분석 제어 센터")
movie_list = ["전체"] + ["명량", "기생충", "왕과 사는 남자"] + [m for m in df_details['movieNm'].unique() if m not in ["명량", "기생충", "왕과 사는 남자"]]
selected_movie = st.sidebar.selectbox("데이터 분석 대상을 선택하세요", movie_list)

# 데이터 필터링
if selected_movie == "전체":
    f_details = df_details
    f_ts = df_timeseries
    f_rev = df_reviews
else:
    f_details = df_details[df_details['movieNm'] == selected_movie]
    f_ts = df_timeseries[df_timeseries['movieNm'] == selected_movie]
    if df_details is not None and not f_details.empty:
        m_id = f_details['movie_id'].values[0]
        f_rev = df_reviews[df_reviews['movie_id'] == m_id] if df_reviews is not None else None
    else:
        f_rev = None

# --- [상단] 핵심 요약 지표 (KPI Cards) ---
st.title("🚀 K-Movie Strategic Insight Frontier")
st.markdown(f"#### `{selected_movie}` 흥행 성공 요인 통합 분석 대시보드")
st.markdown("---")

col1, col2, col3, col4 = st.columns(4)

if f_details is not None and not f_details.empty:
    # 1. 누적 관객수 (Timeseries audiAcc max 사용)
    total_audi = f_ts['audiAcc'].max() if f_ts is not None else 0
    # 2. 누적 매출액
    total_rev = f_details['revenue'].sum()
    # 3. ROI (%)
    avg_roi = f_details['roi'].mean()
    # 4. 2주차 드롭률 (%)
    avg_drop = f_details['drop_rate'].mean()

    with col1: st.metric("누적 관객수 (명)", f"{total_audi:,.0f}")
    with col2: st.metric("누적 매출액 (억)", f"{total_rev/100000000:,.1f}")
    with col3: st.metric("평균 ROI (%)", f"{avg_roi:.1f}%")
    with col4: st.metric("2주차 드롭률 (%)", f"{avg_drop:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

# --- [메인 섹션] 탭 구성 ---
t1, t2, t3, t4 = st.tabs(["📊 성과 비교", "📈 시계열 추이", "💬 감성 키워드", "💰 투자 시나리오"])

with t1:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("🕸️ 영화별 핵심 역량 방사형 차트")
    # 레이더 차트 (일부 지표 정규화)
    radar_cols = ['popularity', 'vote_average', 'revenue', 'budget', 'drop_rate']
    if f_details is not None:
        df_radar = f_details.copy()
        for c in radar_cols:
            max_v = df_details[c].max()
            if c == 'drop_rate':
                min_v = df_details[c].min()
                df_radar[c] = (df_radar[c] - max_v) / (min_v - max_v) if max_v != min_v else 1.0
            else:
                df_radar[c] = df_radar[c] / max_v if max_v != 0 else 0
        
        categories = ['인기도', '평점', '매출액', '제작비', '유지력']
        fig = go.Figure()
        for _, row in df_radar.iterrows():
            fig.add_trace(go.Scatterpolar(
                r=[row.get('popularity', 0), row.get('vote_average', 0), row.get('revenue', 0), row.get('budget', 0), row.get('drop_rate', 0)],
                theta=categories, fill='toself', name=row['movieNm']
            ))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1]), bgcolor='rgba(0,0,0,0)'), paper_bgcolor='rgba(0,0,0,0)', font_color="#f0f6fc")
        st.plotly_chart(fig, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with t2:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("📈 일별 관객수 유입 트렌드")
    if f_ts is not None:
        fig_line = px.line(f_ts, x='date', y='audiCnt', color='movieNm', template="plotly_dark")
        fig_line.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_line, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

with t3:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("💬 실관람객 주요 키워드 분석")
    if f_rev is not None:
        STOPWORDS = set(["영화", "진짜", "정말", "보고", "봤는데", "하는", "것", "이", "그", "저", "가", "을", "를", "에", "의", "감독", "배우", "있다", "없다", "좋다", "너무", "많이", "보는", "본", "수", "등", "좀", "잘", "영화가", "영화를"])
        text = " ".join(f_rev['review_text'].astype(str).head(1000))
        if text.strip():
            wc = WordCloud(font_path=FONT_PATH, stopwords=STOPWORDS, background_color='rgba(0,0,0,0)', mode='RGBA', colormap='YlOrBr', width=800, height=400).generate(text)
            fig_wc, ax = plt.subplots(facecolor='none'); ax.imshow(wc); ax.axis('off'); st.pyplot(fig_wc)
    st.markdown("</div>", unsafe_allow_html=True)

with t4:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("💰 시나리오별 ROI 예측 히트맵")
    if df_scenarios is not None:
        df_scenarios['ROI'] = pd.to_numeric(df_scenarios['ROI(%)'], errors='coerce')
        fig_h = px.density_heatmap(df_scenarios, x="제작비구간", y="시나리오", z="ROI", color_continuous_scale="Viridis")
        fig_h.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig_h, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# 푸터
st.markdown("""
<div style="text-align: center; margin-top: 50px; padding: 20px; border-top: 1px solid rgba(255,255,255,0.1);">
    <p>© 2026 K-Movie Strategy Lab. All Rights Reserved.</p>
</div>
""", unsafe_allow_html=True)
