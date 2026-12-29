import streamlit as st
import pandas as pd
from agents import (
    run_researcher,
    run_critic,
    run_rebuttal,
    run_risk_reviewer,
    run_cost_analyzer,
    run_judge,
)
from presets import DEMO_PRESETS

st.set_page_config(
    page_title="NEXOLITH | Multi-AI Debate Arena",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for Modern Glassmorphism & Gradient Header
st.markdown(
    """
    <style>
    .main-header {
        background: linear-gradient(135deg, #1e1b4b 0%, #312e81 50%, #0f172a 100%);
        padding: 2rem;
        border-radius: 16px;
        border: 1px solid rgba(129, 140, 248, 0.3);
        margin-bottom: 1.5rem;
        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.3);
    }
    .main-header h1 {
        color: #ffffff;
        margin: 0;
        font-size: 2.3rem;
        letter-spacing: -0.5px;
    }
    .main-header p {
        color: #c7d2fe;
        margin-top: 0.5rem;
        font-size: 1.05rem;
    }
    .agent-card {
        background: rgba(30, 41, 59, 0.65);
        border: 1px solid rgba(148, 163, 184, 0.2);
        border-radius: 12px;
        padding: 1.25rem;
        margin-bottom: 1rem;
    }
    .badge {
        display: inline-block;
        padding: 0.2rem 0.65rem;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 600;
        background: rgba(99, 102, 241, 0.2);
        color: #a5b4fc;
        border: 1px solid rgba(99, 102, 241, 0.4);
        margin-bottom: 0.6rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Sidebar: Agent Lineup & Controls
with st.sidebar:
    st.markdown("## 🤖 Active AI Council")
    st.caption("6 Specialized Models in Sequential Debate")
    st.markdown(
        """
        - **1. Researcher:** `Gemini 3.5 Flash-Lite`
        - **2. Critic:** `OpenAI GPT-OSS 20B`
        - **3. Rebuttal:** `Meta Llama 3.1 8B`
        - **4. Risk Reviewer:** `Alibaba Qwen 3 32B`
        - **5. Cost Analyzer:** `Meta Llama 3.3 70B`
        - **6. Executive Judge:** `Gemini 3.5 Flash-Lite`
        """
    )
    st.divider()
    selected_preset = st.selectbox("⚡ Load Demo Scenario:", list(DEMO_PRESETS.keys()))
    st.info("Tip: Select a preset or enter any custom decision on the main screen.")

# Hero Banner
st.markdown(
    """
    <div class="main-header">
        <h1>⚡ NEXOLITH — Multi-AI Debate Command Center</h1>
        <p>Watch 6 autonomous AI models research, attack, defend, audit risks, and crown the top-performing agent.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

# Input Section
col_input, col_btn = st.columns([4, 1])
with col_input:
    topic = st.text_area(
        "Debate Topic / Decision Question:",
        value=DEMO_PRESETS[selected_preset],
        height=85,
        placeholder="e.g., Should a 3-person startup build its own AI model or use commercial APIs?",
        label_visibility="collapsed",
    )
with col_btn:
    st.write("")
    start_btn = st.button("🚀 Launch Debate", type="primary", use_container_width=True)

if start_btn:
    if not topic.strip():
        st.warning("Please enter a decision topic first.")
    else:
        timings = {}
        progress_bar = st.progress(0, text="Initializing 6-Agent Council...")

        # STEP 1
        with st.spinner("1️⃣ Researcher (Gemini 3.5 Flash-Lite) gathering web evidence..."):
            res_text, sources, res_sec = run_researcher(topic)
            timings["1. Researcher (Gemini 3.5)"] = res_sec
        progress_bar.progress(16, text="Step 1/6 Complete: Researcher finished")

        # STEP 2
        with st.spinner("2️⃣ Critic (OpenAI GPT-OSS 20B) attacking arguments..."):
            crit_text, crit_sec = run_critic(topic, res_text)
            timings["2. Critic (GPT-OSS 20B)"] = crit_sec
        progress_bar.progress(33, text="Step 2/6 Complete: Critic finished")

        # STEP 3
        with st.spinner("3️⃣ Rebuttal (Meta Llama 3.1 8B) defending proposal..."):
            reb_text, reb_sec = run_rebuttal(topic, res_text, crit_text)
            timings["3. Rebuttal (Llama 3.1 8B)"] = reb_sec
        progress_bar.progress(50, text="Step 3/6 Complete: Rebuttal finished")

        # STEP 4
        with st.spinner("4️⃣ Risk Reviewer (Alibaba Qwen 3 32B) scanning for failures..."):
            risk_text, risk_sec = run_risk_reviewer(topic, res_text, crit_text, reb_text)
            timings["4. Risk Reviewer (Qwen 3 32B)"] = risk_sec
        progress_bar.progress(66, text="Step 4/6 Complete: Risk Reviewer finished")

        # STEP 5
        with st.spinner("5️⃣ Cost Analyzer (Meta Llama 3.3 70B) auditing speed & budget..."):
            cost_text, cost_sec = run_cost_analyzer(topic, timings, res_text, crit_text, reb_text, risk_text)
            timings["5. Cost Analyzer (Llama 3.3 70B)"] = cost_sec
        progress_bar.progress(83, text="Step 5/6 Complete: Cost & Time Analyzer finished")

        # STEP 6
        with st.spinner("6️⃣ Executive Judge (Gemini 3.5 Flash-Lite) writing final ruling..."):
            judge_text, judge_sec = run_judge(topic, timings, res_text, crit_text, reb_text, risk_text, cost_text)
            timings["6. Judge (Gemini 3.5)"] = judge_sec
        progress_bar.progress(100, text="✅ All 6 AI Agents Completed!")

        # Top KPI Metrics Row
        total_time = round(sum(timings.values()), 2)
        fastest_agent = min(timings, key=timings.get)
        m1, m2, m3 = st.columns(3)
        m1.metric("Total Debate Duration", f"{total_time}s")
        m2.metric("Fastest AI Agent", fastest_agent.split("(")[0].strip(), f"{timings[fastest_agent]}s")
        m3.metric("AI Models Deployed", "6 Models / 4 Families")

        st.divider()

        # Tabbed Navigation for Clean Presentation
        tab_verdict, tab_debate, tab_audit, tab_metrics = st.tabs(
            [
                "⚖️ Final Verdict & Best Agent",
                "⚔️ Round 1: Debate Clash",
                "🛡️ Round 2: Risk & Cost Audit",
                "📊 Speed Benchmark",
            ]
        )

        with tab_verdict:
            st.markdown('<span class="badge">STEP 6 • GOOGLE GEMINI 3.5 FLASH-LITE • ' + f"{judge_sec}s" + "</span>", unsafe_allow_html=True)
            st.subheader("Executive Judge Ruling & MVP Award")
            st.success(judge_text)

        with tab_debate:
            c1, c2, c3 = st.columns(3)
            with c1:
                st.markdown(f'<div class="agent-card"><span class="badge">1️⃣ RESEARCHER • GEMINI 3.5 ({res_sec}s)</span></div>', unsafe_allow_html=True)
                st.info(res_text)
                with st.expander("🔍 Live Web Sources"):
                    st.text(sources)
            with c2:
                st.markdown(f'<div class="agent-card"><span class="badge">2️⃣ CRITIC • GPT-OSS 20B ({crit_sec}s)</span></div>', unsafe_allow_html=True)
                st.error(crit_text)
            with c3:
                st.markdown(f'<div class="agent-card"><span class="badge">3️⃣ REBUTTAL • LLAMA 3.1 8B ({reb_sec}s)</span></div>', unsafe_allow_html=True)
                st.info(reb_text)

        with tab_audit:
            r1, r2 = st.columns(2)
            with r1:
                st.markdown(f'<div class="agent-card"><span class="badge">4️⃣ RISK REVIEWER • QWEN 3 32B ({risk_sec}s)</span></div>', unsafe_allow_html=True)
                st.warning(risk_text)
            with r2:
                st.markdown(f'<div class="agent-card"><span class="badge">5️⃣ COST & TIME • LLAMA 3.3 70B ({cost_sec}s)</span></div>', unsafe_allow_html=True)
                st.warning(cost_text)

        with tab_metrics:
            df_times = pd.DataFrame(
                {
                    "Agent & AI Model": list(timings.keys()),
                    "Execution Time (s)": list(timings.values()),
                }
            )
            chart_col, table_col = st.columns([2, 1])
            with chart_col:
                st.bar_chart(df_times.set_index("Agent & AI Model"), color="#6366f1")
            with table_col:
                st.dataframe(df_times, use_container_width=True, hide_index=True)

        # Download Report
        report = (
            f"NEXOLITH MULTI-AI DEBATE REPORT\nTOPIC: {topic}\n\n"
            f"1. RESEARCHER ({res_sec}s):\n{res_text}\n\n"
            f"2. CRITIC ({crit_sec}s):\n{crit_text}\n\n"
            f"3. REBUTTAL ({reb_sec}s):\n{reb_text}\n\n"
            f"4. RISK REVIEWER ({risk_sec}s):\n{risk_text}\n\n"
            f"5. COST & TIME ANALYZER ({cost_sec}s):\n{cost_text}\n\n"
            f"6. JUDGE & BEST AGENT AWARD ({judge_sec}s):\n{judge_text}"
        )
        st.download_button("📥 Download Complete Debate Report (.txt)", data=report, file_name="nexolith_report.txt")
