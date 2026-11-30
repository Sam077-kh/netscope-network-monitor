# 🌐 NetScope — HTTPS Network Reliability Dashboard

**Independent networking portfolio project** built using Python sockets, TLS, Streamlit and pandas. It collects and visualizes real DNS, TCP, TLS, and HTTPS timings for a small list of approved public websites, and lets you analyze your own CSV measurements.

> ⚠️ The included `sample_data.csv` is **synthetic** example data, not a record of actual websites' uptime. Live checks execute from the machine running the app (Streamlit Community Cloud if hosted).

## Features

- 🔴 **Real HTTPS probes**: DNS lookup, TCP port 443 connection, TLS handshake, HTTPS HEAD response time/status.
- 📊 **Performance dashboard**: success rate, mean request duration, jitter proxy, time-series plots, and per-host comparisons.
- 📁 **CSV analysis and export**: validate and visualize measurements, or download your own live results.
- 🧪 **Explicit demo mode**: explore sample results without requiring outbound access.
- 🔒 **Responsible design**: fixed allowlist of five public hosts; no arbitrary-host input or port scanning.
- ✅ **Automated unit tests**: metrics, validation, HTTP status parsing, and allowlist protections.

## Architecture

```text
Streamlit UI (app.py)
  |-- Live diagnostic button -> probe.py -> DNS -> TCP:443 -> TLS -> HTTP HEAD
  |                                            |
  |                                        observations
  |                                            v
  |-- CSV upload / synthetic sample --> analytics.py --> metrics + charts + export
```

The app issues sequential HTTPS requests only after a user clicks the Run button. Results persist in the current browser session only and are not stored in a database.

## Run on macOS

Open **Terminal**, unzip the project, and move into the unzipped folder:

```bash
cd ~/Downloads/netscope-network-monitor
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements.txt
python3 -m streamlit run app.py
```

If your extracted directory has a different name/location, adjust the `cd` path. Open the local address shown in Terminal (typically `http://localhost:8501`). Stop with `Ctrl+C`.

To run the tests from the repository root:

```bash
python3 -m unittest discover -s tests -v
```

## GitHub upload (without Git commands)

1. Open https://github.com/new
2. Repository name: `netscope-network-monitor`.
3. Select **Public** and **Create repository**.
4. Click **uploading an existing file** (or **Add file → Upload files**).
5. **Upload the extracted project files and folders** — `app.py`, `analytics.py`, `probe.py`, `sample_data.csv`, `README.md`, `requirements.txt`, `tests/` and `.streamlit/`. **Do not upload the ZIP itself**. On macOS, hidden `.streamlit` folders may be hidden in Finder; press `Cmd+Shift+.` to show them.
6. Click **Commit changes**.

Your repository link will be `https://github.com/YOUR_USERNAME/netscope-network-monitor`.

## Deploy a public demo

1. Visit https://share.streamlit.io and sign in with GitHub.
2. Click **Create app** (or your workspace's deploy control), then choose the existing GitHub repository.
3. Repository: `YOUR_USERNAME/netscope-network-monitor`, branch: `main`, main file path: **`app.py`**.
4. Pick an available subdomain and click **Deploy**.
5. Open the URL ending in `.streamlit.app` and confirm the **Demo dataset** tab works.
6. Try **Live diagnostics**. Note that cloud network restrictions may cause legitimate check failures; the demo tab should still work.

## Data schema

Required columns: `timestamp`, `host`, `success`, `total_ms`.

Optional: `dns_ms`, `tcp_ms`, `tls_ms`, `ttfb_ms`, `http_status`, `error`, `source`.

- `timestamp`: timestamp parseable by pandas (ISO 8601 recommended).
- `success`: `true`/`false` or `1`/`0`, based on receiving a valid HTTP status line, **not** whether status is 2xx.
- Duration fields: milliseconds, nonnegative; `total_ms` is required, including for failed checks.
- `source`: `live_https`, `synthetic_demo`, or an uploaded source label.

## Networking concepts demonstrated

| Layer / action | What happens | Metric |
|---|---|---|
| DNS | Resolve hostname to IPv4 address | `dns_ms` |
| TCP | Establish a TCP connection to port 443 | `tcp_ms` |
| TLS | Negotiate encrypted TLS channel and verify certificate | `tls_ms` |
| HTTP | Send HEAD request; read initial response | `ttfb_ms`, `http_status` |
| End-to-end | Time entire check | `total_ms` |

**Important limitations:** This is HTTPS timing, not ICMP ping or bandwidth testing. "HTTP response rate" is not HTTP 2xx availability. The project's "jitter proxy" compares changes between successful HTTP request times; it is not packet-level jitter. DNS timings may be affected by the resolver cache, geographic location, and network configuration. Python SSL certificate verification uses the runtime's trust store. All results depend on the server from which the probe runs.

## Testing and ethical use

Run unit tests as above. This app deliberately does not accept private addresses, custom URLs, or arbitrary ports to avoid turning a publicly hosted demo into a general-purpose scanning proxy.

## Portfolio description (edit to match what you actually tested)

> Developed NetScope, a Python-based network reliability dashboard that measures DNS resolution, TCP connection setup, TLS handshake, and HTTPS response timings for approved public websites. Built interactive performance charts, data validation, CSV import/export, and unit tests using Streamlit and pandas.

**Only claim project completion after running and testing it.** Creating a personal independent project does not constitute a certificate of completion from a third-party organization. You can use your *public GitHub repository link* as project evidence instead.

## License

MIT. See `LICENSE`.
