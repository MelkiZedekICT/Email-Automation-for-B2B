"""
Report Generator — builds run summary reports.

Computes campaign statistics from the sent log and produces
both in-memory summaries and downloadable CSV exports.
"""

import csv
import io
from datetime import datetime, timezone

from logging_module.activity_logger import read_sent_log, read_buyers


def generate_summary() -> dict:
    """
    Build a complete summary of all outreach activity.

    Returns:
        {
            total_buyers, total_sent, total_success, total_failed,
            success_rate, recent_campaigns: [...],
            top_sources: {source: count, ...}
        }
    """
    buyers = read_buyers()
    sent_log = read_sent_log()

    total_sent = len(sent_log)
    total_success = sum(1 for r in sent_log if r.get("status") == "sent")
    total_failed = sum(1 for r in sent_log if r.get("status") == "failed")
    success_rate = (
        round((total_success / total_sent) * 100, 1)
        if total_sent > 0
        else 0.0
    )

    # Group by campaign subject
    campaigns = {}
    for row in sent_log:
        subj = row.get("campaign_subject", "Unknown")
        if subj not in campaigns:
            campaigns[subj] = {"subject": subj, "sent": 0, "failed": 0, "total": 0}
        campaigns[subj]["total"] += 1
        if row.get("status") == "sent":
            campaigns[subj]["sent"] += 1
        else:
            campaigns[subj]["failed"] += 1

    # Count buyers per source
    source_counts = {}
    for b in buyers:
        src = b.get("source_platform", "Unknown")
        source_counts[src] = source_counts.get(src, 0) + 1

    return {
        "total_buyers": len(buyers),
        "total_sent": total_sent,
        "total_success": total_success,
        "total_failed": total_failed,
        "success_rate": success_rate,
        "recent_campaigns": list(campaigns.values()),
        "top_sources": source_counts,
    }


def export_csv() -> str:
    """Generate a CSV string of the full sent log for download."""
    sent_log = read_sent_log()
    output = io.StringIO()
    if sent_log:
        writer = csv.DictWriter(output, fieldnames=sent_log[0].keys())
        writer.writeheader()
        writer.writerows(sent_log)
    return output.getvalue()
