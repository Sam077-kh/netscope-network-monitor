"""NetScope — a standalone networking portfolio project built with Streamlit."""
from __future__ import annotations

from pathlib import Path
import pandas as pd
import streamlit as st

from analytics import host_summary, normalize_observations, summary_metrics
from probe import PUBLIC_HOSTS, probe_https

st.set_page_config(page_title="NetScope | Network Reliability", page_icon="🌐", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 2rem; max-width: 1280px;}
.hero {background:linear-gradient(115deg,#10243a,#123d56);padding:25px 30px;
       border-radius:16px;color:white;margin-bottom:17px;}
.hero h1{color:white;font-size:2.35rem;margin:0 0 7px 0;}
.hero p{color:#c9deea;margin:0;font-size:1.03rem;}
.note {padding:12px 16px;border-left:4px solid #16a6a5;background:#eff8f8;
       border-radius:5px;color:#173d47;margin:12px 0;}
.smallprint {font-size:.87rem;color:#718096;}
</style>
<div class="hero"><h1>🌐 NetScope</h1>
<p>Network reliability • DNS lookup • TCP connect • TLS handshake • HTTPS response</p></div>
""", unsafe_allow_html=True)
st.caption("An independent networking portfolio project using actual HTTPS probes, CSV analysis, and an explicitly synthetic example dataset.")


def label_number(value: float | int | None, suffix: str = "") -> str:
    if value is None or pd.isna(value):
        return "N/A"
    return f"{value:,.1f}{suffix}" if isinstance(value, float) else f"{value:,}{suffix}"


def show_analysis(df: pd.DataFrame, key_prefix: str) -> None:
    metrics = summary_metrics(df)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("HTTPS checks", label_number(metrics["probes"]))
    c2.metric("HTTP response rate", label_number(metrics["availability_pct"], "%"))
    c3.metric("Mean completion", label_number(metrics["avg_duration_ms"], " ms"))
    c4.metric("Jitter proxy", label_number(metrics["jitter_ms"], " ms"))

    if (~df["success"]).any():
        st.warning(f"{int((~df['success']).sum())} check(s) failed to receive a valid HTTP response.")

    st.subheader("Performance over time")
    st.caption("A point represents one HTTPS attempt. Failed attempts are omitted from the success-time plot, not counted as fast responses.")
    successful = df.loc[df["success"]].sort_values("timestamp")
    if successful.empty:
        st.info("No successful measurements are available to chart.")
    else:
        chart = successful.pivot_table(index="timestamp", columns="host", values="total_ms", aggfunc="mean")
        st.line_chart(chart, y_label="HTTPS completion time (ms)", use_container_width=True)

    st.subheader("Results by host")
    st.dataframe(host_summary(df), hide_index=True, use_container_width=True)

    with st.expander("Inspect individual probe results", expanded=False):
        columns = ["timestamp", "host", "success", "dns_ms", "tcp_ms", "tls_ms", "ttfb_ms", "total_ms", "http_status", "error"]
        st.dataframe(df[columns].sort_values("timestamp", ascending=False), hide_index=True, use_container_width=True)

    st.download_button(
        "⬇️ Download observations as CSV",
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=f"netscope_{key_prefix}_results.csv",
        mime="text/csv", key=f"download_{key_prefix}",
    )


tab_live, tab_upload, tab_demo, tab_about = st.tabs([
    "🔴 Live diagnostics", "📂 Analyze your CSV", "🧪 Demo dataset", "📘 How it works"
])

with tab_live:
    st.subheader("Measure a real public website")
    st.markdown("""<div class="note">Checks run <b>from the Streamlit server</b>, not from your laptop.
    Hosted platforms may block or change outbound connections. For a local-network perspective, run the app on your own Mac.</div>""", unsafe_allow_html=True)
    a, b, c = st.columns([2.1, 1, 1])
    with a:
        friendly = st.selectbox("Approved target", list(PUBLIC_HOSTS), index=0)
    with b:
        attempts = st.selectbox("HTTPS attempts", [1, 2, 3, 4, 5], index=2)
    with c:
        timeout = st.selectbox("Stage timeout", [2.0, 3.0, 5.0], index=1, format_func=lambda n: f"{int(n)} seconds")
    st.caption(f"Destination: {PUBLIC_HOSTS[friendly]}:443 (HTTPS only). Targets are restricted to five known public domains.")

    if "history" not in st.session_state:
        st.session_state.history = []
    run, clear = st.columns([1, 1])
    with run:
        run_check = st.button("▶ Run HTTPS diagnostics", type="primary", use_container_width=True)
    with clear:
        clear_history = st.button("Clear session history", use_container_width=True)
    if clear_history:
        st.session_state.history = []
    if run_check:
        with st.spinner(f"Checking {PUBLIC_HOSTS[friendly]}..."):
            for _ in range(attempts):
                st.session_state.history.append(probe_https(PUBLIC_HOSTS[friendly], timeout))
        st.success(f"Completed {attempts} HTTPS attempt(s).")

    if st.session_state.history:
        data = normalize_observations(pd.DataFrame(st.session_state.history))
        show_analysis(data, "live")
    else:
        st.info("Choose a host and click ‘Run HTTPS diagnostics’ to collect actual measurements.")

with tab_upload:
    st.subheader("Analyze your own network measurements")
    st.write("Upload measurements in NetScope's CSV format. Use the downloadable example as a template.")
    uploaded = st.file_uploader("Upload observations (.csv, maximum 2 MB)", type=["csv"], key="csv_upload")
    if uploaded:
        if uploaded.size > 2_000_000:
            st.error("This file exceeds the 2 MB upload limit.")
        else:
            try:
                data = normalize_observations(pd.read_csv(uploaded))
                st.success(f"Validated {len(data)} observations from {data['host'].nunique()} host(s).")
                show_analysis(data, "uploaded")
            except (ValueError, UnicodeError, pd.errors.ParserError) as exc:
                st.error(f"Could not parse data: {exc}")
    st.code("timestamp,host,success,total_ms,dns_ms,tcp_ms,tls_ms,ttfb_ms,http_status,error", language="text")
    st.caption("Required columns: timestamp, host, success, total_ms. All stage timings are optional.")

with tab_demo:
    st.subheader("Walk through a simulated monitoring session")
    st.info("⚠️ This tab uses SYNTHETIC example observations. These are not real measurements or uptime claims.")
    file = Path(__file__).parent / "sample_data.csv"
    demo_df = normalize_observations(pd.read_csv(file))
    show_analysis(demo_df, "synthetic_demo")

with tab_about:
    st.subheader("What the project measures")
    st.markdown("""
**DNS lookup:** Time to resolve an approved hostname into an IPv4 address.

**TCP connect:** Time to establish a TCP connection to port 443.

**TLS handshake:** Time to establish an encrypted TLS session and validate the certificate.

**HTTPS response time / TTFB:** Time from sending an HTTP `HEAD` request until the first response bytes.

**Total completion time:** Overall elapsed time for the above diagnostic path, including local processing overhead.

**HTTP response rate:** Percentage of requests that return a valid HTTP status line. Any valid 1xx–5xx status is counted as a network-layer response, so this is **not** HTTP 2xx availability.

**Jitter proxy:** Mean absolute difference between consecutive successful HTTPS completion times for the same host. This is **not** RFC 3550 packet jitter.

**Safety:** Only five hard-coded public destinations on HTTPS port 443 are allowed; there is no free-form target, port scan, or internal-network probing.

**Limitations:** HTTPS is not an ICMP ping. HTTPS failures are not ICMP packet loss. Successful TLS/HTTP access does not prove that every page or service works. Measurements depend on the machine running the app and can change over time.
""")
    st.caption("Stack: Python · socket · ssl · pandas · Streamlit. Project code and documented tests are in the GitHub repository.")

st.markdown("<p class='smallprint'>NetScope • Educational networking observability tool • No external analytics or stored user data</p>", unsafe_allow_html=True)
