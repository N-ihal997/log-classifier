"""
app.py
------
Streamlit frontend for the Log Classifier.
Make sure the FastAPI backend (api.py) is running on port 8000 first!
"""

import streamlit as st
import requests
import json

# --- Page config ---
st.set_page_config(
    page_title="Log Classifier",
    page_icon="🔍",
    layout="wide",
)

API_URL = "http://localhost:8000"

# --- Category colors and icons ---
CATEGORY_STYLE = {
    "Security Alert":  {"icon": "🔴", "color": "#ff4b4b"},
    "Resource Usage":  {"icon": "🟡", "color": "#ffa500"},
    "Workflow Error":  {"icon": "🟠", "color": "#ff6b35"},
    "Bug/Exception":   {"icon": "🔵", "color": "#4b8bff"},
    "General Info":    {"icon": "🟢", "color": "#21c55d"},
    "Unknown":         {"icon": "⚪", "color": "#888888"},
}

METHOD_STYLE = {
    "regex": {"icon": "⚡", "label": "Regex (Fast)"},
    "llm":   {"icon": "🤖", "label": "LLM (Smart)"},
}

# --- Header ---
st.title("🔍 Log Classifier")
st.markdown("**Hybrid classifier** using Regex + LLM — paste any programming log to classify it instantly.")
st.divider()

# --- Check API health ---
def check_api():
    try:
        r = requests.get(f"{API_URL}/health", timeout=3)
        return r.status_code == 200
    except:
        return False

api_alive = check_api()
if api_alive:
    st.success("✅ API is connected and running", icon="✅")
else:
    st.error("❌ API is not running! Open a second terminal and run: `python api.py`")
    st.stop()

st.divider()

# --- Tabs ---
tab1, tab2 = st.tabs(["📋 Single Log", "📦 Batch Classify"])

# ==============================
# TAB 1 — Single Log Classifier
# ==============================
with tab1:
    st.subheader("Classify a Single Log")

    # Example logs users can click
    st.markdown("**Try an example:**")
    examples = [
        "Multiple login failures encountered on user 9852 account",
        "CPU usage at 95.3% on production server node-4",
        "NullPointerException at line 204 in UserService.java",
        "Connection pool exhausted after 30 retries on db-replica-2",
        "Worker thread deadlock detected in transaction manager",
        "Backup completed successfully: 3.2 GB archived",
    ]

    cols = st.columns(3)
    for i, ex in enumerate(examples):
        if cols[i % 3].button(ex[:45] + "...", key=f"ex_{i}"):
            st.session_state["log_input"] = ex

    st.markdown("")
    log_input = st.text_area(
        "Or type your own log message:",
        value=st.session_state.get("log_input", ""),
        height=100,
        placeholder="e.g. Multiple login failures on user account 1234...",
    )

    if st.button("🔍 Classify", type="primary", use_container_width=True):
        if not log_input.strip():
            st.warning("Please enter a log message first.")
        else:
            with st.spinner("Classifying..."):
                try:
                    response = requests.post(
                        f"{API_URL}/classify",
                        json={"log": log_input},
                        timeout=30,
                    )
                    result = response.json()

                    label = result.get("label", "Unknown")
                    method = result.get("method", "unknown")
                    confidence = result.get("confidence", "low")
                    reasoning = result.get("reasoning", "")

                    style = CATEGORY_STYLE.get(label, CATEGORY_STYLE["Unknown"])
                    method_info = METHOD_STYLE.get(method, {"icon": "❓", "label": method})

                    st.markdown("### Result")

                    col1, col2, col3 = st.columns(3)

                    col1.metric(
                        label="Category",
                        value=f"{style['icon']} {label}",
                    )
                    col2.metric(
                        label="Method Used",
                        value=f"{method_info['icon']} {method_info['label']}",
                    )
                    col3.metric(
                        label="Confidence",
                        value=confidence.capitalize(),
                    )

                    if reasoning:
                        st.info(f"💡 **Reasoning:** {reasoning}")

                    # Color banner
                    st.markdown(
                        f"""<div style="background-color:{style['color']}22;
                        border-left: 5px solid {style['color']};
                        padding: 12px 16px; border-radius: 6px; margin-top: 10px;">
                        <b>{style['icon']} {label}</b> — classified via <b>{method_info['label']}</b>
                        </div>""",
                        unsafe_allow_html=True,
                    )

                except Exception as e:
                    st.error(f"Error calling API: {e}")

# ==============================
# TAB 2 — Batch Classifier
# ==============================
with tab2:
    st.subheader("Classify Multiple Logs at Once")
    st.markdown("Paste one log per line (max 50):")

    batch_input = st.text_area(
        "Logs (one per line):",
        height=200,
        placeholder="""Multiple login failures on user account 1234
CPU usage at 95% on production server
NullPointerException at line 88 in OrderService
Connection pool exhausted after 30 retries
Backup completed successfully""",
    )

    if st.button("🚀 Classify All", type="primary", use_container_width=True):
        logs = [l.strip() for l in batch_input.strip().splitlines() if l.strip()]
        if not logs:
            st.warning("Please enter at least one log message.")
        elif len(logs) > 50:
            st.warning("Maximum 50 logs at once.")
        else:
            with st.spinner(f"Classifying {len(logs)} logs..."):
                try:
                    response = requests.post(
                        f"{API_URL}/classify/batch",
                        json={"logs": logs},
                        timeout=60,
                    )
                    results = response.json()

                    st.markdown(f"### Results — {len(results)} logs classified")

                    # Summary counts
                    label_counts = {}
                    for r in results:
                        label_counts[r["label"]] = label_counts.get(r["label"], 0) + 1

                    summary_cols = st.columns(len(label_counts))
                    for i, (label, count) in enumerate(label_counts.items()):
                        style = CATEGORY_STYLE.get(label, CATEGORY_STYLE["Unknown"])
                        summary_cols[i].metric(f"{style['icon']} {label}", count)

                    st.divider()

                    # Individual results
                    for r in results:
                        label = r["label"]
                        method = r["method"]
                        style = CATEGORY_STYLE.get(label, CATEGORY_STYLE["Unknown"])
                        method_info = METHOD_STYLE.get(method, {"icon": "❓", "label": method})

                        with st.expander(f"{style['icon']} {label}  |  {method_info['icon']} {method_info['label']}  —  {r['log'][:70]}"):
                            st.markdown(f"**Full log:** {r['log']}")
                            st.markdown(f"**Category:** {label}")
                            st.markdown(f"**Method:** {method_info['label']}")
                            st.markdown(f"**Confidence:** {r['confidence']}")
                            if r.get("reasoning"):
                                st.markdown(f"**Reasoning:** {r['reasoning']}")

                except Exception as e:
                    st.error(f"Error calling API: {e}")

# --- Footer ---
st.divider()
st.markdown(
    "<center><sub>Log Classifier — Regex + LLM Hybrid | Built with FastAPI + Streamlit + Groq</sub></center>",
    unsafe_allow_html=True,
)
