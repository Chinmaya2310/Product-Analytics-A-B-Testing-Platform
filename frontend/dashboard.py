"""Product Analytics & A/B Testing Dashboard — Streamlit + Plotly"""
import os
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
import requests
from datetime import datetime

API_BASE = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Analytics Platform", page_icon="📊", layout="wide")

@st.cache_data(ttl=60)
def fetch(endpoint, params=None):
    try:
        r = requests.get(f"{API_BASE}{endpoint}", params=params, timeout=5)
        r.raise_for_status()
        return r.json()
    except Exception:
        return None

# Sidebar
st.sidebar.title("📊 Analytics Platform")
page = st.sidebar.radio("Navigation", ["🏠 Overview", "📈 Funnels", "🔁 Retention", "🧪 A/B Testing", "🤖 ML Insights"])
st.sidebar.divider()
health = fetch("/health")

if health is not None:
    st.sidebar.success("🟢 API Connected")
else:
    st.sidebar.error("🔴 API Unreachable")
# Mock fallbacks
def mock_kpis():
    return {"dau":1243,"wau":8712,"mau":31540,"stickiness":3.9,"conversion_rate":4.7,"churn_rate":6.2,"revenue_per_user":14.85,"total_revenue_30d":468249,"new_users_today":87}

def mock_trend():
    dates = pd.date_range(end=datetime.today(), periods=30)
    return {"trend":[{"date":str(d.date()),"dau":int(800+np.random.normal(400,80))} for d in dates]}

def mock_funnel():
    return {"steps":[
        {"step":"signup","users":10000,"conversion_from_top":100.0,"conversion_from_prev":100.0},
        {"step":"login","users":7800,"conversion_from_top":78.0,"conversion_from_prev":78.0},
        {"step":"add_to_cart","users":3900,"conversion_from_top":39.0,"conversion_from_prev":50.0},
        {"step":"checkout_start","users":2300,"conversion_from_top":23.0,"conversion_from_prev":59.0},
        {"step":"purchase","users":1100,"conversion_from_top":11.0,"conversion_from_prev":47.8},
    ]}

def mock_retention():
    weeks = 8
    matrix = {}
    for w in range(weeks):
        date = (datetime.today() - pd.Timedelta(weeks=weeks-w)).strftime("%Y-%m-%d")
        decay = [100,55,42,37,33,30,28,26]
        matrix[date] = {i: decay[i] if i<len(decay) and i<=w else None for i in range(weeks)}
    return {"matrix": matrix}

