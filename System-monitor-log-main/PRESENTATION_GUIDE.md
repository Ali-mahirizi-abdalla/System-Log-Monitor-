# 🛡️ System Log Monitor - Presentation & Technical Guide

This guide is designed to help you demonstrate your **System Log Monitor** project effectively and explain its technical inner workings confidently.

---

## 🎤 Part 1: How to Present (The Demo Script)

**The Goal**: Tell a story. Don't just show code. Show a *scenario* where you catch a hacker in real-time.

### Step 1: The Secure Entry (0:00 - 0:30)
*   **Action**: Open `http://127.0.0.1:5000/`. You will be hit with the Login Page.
*   **Say**: "Security starts at the door. My application is protected by a session-based authentication system. I'll log in with my admin credentials."
*   **Do**: Log in with `Jerry` / `Jerry@#`.

### Step 2: The "War Room" Dashboard (0:30 - 1:00)
*   **Action**: Land on the Dashboard. Point to the **Live Threat Map** and **Analytics Chart**.
*   **Say**: "This is the Command Center. Traditionally, sysadmins have to read thousands of lines of boring text logs. My system visualizes that data instantly. On the right, we have a Live Threat Map showing attack origins. On the left, analytics of attack intensity."

### Step 3: The Attack Simulation (The "Wow" Moment) (1:00 - 2:00)
*   **Action**: Click the **💥 Simulator** link in the navbar.
*   **Say**: "Now, let's simulate a live cyber-attack to see the system react in real-time. I've built a simulation engine that injects realistic brute-force patterns into the system logs."
*   **Do**: Click **"Simulate Brute Force Attack"**.
*   **Say**: "I've just simulated a botnet trying to crack a password 10 times in under a second."

### Step 4: The Detection & Response (2:00 - 3:00)
*   **Action**: Go back to the **Dashboard**.
*   **Observation**: You will see a big **RED** bar in the chart and a new entry in the table marked **CRITICAL**.
*   **Say**: "The system immediately parsed the new logs, detected the pattern, and flagged the IP as Critical. Use the arrow to expand the details—you can see the exact timestamps and the username 'root' they tried to guess."

### Step 5: The Executive Summary (3:00 - End)
*   **Action**: Click **"Export Report" (PDF)**.
*   **Say**: "Finally, for management/compliance, we can generate an instant Executive PDF Report summarizing all incident data."
*   **Action**: Open the PDF and scroll through it.
*   **Bonus**: Toggle **Dark Mode** at the end for a "Cybersecurity" aesthetic finish.

---

## ⚙️ Part 2: How It Works (Technical Explanation)

Use this section to answer technical questions from your professor or interviewer.

### 1. The Core: Log Parsing (`parser.py`)
*   **How it works**: The system monitors a Linux authentication log (`auth.log`).
*   **The Magic**: It uses **Regular Expressions (Regex)** to hunt for specific patterns:
    *   `Failed password for...`
    *   `Invalid user...`
*   **Logic**: It extracts the **IP Address**, **Timestamp**, and **User Account** from every raw text line.

### 2. The Brain: Detection Engine (`app.py`)
*   It doesn't just read; it counts.
*   It aggregates failures by IP address.
*   **Threshold Logic**:
    *   **> 2 failures**: flagged as "Suspicious" (Yellow).
    *   **> 5 failures**: flagged as "Critical" (Red).

### 3. The Data Layer: SQLite Database (`database.py`)
*   Instead of keeping everything in memory (RAM), suspicious IPs are saved to a lightweight **SQLite database**.
*   **Why?**: This ensures that even if you restart the server, your "Blacklist" of bad IPs is remembered.

### 4. The Visualization: Frontend (`dashboard.html`)
*   **Framework**: Built with **Flask (Python)** and **Bootstrap 5**.
*   **Charts**: Uses **Chart.js** for the bar graphs and **jsVectorMap** for the world map.
*   **Real-time Updates**: The dashboard uses JavaScript `fetch()` to poll the API every 5 seconds, so the page updates automatically without refreshing.

### 5. Geolocation Logic
*   The system maps IP addresses to Countries (e.g., `CN` for China, `US` for USA).
*   *Note for demo*: Since we are running offline/locally, I built a smart "mocker" that assigns realistic countries to test IPs so the map looks active and beautiful during the presentation.
