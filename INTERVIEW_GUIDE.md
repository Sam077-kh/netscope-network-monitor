# NetScope — Project Explanation & Interview Guide

## 30-second explanation

"I developed NetScope as an independent networking mini-project in Python. It tests an approved public website by measuring DNS resolution, TCP connection establishment, TLS handshake, and HTTPS response timing. I built a Streamlit dashboard to view per-host performance, a success-rate metric, a jitter proxy, and historical charts. The project supports CSV import/export and has unit tests covering analytics and probe input validation."

## Concepts to understand before checking 'Working knowledge: Yes'

**What is DNS?** DNS maps a domain name such as `github.com` to an IP address. This project measures the time taken by Python's resolver to return an IPv4 address.

**TCP versus UDP?** TCP establishes a connection and provides reliable in-order byte delivery; UDP is connectionless and does not offer those guarantees by itself. This project creates a TCP connection to destination port 443.

**What is TLS?** TLS encrypts application communication and authenticates the server certificate. This project uses Python's `ssl` module and validates certificates.

**What is HTTPS?** HTTP transported over TLS. This project sends an HTTP `HEAD /` request and reads the server's status line. Responses such as 301 or 404 still demonstrate that a server responded at the HTTP layer.

**What is latency?** Time elapsed for an operation. Our `total_ms` is the duration of an HTTPS check, not the same as round-trip ICMP ping latency.

**What is jitter?** Variation in delay. NetScope computes the mean absolute difference between consecutive *successful HTTPS request durations* for the same host. This is a **jitter proxy**, not an RFC packet-jitter measurement.

**How is availability calculated?** Valid HTTP responses divided by all HTTPS checks. HTTP 5xx codes are still considered responses; success here is not the same as an application being healthy.

**Why not accept any IP address and port?** A public scanner could be used against private or unrelated networks. NetScope restricts destinations to five hardcoded public names and port 443.

**Why could a deployment show errors while your Mac works?** The hosting server has a different network path, DNS service, certificate store, and outbound firewall rules. Results are measured from wherever the app is running.

## How to demonstrate

1. Show the **Demo dataset** tab and explain that the observations are synthetic.
2. Run 3 **Live diagnostics** for `github.com` or `www.python.org` and show the DNS/TCP/TLS measurements.
3. Explain a successful HTTP status response does not guarantee HTTP 2xx.
4. Click **Download observations as CSV**, then re-upload it in **Analyze your CSV**.
5. Open `tests/test_analytics.py` and show the assertions; run `python3 -m unittest discover -s tests -v`.

## Honest resume bullet

"Built NetScope, an independent Python/Streamlit networking dashboard with DNS, TCP, TLS, and HTTPS diagnostics, interactive reliability metrics, CSV import/export, and automated tests."

Do not claim a third-party certificate, continuous cloud monitoring, full packet capture, or packet-loss measurement. This project does not do those things.
