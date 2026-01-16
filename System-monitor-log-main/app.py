# app.py
import os
from flask import Flask, render_template, request, flash, jsonify, session, redirect, url_for, make_response
from functools import wraps
from parser import parse_auth_log
from database import init_db, save_suspicious, alert_exists, mark_alert_sent
from email_utils import send_email_alert
from fpdf import FPDF
import random
import datetime

app = Flask(__name__)
# Secure secret key
app.secret_key = os.environ.get("FLASK_SECRET", "super-secret-key-change-this")

# detection threshold and config
THRESHOLD = int(os.environ.get("ALERT_THRESHOLD", 3))
ALERT_TO = os.environ.get("ALERT_TO", "")
ENABLE_EMAIL = os.environ.get("ENABLE_EMAIL", "0")

# --- Login Decorator ---
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")
        # Simple hardcoded credentials for demo
        if username == "Jerry" and password == "Jerry@#":
            session["user"] = username
            flash("Login successful! Welcome back, Jerry.", "success")
            return redirect(url_for("dashboard"))
        else:
            flash("Invalid credentials.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.pop("user", None)
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))

def process_log_data():
    """
    Parses logs, saves to DB, checks for alerts, and returns results.
    """
    global THRESHOLD, ALERT_TO, ENABLE_EMAIL
    
    # parse logs (by default sample_auth.log or auth_copy.log)
    log_file = os.environ.get("LOG_FILE", "sample_auth.log")
    results = parse_auth_log(log_file=log_file)
    init_db()

    alerts_sent = []
    for rec in results:
        ip = rec["ip"]
        count = rec["count"]
        first_seen = rec["first_seen"]
        last_seen = rec["last_seen"]
        examples = rec["examples"]

        # Save every suspicious summary to DB
        save_suspicious(ip, count, first_seen, last_seen, examples)

        # If over threshold and not yet alerted, send alert
        if count >= THRESHOLD and not alert_exists(ip):
            # prepare alert content
            subject = f"[ALERT] Suspicious IP detected: {ip} ({count} failed attempts)"
            body = (
                f"IP: {ip}\n"
                f"Failed attempts: {count}\n"
                f"First seen: {first_seen}\n"
                f"Last seen: {last_seen}\n\n"
                f"Examples:\n" + "\n".join(examples)
            )
            # Only send if ALERT_TO is configured
            if ALERT_TO and ENABLE_EMAIL == "1":
                try:
                    send_email_alert(subject, body, to_email=ALERT_TO)
                    mark_alert_sent(ip)
                    alerts_sent.append(ip)
                except Exception as e:
                    app.logger.error(f"Failed to send alert email: {e}")
            else:
                mark_alert_sent(ip)
                
    return results, alerts_sent

@app.route("/")
@login_required
def dashboard():
    results, alerts_sent, map_data = process_log_data_with_country()
    return render_template("dashboard.html", logs=results, alerts_sent=alerts_sent, map_data=map_data)

@app.route("/about")
@login_required
def about():
    return render_template("about.html")

@app.route("/settings", methods=["GET", "POST"])
@login_required
def settings():
    global THRESHOLD, ALERT_TO, ENABLE_EMAIL
    
    if request.method == "POST":
        try:
            THRESHOLD = int(request.form.get("threshold", 3))
            ALERT_TO = request.form.get("alert_email", "")
            # checkbox returns 'on' if checked, else None. We want '1' or '0'
            ENABLE_EMAIL = "1" if request.form.get("enable_email") else "0"
            
            flash("Settings updated successfully.", "success")
        except ValueError:
            flash("Invalid input for threshold.", "danger")
            
    return render_template("settings.html", 
                           threshold=THRESHOLD, 
                           alert_email=ALERT_TO, 
                           enable_email=ENABLE_EMAIL)

@app.route("/export_csv")
@login_required
def export_csv():
    import csv
    from io import StringIO
    
    results, _ = process_log_data()
    
    # Create CSV in memory
    si = StringIO()
    cw = csv.writer(si)
    cw.writerow(["IP Address", "Country", "Failed Attempts", "First Seen", "Last Seen", "Status"])
    
    for log in results:
        status = "Critical" if log["count"] > 5 else "Suspicious" if log["count"] > 2 else "Monitored"
        cw.writerow([log["ip"], log.get("country_flag", ""), log["count"], log["first_seen"], log["last_seen"], status])
        
    output = make_response(si.getvalue())
    output.headers["Content-Disposition"] = "attachment; filename=security_report.csv"
    output.headers["Content-type"] = "text/csv"
    return output

