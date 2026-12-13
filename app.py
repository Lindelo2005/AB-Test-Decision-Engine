import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

import streamlit as st
import pandas as pd
from analyze import two_proportion_ztest, lift_and_ci, required_sample_size, decision
from load_data import load_cookie_cats

st.set_page_config(
    page_title="A/B Test Decision Engine",
    layout="wide",
    initial_sidebar_state="expanded",
)
st.title("🧪 A/B Test Decision Engine")
st.markdown("Turn experimental evidence into a shipping decision — with statistical rigor.")

# --- Sidebar mode selector (stacked, prominent buttons) ---
st.sidebar.markdown("### Select Data Source")
if "mode" not in st.session_state:
    st.session_state.mode = "Cookie Cats dataset"

modes = [
    ("📊 Cookie Cats dataset", "Cookie Cats dataset"),
    ("✏️ Manual input", "Manual input"),
    ("📁 Upload CSV", "Upload CSV"),
]

for label, value in modes:
    if st.sidebar.button(
        label,
        use_container_width=True,
        type="primary" if st.session_state.mode == value else "secondary",
    ):
        st.session_state.mode = value

mode = st.session_state.mode
st.sidebar.success(f"Active: {mode}")
c_conv = c_n = t_conv = t_n = None

# ---------- Mode: Cookie Cats ----------
if mode == "Cookie Cats dataset":
    df, summary = load_cookie_cats()
    control = summary[summary["version"] == "gate_30"].iloc[0]
    treat = summary[summary["version"] == "gate_40"].iloc[0]

    metric = st.sidebar.selectbox("Metric", ["retention_1", "retention_7"])
    c_conv, c_n = int(control[metric]), int(control["users"])
    t_conv, t_n = int(treat[metric]), int(treat["users"])

    st.sidebar.caption(f"gate_30: {c_conv}/{c_n}  •  gate_40: {t_conv}/{t_n}")

# ---------- Mode: Manual input ----------
elif mode == "Manual input":
    st.sidebar.header("Manual inputs")
    c_n = st.sidebar.number_input("Control visitors", min_value=1, value=1000)
    c_conv = st.sidebar.number_input("Control conversions", min_value=0, value=200, max_value=c_n)
    t_n = st.sidebar.number_input("Treatment visitors", min_value=1, value=1000)
    t_conv = st.sidebar.number_input("Treatment conversions", min_value=0, value=250, max_value=t_n)

# ---------- Mode: Upload CSV ----------
else:
    st.sidebar.header("Upload experiment data")
    uploaded = st.sidebar.file_uploader("CSV file", type=["csv"])
    st.sidebar.caption(
        "Accepted formats:\n"
        "1) group,converted (one row per user)\n"
        "2) group,conversions,visitors (summary)"
    )

    if uploaded is not None:
        up = pd.read_csv(uploaded)
        cols = set(up.columns)

        if {"group", "converted"} <= cols:
            agg = up.groupby("group")["converted"].agg(["sum", "count"]).reset_index()
            agg.columns = ["group", "conversions", "visitors"]
        elif {"group", "conversions", "visitors"} <= cols:
            agg = up
        else:
            st.error("CSV must have either (group, converted) or (group, conversions, visitors).")
            st.stop()

        if len(agg) != 2:
            st.error(f"Expected exactly 2 groups, found {len(agg)}.")
            st.stop()

        c_conv, c_n = int(agg.iloc[0]["conversions"]), int(agg.iloc[0]["visitors"])
        t_conv, t_n = int(agg.iloc[1]["conversions"]), int(agg.iloc[1]["visitors"])
        st.sidebar.success(f"Control: {c_conv}/{c_n}  •  Treatment: {t_conv}/{t_n}")
    else:
        st.info("Upload a CSV in the sidebar to compute the decision.")
        st.stop()

# ---------- Compute ----------
z, p = two_proportion_ztest(c_conv, c_n, t_conv, t_n)
abs_lift, rel_lift, lo, hi = lift_and_ci(c_conv, c_n, t_conv, t_n)
label, msg, color = decision(p, lo, hi)

# ---------- Section 1 ----------
st.subheader("1. Observed rates")
col1, col2, col3 = st.columns(3)
col1.metric("Control rate", f"{c_conv/c_n:.2%}")
col2.metric("Treatment rate", f"{t_conv/t_n:.2%}", delta=f"{abs_lift:+.2%} abs")
col3.metric("Relative lift", f"{rel_lift:+.2%}")

# ---------- Section 2 ----------
st.subheader("2. Statistical evidence")
col1, col2, col3 = st.columns(3)
col1.metric("z-statistic", f"{z:.3f}")
col2.metric("p-value", f"{p:.4f}")
col3.metric("95% CI for lift", f"({lo:+.2%}, {hi:+.2%})")
st.write(f"**Statistically significant at α = 0.05:** {'Yes' if p < 0.05 else 'No'}")

# ---------- Section 3 ----------
st.subheader("3. Decision")
color_map = {"green": "✅", "red": "🛑", "orange": "⏳"}
st.markdown(
    f"<div style='padding:1rem;border-radius:0.5rem;background:{color};color:white;'>"
    f"<h3 style='margin:0;'>{color_map[color]} {label}</h3>"
    f"<p style='margin:0.5rem 0 0 0;'>{msg}</p></div>",
    unsafe_allow_html=True,
)

# ---------- Section 4 ----------
st.subheader("4. Was the experiment adequately powered?")
baseline = c_conv / c_n
needed = required_sample_size(baseline, 0.05)
st.write(f"Baseline rate: **{baseline:.2%}**")
st.write(f"Required sample per group (5% relative MDE, 80% power): **{needed:,}**")
st.write(f"Actual sample per group: **min({c_n:,}, {t_n:,}) = {min(c_n, t_n):,}**")

if min(c_n, t_n) < needed:
    st.warning("Underpowered — a non-significant result may just mean 'not enough data'.")
else:
    st.success("Adequately powered — non-significant results are meaningful.")

st.caption(
    "Decision logic: ship only if p < 0.05 AND the CI is entirely above zero. "
    "Stop if p < 0.05 AND the CI is entirely below zero. Otherwise, gather more data."
)