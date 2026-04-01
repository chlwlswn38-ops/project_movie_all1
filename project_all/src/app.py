import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import koreanize_matplotlib
import os
from datetime import datetime
import numpy as np

# 페이지 설정
st.set_page_config(
    page_title="K-Movie Strategic Insight Frontier",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 한글 폰트 설정 (환경별 대응)
if os.path.exists("/System/Library/Fonts/Supplemental/AppleGothic.ttf"):
    FONT_PATH = "/System/Library/Fonts/Supplemental/AppleGothic.ttf" # Mac
elif os.path.exists("/usr/share/fonts/truetype/nanum/NanumGothic.ttf"):
    FONT_PATH = "/usr/share/fonts/truetype/nanum/NanumGothic.ttf" # Linux
else:
    FONT_PATH = None 

# --- [UI/UX 디자인] 글래스모피즘 & 고대비 텍스트 스타일 ---
st.markdown(f"""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700&family=Noto+Sans+KR:wght@300;400;700&display=swap');
    
    .stApp {{
        background: radial-gradient(circle at top right, #1a202c, #0e1117);
        background-attachment: fixed;
        color: #f0f6fc;
        font-family: 'Inter', 'Noto Sans KR', sans-serif;
    }}

    /* 고대비 텍스트 가독성 확보 */
    h1, h2, h3, h4, .stMarkdown, p, span, div {{
        color: #f0f6fc !important;
    }}
    
    .glass-card {{
        background: rgba(255, 255, 255, 0.04);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.12);
        padding: 30px;
        box-shadow: 0 12px 40px 0 rgba(0, 0, 0, 0.5);
        margin-bottom: 25px;
    }}

    [data-testid="stMetric"] {{
        background: rgba(255, 255, 255, 0.06);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 15px;
        padding: 20px;
    }}
    
    [data-testid="stMetricValue"] {{
        color: #ffca28 !important; /* Gold point */
    }}

    .stTabs [data-baseweb="tab-list"] {{
        background-color: transparent;
        gap: 15px;
        margin-bottom: 20px;
    }}
    
    .stTabs [data-baseweb="tab"] {{
        background-color: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.1);
        border-radius: 12px 12px 0 0;
        padding: 12px 30px;
        font-weight: 600;
        transition: 0.3s;
    }}
    
    .stTabs [aria-selected="true"] {{
        background-color: rgba(255, 202, 40, 0.15) !important;
        border-bottom: 3px solid #ffca28 !important;
        color: #ffca28 !important;
    }}

    .footer {{
        margin-top: 50px;
        padding: 30px;
        background: rgba(0, 0, 0, 0.3);
        border-top: 1px solid rgba(255, 255, 255, 0.1);
        text-align: center;
        border-radius: 20px 20px 0 0;
    }}
</style>
""", unsafe_allow_html=True)

# 데이터 타임스탬프 추출 헬퍼
def get_data_timestamp(df, col):
    if df is not None and not df.empty and col in df.columns:
        try:
            return str(df[col].max()).split('T')[0]
        except:
            return str(df[col].max())
    return "N/A"

# 데이터 로드 및 전처리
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
    df_lab = safe_read("naver_datalab_integrated.csv")
    
    GROUP_A_MOVIES = ["명량", "기생충", "왕과 사는 남자"]
    GROUP_A_IDS = ["myeongryang", "parasite", "the_kings_garden"]
    
    if df_det is not None:
        df_det['group'] = df_det['movieNm'].apply(lambda x: 'A (천만)' if x in GROUP_A_MOVIES else 'B (상업)')
        df_det['roi'] = ((df_det['revenue'] - df_det['budget']) / df_det['budget'] * 100).replace([np.inf, -np.inf], 0)
        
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
    
    if df_lab is not None:
        df_lab['group'] = df_lab['movie_id'].apply(lambda x: 'A (천만)' if x in GROUP_A_IDS else 'B (상업)')
    if df_rev is not None:
        df_rev['group'] = df_rev['movie_id'].apply(lambda x: 'A (천만)' if x in GROUP_A_IDS else 'B (상업)')
        
    return df_det, df_ts, df_rev, df_scen, df_lab

df_details, df_timeseries, df_reviews, df_scenarios, df_datalab = load_and_prep()

# --- 사이드바: 글로벌 필터 ---
st.sidebar.title("🎛️ 필터 제어 센터")
movie_options = ["전체"] + list(df_details['movieNm'].unique()) if df_details is not None else ["전체"]
selected_movie = st.sidebar.selectbox("영화 대상을 선택하세요", movie_options)

# 데이터 필터링 로직
if selected_movie == "전체":
    filtered_details = df_details
    filtered_ts = df_timeseries
    filtered_rev = df_reviews
else:
    filtered_details = df_details[df_details['movieNm'] == selected_movie] if df_details is not None else None
    filtered_ts = df_timeseries[df_timeseries['movieNm'] == selected_movie] if df_timeseries is not None else None
    # 리뷰 데이터는 movie_id 매핑이 필요할 수도 있음. 여기서는 movieNm 매핑이 가능한지 우회 체크
    if df_details is not None:
        movie_id = df_details[df_details['movieNm'] == selected_movie]['movie_id'].values[0]
        filtered_rev = df_reviews[df_reviews['movie_id'] == movie_id] if df_reviews is not None else None
    else:
        filtered_rev = None

# --- 상단 메인 헤더 & KPI 카드 ---
st.title("🏹 K-Movie Strategic Insight Frontier")
st.markdown(f"#### {selected_movie} 분석 데이터 통합 대시보드")
st.markdown("---")

# 4대 핵심 지표 카드 생성
if filtered_details is not None:
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    total_revenue = filtered_details['revenue'].sum() if 'revenue' in filtered_details.columns else 0
    # 누적 관객수 (데이터에 따라 audiAcc 또는 revenue를 대체용으로 사용 - 여기서는 movie_details 기준)
    # 실제로는 boxoffice_daily_integrated 등에서 audiAcc.max()를 가져오는 것이 정확함
    total_audience = 0
    if filtered_ts is not None and not filtered_ts.empty:
        total_audience = filtered_ts['audiAcc'].max()
    
    avg_roi = filtered_details['roi'].mean() if 'roi' in filtered_details.columns else 0
    avg_drop = filtered_details['drop_rate'].mean() if 'drop_rate' in filtered_details.columns else 0
    
    with kpi1:
        st.metric("누적 관객수", f"{total_audience:,.0f}명")
    with kpi2:
        st.metric("누적 매출액", f"{total_revenue/100000000:,.1f}억")
    with kpi3:
        st.metric("ROI (%)", f"{avg_roi:.1f}%")
    with kpi4:
        st.metric("2주차 드롭률 (%)", f"{avg_drop:.1f}%")

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["🏛️ 시장 전체 대시보드", "⚖️ 그룹별 심층 비교", "📈 여론 및 반응 분석", "💰 통합 투자 전략"])