@app.route("/export_pdf")
@login_required
def export_pdf():
    results, _, _ = process_log_data_with_country()
    
    class PDF(FPDF):
        def header(self):
            self.set_font('Arial', 'B', 15)
            self.cell(0, 10, 'Security Incident Report', 0, 1, 'C')
            self.ln(5)

        def footer(self):
            self.set_y(-15)
            self.set_font('Arial', 'I', 8)
            self.cell(0, 10, 'Page ' + str(self.page_no()), 0, 0, 'C')

    pdf = PDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    current_user = session.get("user", "System")
    pdf.cell(200, 10, txt="System Monitor Log Analysis", ln=1, align='L')
    pdf.cell(200, 10, txt=f"Generated by: {current_user}", ln=1, align='L')
    pdf.ln(10)
    
    # Table Header
    pdf.set_font("Arial", 'B', 10)
    pdf.cell(40, 10, "IP Address", 1)
    pdf.cell(30, 10, "Location", 1)
    pdf.cell(30, 10, "Attempts", 1)
    pdf.cell(50, 10, "Status", 1)
    pdf.ln()
    
    # Table Rows
    pdf.set_font("Arial", '', 10)
    for log in results:
        status = "Critical" if log["count"] > 5 else "Suspicious" if log["count"] > 2 else "Monitored"
        
        pdf.cell(40, 10, log["ip"], 1)
        country_code = log.get("country_flag", "").split(" ")[-1] if " " in log.get("country_flag", "") else "US"
        pdf.cell(30, 10, country_code, 1)
        pdf.cell(30, 10, str(log["count"]), 1)
        pdf.cell(50, 10, status, 1)
        pdf.ln()

    response = make_response(pdf.output(dest='S').encode('latin-1'))
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=executive_report.pdf'
    return response

# --- Simulation & Utils ---

# Simple caching for IP countries to avoid spamming APIs
IP_COUNTRY_CACHE = {
    "192.168.1.101": "🇺🇸 US",
    "192.168.1.102": "🇨🇳 CN",
    "10.0.0.5": "🇷🇺 RU",
    "172.16.0.1": "🇩🇪 DE",
    "45.33.22.11": "🇮🇷 IR"
}

def get_country_code(ip):
    """
    Returns a cleaner 2-letter code for the map (e.g., 'US', 'CN')
    """
    flag_str = get_country_flag(ip)
    # Extracts the last part "US" from "🇺🇸 US"
    return flag_str.split(" ")[-1] if " " in flag_str else "US"

def get_country_flag(ip):
    """
    Returns a flag emoji for the IP.
    Uses a cache/mock for demo purposes.
    """
    if ip in IP_COUNTRY_CACHE:
        return IP_COUNTRY_CACHE[ip]
    
    countries = ["🇺🇸 US", "🇨🇳 CN", "🇷🇺 RU", "🇩🇪 DE", "🇫🇷 FR", "🇧🇷 BR", "🇮🇳 IN", "🇮🇷 IR", "🇰🇵 KP"]
    flag = random.choice(countries)
    IP_COUNTRY_CACHE[ip] = flag
    return flag

@app.route("/simulate", methods=["POST"])
@login_required
def simulate():
    action = request.form.get("action")
    log_file = os.environ.get("LOG_FILE", "sample_auth.log")
    
    ip_pool = ["192.168.1.200", "10.0.0.99", "172.16.55.5", "45.33.22.11", "203.0.113.5"]
    target_ip = random.choice(ip_pool)
    
    timestamp = datetime.datetime.now().strftime("%b %d %H:%M:%S")
    
    entries = []
    
    if action == "single":
        # Add 1 failure
        line = f"{timestamp} server sshd[12345]: Failed password for invalid user admin from {target_ip} port 22 ssh2"
        entries.append(line)
        flash(f"Simulated single attack from {target_ip}", "warning")
        
    elif action == "brute":
        # Add 10 failures
        flash(f"Simulated BRUTE FORCE attack from {target_ip}", "danger")
        for i in range(10):
            line = f"{timestamp} server sshd[{12345+i}]: Failed password for root from {target_ip} port 22 ssh2"
            entries.append(line)
            
    elif action == "clear":
         # Clear the log file
         with open(log_file, "w") as f:
             f.write("")
         flash("Log file cleared.", "success")
         # Clear cache too so we get new countries next time
         global IP_COUNTRY_CACHE
         IP_COUNTRY_CACHE = {} 
         return redirect(url_for("simulate_page"))

    if entries:
        with open(log_file, "a") as f:
            for e in entries:
                f.write(e + "\n")
                
    return redirect(url_for("simulate_page"))

@app.route("/simulate_page")
@login_required
def simulate_page():
    return render_template("simulate.html")

# Update process_log_data to include country info and map data
def process_log_data_with_country():
    results, alerts = process_log_data()
    map_data = {} # Format: {'US': 5, 'CN': 10}
    
    # Enrich with country
    for r in results:
        r["country_flag"] = get_country_flag(r["ip"])
        code = get_country_code(r["ip"])
        # Aggregate counts for the map
        if code in map_data:
            map_data[code] += r["count"]
        else:
            map_data[code] = r["count"]
            
    return results, alerts, map_data

@app.route("/api/data")
@login_required
def get_data():
    results, alerts_sent, map_data = process_log_data_with_country()
    return jsonify({
        "logs": results,
        "alerts_sent": alerts_sent,
        "map_data": map_data
    })

if __name__ == "__main__":
    app.run(debug=True)
