"""Input validation and transparent, descriptive reliability metrics."""
from __future__ import annotations

import pandas as pd

REQUIRED_COLUMNS = {"timestamp", "host", "success", "total_ms"}
TIME_COLUMNS = ["dns_ms", "tcp_ms", "tls_ms", "ttfb_ms", "total_ms"]
OPTIONAL_COLUMNS = ["http_status", "error", "source"]


def normalize_observations(raw: pd.DataFrame) -> pd.DataFrame:
    """Normalize observed or uploaded data with predictable types.

    Rejects malformed success flags and negative/missing duration values.
    Designed for small user-uploaded CSVs; no scripts are executed.
    """
    if raw.empty:
        raise ValueError("The CSV contains no rows")
    if len(raw) > 10_000:
        raise ValueError("Maximum 10,000 observations per CSV")
    missing = REQUIRED_COLUMNS - set(raw.columns)
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(sorted(missing)))

    df = raw.copy()
    success = df["success"].astype(str).str.strip().str.lower()
    if not success.isin(["true", "false", "1", "0"]).all():
        raise ValueError("success must contain true/false or 1/0")
    df["success"] = success.isin(["true", "1"])

    df["timestamp"] = pd.to_datetime(df["timestamp"], utc=True, errors="coerce")
    if df["timestamp"].isna().any():
        raise ValueError("Invalid timestamp; use ISO 8601 or a parseable date/time")

    df["host"] = df["host"].fillna("").astype(str).str.strip()
    if (df["host"] == "").any():
        raise ValueError("host cannot be empty")
    for col in TIME_COLUMNS:
        if col not in df:
            df[col] = float("nan")
        df[col] = pd.to_numeric(df[col], errors="coerce")
        if (df[col].dropna() < 0).any():
            raise ValueError(f"{col} cannot contain negative times")
    if df["total_ms"].isna().any():
        raise ValueError("total_ms must be a nonnegative number on every row")

    for col in OPTIONAL_COLUMNS:
        if col not in df:
            df[col] = "" if col != "http_status" else float("nan")
    df["http_status"] = pd.to_numeric(df["http_status"], errors="coerce")
    df["error"] = df["error"].fillna("").astype(str)
    df["source"] = df["source"].fillna("uploaded_csv").astype(str)
    return df.sort_values(["host", "timestamp"]).reset_index(drop=True)


def summary_metrics(df: pd.DataFrame) -> dict[str, float | int | None]:
    total = len(df)
    successful = df.loc[df["success"]].sort_values(["host", "timestamp"])
    # Jitter here means mean absolute change of *application-level request*
    # completion times, calculated only between consecutive successes per host.
    changes: list[float] = []
    for _, sub in successful.groupby("host"):
        values = sub["total_ms"].tolist()
        changes.extend(abs(b - a) for a, b in zip(values, values[1:]))
    return {
        "probes": total,
        "successes": len(successful),
        "availability_pct": round(100 * len(successful) / total, 1) if total else None,
        "avg_duration_ms": round(float(successful["total_ms"].mean()), 1) if len(successful) else None,
        "jitter_ms": round(sum(changes) / len(changes), 1) if changes else None,
        "avg_dns_ms": round(float(successful["dns_ms"].mean()), 1) if successful["dns_ms"].notna().any() else None,
    }


def host_summary(df: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for host, subset in df.groupby("host", sort=True):
        metrics = summary_metrics(subset)
        rows.append({
            "Host": host,
            "Checks": metrics["probes"],
            "HTTPS success (%)": metrics["availability_pct"],
            "Avg response (ms)": metrics["avg_duration_ms"],
            "Jitter proxy (ms)": metrics["jitter_ms"],
        })
    return pd.DataFrame(rows)
