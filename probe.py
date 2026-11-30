"""Small, bounded HTTPS diagnostic probes for a fixed set of public hosts.

No ICMP packets, port scanning, arbitrary host input, or background monitoring.
"""
from __future__ import annotations

from datetime import datetime, timezone
import socket
import ssl
import time
from typing import Any

# Intentional allowlist: a public deployment must not expose a general scanner.
PUBLIC_HOSTS: dict[str, str] = {
    "Cloudflare": "www.cloudflare.com",
    "Google": "www.google.com",
    "GitHub": "github.com",
    "Wikipedia": "www.wikipedia.org",
    "Python": "www.python.org",
}


def _ms(seconds: float) -> float:
    return round(seconds * 1000, 2)


def parse_http_status(first_line: bytes) -> int | None:
    """Return the integer HTTP status, or None for malformed responses."""
    try:
        parts = first_line.decode("ascii", errors="replace").split()
        if len(parts) < 2 or not parts[0].startswith("HTTP/"):
            return None
        code = int(parts[1])
        return code if 100 <= code <= 599 else None
    except (TypeError, ValueError):
        return None


def probe_https(host: str, timeout: float = 3.0) -> dict[str, Any]:
    """Measure DNS, TCP connection, TLS handshake and HTTPS response time.

    A success means a valid HTTP status line was received, *not* that the HTTP
    response was 2xx. The measurements are not ICMP RTT, ICMP packet loss or
    bandwidth, and the stages are measured from this application's server.
    """
    if host not in PUBLIC_HOSTS.values():
        raise ValueError("Host is not on the approved public-host allowlist")
    if not 0.5 <= timeout <= 8.0:
        raise ValueError("Timeout must be between 0.5 and 8 seconds")

    result: dict[str, Any] = {
        "timestamp": datetime.now(timezone.utc).isoformat(timespec="milliseconds"),
        "host": host,
        "success": False,
        "dns_ms": None,
        "tcp_ms": None,
        "tls_ms": None,
        "ttfb_ms": None,
        "total_ms": None,
        "http_status": None,
        "error": "",
        "source": "live_https",
    }
    started = time.perf_counter()
    try:
        d0 = time.perf_counter()
        addresses = socket.getaddrinfo(host, 443, family=socket.AF_INET, type=socket.SOCK_STREAM)
        result["dns_ms"] = _ms(time.perf_counter() - d0)
        if not addresses:
            raise OSError("No IPv4 addresses returned")
        ip = addresses[0][4][0]

        t0 = time.perf_counter()
        with socket.create_connection((ip, 443), timeout=timeout) as sock:
            result["tcp_ms"] = _ms(time.perf_counter() - t0)
            sock.settimeout(timeout)
            ssl_context = ssl.create_default_context()
            tls_start = time.perf_counter()
            with ssl_context.wrap_socket(sock, server_hostname=host) as secure:
                result["tls_ms"] = _ms(time.perf_counter() - tls_start)
                request = (
                    f"HEAD / HTTP/1.1\r\nHost: {host}\r\n"
                    "User-Agent: NetScope/1.0 (educational-monitor)\r\n"
                    "Connection: close\r\n\r\n"
                )
                http_start = time.perf_counter()
                secure.sendall(request.encode("ascii"))
                first_bytes = secure.recv(4096)
                result["ttfb_ms"] = _ms(time.perf_counter() - http_start)
                status = parse_http_status(first_bytes.split(b"\r\n", 1)[0])
                if status is None:
                    raise ValueError("No valid HTTP status line received")
                result["http_status"] = status
                result["success"] = True
    except (OSError, ssl.SSLError, ValueError) as exc:
        result["error"] = f"{type(exc).__name__}: {str(exc)[:180]}"
    result["total_ms"] = _ms(time.perf_counter() - started)
    return result
