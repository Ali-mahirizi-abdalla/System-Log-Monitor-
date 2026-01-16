# parser.py
import re
from collections import defaultdict
from datetime import datetime

def parse_auth_log(log_file="sample_auth.log"):
    """
    Parse the log file and return:
    [
      {"ip": "1.2.3.4", "count": 3, "examples": [...], "first_seen": ts, "last_seen": ts},
      ...
    ]
    """
    ip_data = defaultdict(lambda: {"count": 0, "examples": [], "first_seen": None, "last_seen": None})

    try:
        with open(log_file, "r") as f:
            for line in f:
                if "Failed password" in line:
                    # find ip
                    ip_match = re.search(r'from (\d+\.\d+\.\d+\.\d+)', line)
                    ip = ip_match.group(1) if ip_match else "Unknown"
                    ts_match = re.search(r'^(\w+\s+\d+\s+\d+:\d+:\d+)', line)  # e.g., "Oct 21 10:15:11"
                    ts_str = ts_match.group(1) if ts_match else None
                    # convert to ISO-ish string for storage (no year -> leave raw)
                    timestamp = ts_str if ts_str else datetime.utcnow().isoformat()

                    ip_record = ip_data[ip]
                    ip_record["count"] += 1
                    if len(ip_record["examples"]) < 5:
                        ip_record["examples"].append(line.strip())

                    if ip_record["first_seen"] is None:
                        ip_record["first_seen"] = timestamp
                    ip_record["last_seen"] = timestamp

    except FileNotFoundError:
        print(f"[!] Log file not found: {log_file}")

    # convert to list
    results = []
    for ip, vals in ip_data.items():
        results.append({
            "ip": ip,
            "count": vals["count"],
            "examples": vals["examples"],
            "first_seen": vals["first_seen"],
            "last_seen": vals["last_seen"]
        })
    return results

if __name__ == "__main__":
    from pprint import pprint
    pprint(parse_auth_log())

