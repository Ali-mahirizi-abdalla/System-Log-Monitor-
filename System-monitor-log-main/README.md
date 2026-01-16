# System Log Monitor – Simple Intrusion Detection Tool

## Project Overview
The **System Log Monitor** is a security tool designed to automate the detection of suspicious login attempts by reading system logs (e.g., `/var/log/auth.log` or `sample_auth.log`). It flags instances of repeated failed login attempts, helping system administrators identify potential brute-force attacks or unauthorized access.

## Features
- **Log Parsing**: Automatically parses authentication logs to identify failed login attempts.
- **Intrusion Detection**: Flags IP addresses with multiple failed attempts (configurable threshold).
- **Dashboard**: A web-based interface (Flask + Bootstrap 5) to visualize suspicious activities.
- **Alerting**: (Optional) Sends email notifications when a high-severity threat is detected.
- **History**: Stores detection history in a local SQLite database (`logs.db`).

## Setup & Installation

### Prerequisites
- Python 3.8+
- Flask

### Installation
1.  **Clone or Download** the repository.
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run the Application**:
    ```bash
    python app.py
    ```
4.  **Access the Dashboard**:
    Open your browser and navigate to `http://127.0.0.1:5000`.

## Configuration
You can configure the application using environment variables or by editing default values in `app.py`:
- `LOG_FILE`: Path to the log file (default: `sample_auth.log`).
- `ALERT_THRESHOLD`: Number of failed attempts to trigger an alert (default: `3`).
- `ALERT_TO`: Email address to receive alerts (requires email configuration).

## Project Team
- **Jerry Ouma** - Team Leader & Security Engineer
- **Immaculate Mueni** - Assistant Leader & Documentation
- **Lee Bii** - Backend Developer
- **Maxwel Onyango** - Frontend Developer
- **James Muiruri** - Database Administrator
- **John Maghanga** - System Analyst & QA
- **Andrew Ndolo** - DevOps
- **John Ndichu** - UI/UX Designer

## License
MIT License