# ---- Overview ----
if page == "🏠 Overview":
    st.title("📊 Product Analytics Dashboard")
    kpis = fetch("/api/analytics/kpis") or mock_kpis()
    c1,c2,c3,c4 = st.columns(4)
    c1.metric("DAU", f"{kpis.get('dau',0):,}")
    c2.metric("WAU", f"{kpis.get('wau',0):,}")
    c3.metric("MAU", f"{kpis.get('mau',0):,}")
    c4.metric("Stickiness", f"{kpis.get('stickiness',0):.1f}%")
    st.divider()
    c5,c6,c7,c8 = st.columns(4)
    c5.metric("Conversion Rate", f"{kpis.get('conversion_rate',0):.1f}%")
    c6.metric("Churn Rate", f"{kpis.get('churn_rate',0):.1f}%")
    c7.metric("Revenue/User", f"${kpis.get('revenue_per_user',0):.2f}")
    c8.metric("Revenue 30d", f"${kpis.get('total_revenue_30d',0):,.0f}")
    st.divider()
    trend = fetch("/api/analytics/kpis/trend", {"days":30}) or mock_trend()
    df_t = pd.DataFrame(trend.get("trend",[]))
    if not df_t.empty:
        fig = px.area(df_t, x="date", y="dau", title="Daily Active Users — 30 Days", color_discrete_sequence=["#4F8EF7"])
        fig.update_layout(showlegend=False, height=300)
        st.plotly_chart(fig, use_container_width=True)
    evts = fetch("/api/analytics/kpis/events",{"days":7})
    df_ev = pd.DataFrame(evts) if evts else pd.DataFrame({"event_type":["page_view","login","session_start","add_to_cart","purchase"],"count":[28000,12000,9500,4100,1800]})
    fig2 = px.bar(df_ev.sort_values("count"), x="count", y="event_type", orientation="h", title="Events (7d)", color="count", color_continuous_scale="Blues")
    fig2.update_layout(height=350, showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

elif page == "📈 Funnels":
    st.title("📈 Funnel Analysis")
    steps_input = st.text_input("Funnel steps", "signup, login, add_to_cart, checkout_start, purchase")
    steps = [s.strip() for s in steps_input.split(",")]
    lookback = st.slider("Lookback days", 7, 90, 30)
    funnel = fetch("/api/analytics/funnel", {"steps": steps, "lookback_days": lookback}) or mock_funnel()
    if funnel and "steps" in funnel:
        df_f = pd.DataFrame(funnel["steps"])
        fig = go.Figure(go.Funnel(y=df_f["step"], x=df_f["users"], textinfo="value+percent initial",
                                  marker=dict(color=["#4F8EF7","#6BA3F9","#87B8FA","#A3CCFC","#BFE0FE"])))
        fig.update_layout(title="Conversion Funnel", height=450)
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(df_f[["step","users","conversion_from_prev","conversion_from_top"]], use_container_width=True)

elif page == "🔁 Retention":
    st.title("🔁 Retention Analysis")
    cohort_weeks = st.slider("Cohort weeks", 4, 16, 8)
    ret = fetch("/api/analytics/retention", {"cohort_weeks": cohort_weeks}) or mock_retention()
    if ret and "matrix" in ret:
        matrix = ret["matrix"]; cohorts = sorted(matrix.keys())
        data = [[matrix[c].get(w) for w in range(cohort_weeks)] for c in cohorts]
        fig = go.Figure(data=go.Heatmap(z=data, x=[f"Week {w}" for w in range(cohort_weeks)], y=cohorts,
                                         colorscale="Blues", text=[[f"{v:.0f}%" if v else "" for v in row] for row in data],
                                         texttemplate="%{text}", showscale=True))
        fig.update_layout(title="Cohort Retention Heatmap", height=400, xaxis_title="Weeks Since First Event", yaxis_title="Cohort")
        st.plotly_chart(fig, use_container_width=True)

elif page == "🧪 A/B Testing":
    st.title("🧪 A/B Testing")
    tab1, tab2, tab3 = st.tabs(["📋 Experiments","📊 Results","🔢 Sample Size"])
    with tab1:
        exps = fetch("/api/experiments/") or []
        st.dataframe(pd.DataFrame(exps) if exps else pd.DataFrame(), use_container_width=True)
    with tab2:
        exp_id = st.text_input("Experiment ID", "exp_checkout_flow")
        if st.button("Load Results"):
            results = fetch(f"/api/experiments/{exp_id}/results") or {"variant_stats":{"control":{"visitors":1500,"conversions":180,"conversion_rate":0.12},"treatment":{"visitors":1500,"conversions":225,"conversion_rate":0.15}},"significance_test":{"p_value":0.012,"is_significant":True,"relative_lift":0.25,"confidence_interval":[0.01,0.05]}}
            if results and "variant_stats" in results:
                vs = results["variant_stats"]; variants = list(vs.keys())
                c1, c2 = st.columns(2)
                with c1:
                    fig = go.Figure(go.Bar(x=variants, y=[vs[v]["conversion_rate"]*100 for v in variants], marker_color=["#4F8EF7","#F74F4F"], text=[f"{vs[v]['conversion_rate']*100:.1f}%" for v in variants], textposition="outside"))
                    fig.update_layout(title="Conversion Rate", height=300); st.plotly_chart(fig, use_container_width=True)
                with c2:
                    fig2 = go.Figure(go.Bar(x=variants, y=[vs[v]["visitors"] for v in variants], marker_color=["#4F8EF7","#F74F4F"]))
                    fig2.update_layout(title="Visitors", height=300); st.plotly_chart(fig2, use_container_width=True)
                sig = results.get("significance_test",{})
                if sig.get("is_significant"):
                    st.success(f"✅ Significant | p={sig.get('p_value')} | Lift={sig.get('relative_lift',0)*100:.1f}%")
                else:
                    st.warning(f"⏳ Not significant yet | p={sig.get('p_value')}")
    with tab3:
        c1,c2 = st.columns(2)
        with c1: baseline=st.slider("Baseline rate",0.01,0.5,0.10,0.01); mde=st.slider("MDE",0.005,0.1,0.02,0.005)
        with c2: alpha=st.selectbox("Alpha",[0.05,0.01,0.10]); power=st.selectbox("Power",[0.80,0.90,0.95])
        result = fetch("/api/experiments/tools/sample-size",{"baseline_rate":baseline,"mde":mde,"alpha":alpha,"power":power})
        if result:
            c3,c4,c5=st.columns(3)
            c3.metric("Per Variant",f"{result['sample_size_per_variant']:,}"); c4.metric("Total",f"{result['total_sample_size']:,}"); c5.metric("Rel. Lift",f"{mde/baseline*100:.1f}%")

elif page == "🤖 ML Insights":
    st.title("🤖 ML Insights")
    tab1, tab2 = st.tabs(["Churn Prediction","Segmentation"])
    with tab1:
        c1,c2 = st.columns(2)
        with c1:
            days=st.slider("Days inactive",0,120,15); ev=st.slider("Events 30d",0,100,25); pur=st.slider("Purchases 90d",0,20,3)
        with c2:
            sess=st.slider("Sessions 7d",0,30,5); avg=st.slider("Avg daily events",0.0,20.0,3.0,0.5); mdl=st.selectbox("Model",["xgboost","random_forest","logistic_regression"])
        if st.button("Predict"):
            try:
                r = requests.post(f"{API_BASE}/api/ml/churn/predict", json={"days_since_last_event":days,"event_count_30d":ev,"purchase_count_90d":pur,"session_count_7d":sess,"avg_daily_events":avg,"model":mdl}, timeout=15)
                result = r.json()
            except Exception:
                from backend.services.churn_predictor import ChurnPredictor
                p = ChurnPredictor(); p.train()
                result = p.predict({"days_since_last_event":days,"event_count_30d":ev,"purchase_count_90d":pur,"session_count_7d":sess,"avg_daily_events":avg}, mdl)
            prob = result.get("churn_probability",0); risk = result.get("risk_level","")
            emoji = {"high":"🔴","medium":"🟡","low":"🟢"}.get(risk,"⚪")
            st.markdown(f"### {emoji} Churn Probability: **{prob*100:.1f}%** ({risk.upper()} risk)")
            fig = go.Figure(go.Indicator(mode="gauge+number", value=prob*100, title={"text":"Churn Risk (%)"},
                gauge={"axis":{"range":[0,100]},"bar":{"color":"darkred" if prob>0.7 else "orange" if prob>0.4 else "green"},
                       "steps":[{"range":[0,40],"color":"#d4edda"},{"range":[40,70],"color":"#fff3cd"},{"range":[70,100],"color":"#f8d7da"}]}))
            fig.update_layout(height=280); st.plotly_chart(fig, use_container_width=True)
    with tab2:
        seg_data = fetch("/api/ml/segment/summary")
        if not seg_data:
            from backend.services.segmentation import SegmentationService
            seg_data = SegmentationService().get_segment_summary()
        if seg_data and "segments" in seg_data:
            segs = seg_data["segments"]
            df_s = pd.DataFrame([{"Segment":n,"Users":d["user_count"],"Avg Recency":d["avg_recency_days"],"Avg Frequency":d["avg_frequency"],"Avg Revenue":d["avg_monetary"]} for n,d in segs.items()])
            c1,c2=st.columns(2)
            with c1: st.plotly_chart(px.pie(df_s,names="Segment",values="Users",title="User Distribution"), use_container_width=True)
            with c2: st.plotly_chart(px.bar(df_s,x="Segment",y="Avg Revenue",title="Revenue by Segment",color="Segment"), use_container_width=True)
            st.dataframe(df_s, use_container_width=True)