# Plotly 디자인 헬퍼
def apply_style(fig):
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font=dict(color="#f0f6fc", family="Inter"),
        xaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
        yaxis=dict(gridcolor="rgba(255,255,255,0.05)"),
    )
    return fig

# --- Tab 1: 시장 전체 대시보드 ---
with tab1:
    col1, col2 = st.columns([1, 1.2])
    
    with col1:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("🕸️ 성능 방사형 분석")
        
        if filtered_details is not None and not filtered_details.empty:
            radar_cols = ['popularity', 'vote_average', 'revenue', 'budget', 'drop_rate']
            df_radar = filtered_details.copy()
            # 정규화를 위한 전체 데이터 기준값 확보 (df_details 사용)
            for c in radar_cols:
                if c not in df_radar.columns: continue
                max_val = df_details[c].max()
                if c == 'drop_rate':
                    min_val = df_details[c].min()
                    df_radar[c] = (df_radar[c] - max_val) / (min_val - max_val) if max_val != min_val else 1.0
                else:
                    df_radar[c] = df_radar[c] / max_val if max_val != 0 else 0
            
            categories = ['대중인기도', '매니아평점', '역대매출', '제작볼륨', '흥행지속성']
            fig_radar = go.Figure()
            for i, row in df_radar.iterrows():
                fig_radar.add_trace(go.Scatterpolar(
                    r=[row.get('popularity', 0), row.get('vote_average', 0), row.get('revenue', 0), row.get('budget', 0), row.get('drop_rate', 0)],
                    theta=categories, fill='toself', name=row['movieNm']
                ))
            fig_radar.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1]), bgcolor='rgba(0,0,0,0)'), showlegend=True, paper_bgcolor='rgba(0,0,0,0)')
            st.plotly_chart(apply_style(fig_radar), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.subheader("📊 일별 관객수 추이")
        if filtered_ts is not None:
            fig_line = px.line(filtered_ts, x='date', y='audiCnt', color='movieNm', title="시계열 관객 유입 패턴")
            st.plotly_chart(apply_style(fig_line), use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

# --- Tab 2: 그룹별 심층 비교 ---
with tab2:
    st.subheader("⚖️ 그룹 A(천만) vs 그룹 B(상업) 심층 KPI")
    gk1, gk2, gk3 = st.columns(3)
    
    if df_details is not None:
        df_a = df_details[df_details['group'] == 'A (천만)']
        df_b = df_details[df_details['group'] == 'B (상업)']
        
        def calc_roi(df):
            valid = df[df['budget'] > 0]
            return (valid['revenue'].mean() / valid['budget'].mean() * 100) if not valid.empty else 0

        with gk1: st.metric("평균 ROI", f"{calc_roi(df_a):.1f}%", f"B그룹 대비 {calc_roi(df_a)/calc_roi(df_b):.1f}배" if calc_roi(df_b) > 0 else None)
        with gk2: st.metric("A그룹 드롭률 평균", f"{df_a['drop_rate'].mean():.1f}%")
        with gk3: st.metric("최고 관객수", f"{df_details['revenue'].max()/1000000:.0f}백만", "명량 기준")

    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("📈 그룹별 스크린 점유율 비교")
    if df_timeseries is not None:
        df_scr = df_timeseries.groupby(['group', 'date'])['screen_share'].mean().reset_index()
        fig_c2 = px.line(df_scr, x='date', y='screen_share', color='group', title="일별 스크린 점유율 평균")
        st.plotly_chart(apply_style(fig_c2), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# --- Tab 3: 여론 및 반응 분석 ---
with tab3:
    st.subheader("📈 여론 키워드 클라우드")
    if filtered_rev is not None:
        STOPWORDS = set(["영화", "진짜", "정말", "보고", "봤는데", "하는", "것", "이", "그", "저", "가", "을", "를", "에", "의", "감독", "배우", "있다", "없다", "좋다", "너무", "많이", "보는", "본", "수", "등", "좀", "잘", "영화가", "영화를"])
        text = " ".join(filtered_rev['review_text'].astype(str).head(1000))
        if text.strip():
            wc = WordCloud(font_path=FONT_PATH, stopwords=STOPWORDS, background_color='rgba(0,0,0,0)', mode='RGBA', colormap='YlOrBr', width=800, height=400).generate(text)
            fig_wc, ax = plt.subplots(facecolor='none'); ax.imshow(wc); ax.axis('off'); st.pyplot(fig_wc)
        else:
            st.warning("선택된 조건에 대한 리뷰 데이터가 부족합니다.")

# --- Tab 4: 통합 투자 전략 ---
with tab4:
    st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
    st.subheader("💰 시나리오 ROI 분석")
    if df_scenarios is not None and not df_scenarios.empty:
        df_scenarios['ROI_v'] = pd.to_numeric(df_scenarios['ROI(%)'], errors='coerce')
        fig_h = px.density_heatmap(df_scenarios, x="제작비구간", y="시나리오", z="ROI_v", color_continuous_scale="Viridis", labels={"ROI_v": "ROI (%)"})
        st.plotly_chart(apply_style(fig_h), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

# --- Footer ---
st.markdown(f"""
<div class="footer">
    <h3 style="color: #ffca28 !important;">📊 K-Movie Strategic Insight Lab</h3>
    <p>본 대시보드는 실시간 데이터 연동을 통해 비즈니스 인사이트를 제공합니다.</p>
    <div style="display: flex; justify-content: center; gap: 30px; margin-top: 20px;">
        <div>📍 <strong>관객 데이터:</strong> {get_data_timestamp(df_timeseries, 'date')}</div>
        <div>📍 <strong>리뷰 데이터:</strong> {get_data_timestamp(df_reviews, 'created_at')}</div>
    </div>
    <p style="font-size: 0.8rem; color: #8b949e !important; margin-top: 20px;">
        © 2026 Movie Strategy Lab. Powered by KOBIS & Global Movie DB.
    </p>
</div>
""", unsafe_allow_html=True)
