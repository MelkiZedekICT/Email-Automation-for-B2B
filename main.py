"""
Export Automation System (API 3)

This module provides the Flask web application interface for the
B2B buyer discovery and automated outreach pipeline.
"""

import os
import csv
import io
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    Response,
    jsonify,
)

import config
from logging_module.activity_logger import (
    read_buyers,
    append_buyers,
    buyer_count,
    read_sent_log,
    read_business_emails,
    read_individual_emails,
    write_classified_emails,
    load_settings,
    save_settings,
)
from validation.email_validator import is_valid_email, validate_list
from extraction.data_extractor import normalize_bulk
from classification.ai_classifier import classify_emails, split_classified
from outreach.gmail_sender import send_campaign
from reports.report_generator import generate_summary, export_csv

# Flask Application Setup

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Ensure data directory exists
os.makedirs(config.DATA_DIR, exist_ok=True)
os.makedirs(config.ASSETS_DIR, exist_ok=True)


# Application Routes


@app.route("/")
def dashboard():
    """Render the main dashboard with top-level statistics."""
    buyers = read_buyers()
    sent_log = read_sent_log()
    business = read_business_emails()
    individual = read_individual_emails()

    stats = {
        "total_buyers": len(buyers),
        "total_sent": len(sent_log),
        "total_success": sum(1 for r in sent_log if r.get("status") == "sent"),
        "total_failed": sum(1 for r in sent_log if r.get("status") == "failed"),
        "business_count": len(business),
        "individual_count": len(individual),
    }
    stats["success_rate"] = (
        round((stats["total_success"] / stats["total_sent"]) * 100, 1)
        if stats["total_sent"] > 0
        else 0.0
    )

    # Recent 10 buyers
    recent_buyers = buyers[-10:][::-1]

    return render_template(
        "dashboard.html", stats=stats, recent_buyers=recent_buyers
    )


@app.route("/upload", methods=["GET", "POST"])
def upload():
    """Upload a CSV of leads or view current database."""
    message = None
    error = None

    if request.method == "POST":
        file = request.files.get("csv_file")
        if not file or not file.filename.endswith(".csv"):
            error = "Please upload a valid CSV file."
        else:
            try:
                stream = io.StringIO(file.stream.read().decode("utf-8"))
                reader = csv.DictReader(stream)
                raw_records = []
                for row in reader:
                    raw_records.append({
                        "name": row.get("buyer_name", row.get("name", "")),
                        "company": row.get("company_name", row.get("company", "")),
                        "email": row.get("email", ""),
                        "website": row.get("website", ""),
                        "country": row.get("country", ""),
                    })

                normalized = normalize_bulk(raw_records, "CSV Upload")

                # Validate emails
                valid_records = [
                    r for r in normalized if is_valid_email(r["email"])
                ]
                written = append_buyers(valid_records)
                message = (
                    f"Successfully imported {written} new buyer records "
                    f"({len(normalized) - len(valid_records)} invalid emails filtered)."
                )
            except Exception as e:
                error = f"Error processing CSV: {str(e)}"

    buyers = read_buyers()
    return render_template(
        "upload.html",
        buyers=buyers,
        total=len(buyers),
        message=message,
        error=error,
    )


@app.route("/classify", methods=["GET", "POST"])
def classify():
    """Deduplicate and classify emails using AI."""
    settings = load_settings()
    business = read_business_emails()
    individual = read_individual_emails()
    result = None

    if request.method == "POST":
        buyers = read_buyers()
        emails = list(set(
            b["email"] for b in buyers if b.get("email") and is_valid_email(b["email"])
        ))

        if not emails:
            flash("No valid emails found in the buyer database.", "error")
        else:
            api_key = settings.get("gemini_api_key", "") or config.GEMINI_API_KEY
            classification = classify_emails(emails, api_key)
            biz, ind = split_classified(classification)
            write_classified_emails(biz, ind)
            result = {
                "total": len(emails),
                "business": len(biz),
                "individual": len(ind),
            }
            business = biz
            individual = ind
            flash(
                f"Classified {len(emails)} emails: {len(biz)} business, {len(ind)} individual.",
                "success",
            )

    return render_template(
        "classify.html",
        business=business,
        individual=individual,
        result=result,
    )


@app.route("/send", methods=["GET", "POST"])
def send():
    """Compose and launch an email campaign."""
    settings = load_settings()
    business = read_business_emails()
    individual = read_individual_emails()
    report = None

    if request.method == "POST":
        subject = request.form.get("subject", "").strip()
        body = request.form.get("body", "").strip()
        audience = request.form.get("audience", "all")

        if not subject or not body:
            flash("Subject and body are required.", "error")
        else:
            # Select recipients
            if audience == "business":
                recipients = business
            elif audience == "individual":
                recipients = individual
            else:
                recipients = list(set(business + individual))

            if not recipients:
                flash("No recipients available. Run classification first.", "error")
            else:
                email = settings.get("gmail_email") or config.GMAIL_EMAIL
                password = settings.get("gmail_app_password") or config.GMAIL_APP_PASSWORD

                if not email or not password:
                    flash("Gmail credentials not configured. Go to Settings.", "error")
                else:
                    attachment_path = os.path.join(
                        os.path.dirname(__file__),
                        config.PRESENTATION_PATH,
                    )
                    if not os.path.exists(attachment_path):
                        attachment_path = ""

                    report = send_campaign(
                        sender_email=email,
                        app_password=password,
                        recipients=recipients,
                        subject=subject,
                        body=body,
                        attachment_path=attachment_path,
                        delay=settings.get("send_delay", 3),
                    )

                    flash(
                        f"Campaign complete — {report['success_count']} sent, "
                        f"{report['failed_count']} failed, "
                        f"{report['skipped_duplicates']} duplicates skipped.",
                        "success",
                    )

    return render_template(
        "send.html",
        settings=settings,
        business_count=len(business),
        individual_count=len(individual),
        report=report,
    )


@app.route("/report")
def report():
    """View campaign reports and analytics."""
    summary = generate_summary()
    return render_template("report.html", summary=summary)


@app.route("/settings", methods=["GET", "POST"])
def settings():
    """Configure app settings — Gmail, AI, defaults."""
    current = load_settings()

    if request.method == "POST":
        current["gmail_email"] = request.form.get("gmail_email", "").strip()
        current["gmail_app_password"] = request.form.get("gmail_app_password", "").strip()
        current["gemini_api_key"] = request.form.get("gemini_api_key", "").strip()
        current["default_subject"] = request.form.get("default_subject", "").strip()
        current["default_body"] = request.form.get("default_body", "").strip()
        current["send_delay"] = int(request.form.get("send_delay", 3))
        current["daily_limit"] = int(request.form.get("daily_limit", 100))
        save_settings(current)
        flash("Settings saved successfully.", "success")
        return redirect(url_for("settings"))

    return render_template("settings.html", settings=current)


@app.route("/download-report")
def download_report():
    """Stream the sent log as a downloadable CSV."""
    csv_data = export_csv()
    return Response(
        csv_data,
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=campaign_report.csv"},
    )


# Entry Point

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=int(os.getenv("PORT", 5000)))
