import os
import re
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from config import LOCAL_LOG_DIR

LOG_PATTERN = re.compile(
    r'(?P<ip>\S+) \S+ \S+ \[(?P<time>.+?)\] '
    r'"(?P<method>\S+) (?P<path>\S+) \S+" '
    r'(?P<status>\d{3}) (?P<size>\d+)'
)

def parse_logs():
    rows = []
    for fname in os.listdir(LOCAL_LOG_DIR):
        if not fname.endswith(".log"):
            continue
        path = os.path.join(LOCAL_LOG_DIR, fname)
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                m = LOG_PATTERN.match(line)
                if not m:
                    continue
                data = m.groupdict()
                status = int(data["status"])
                if status >= 500:
                    dt = datetime.strptime(data["time"].split()[0], "%d/%b/%Y:%H:%M:%S")
                    rows.append({
                        "timestamp": dt,
                        "status": status,
                        "path": data["path"],
                        "ip": data["ip"],
                    })
    df = pd.DataFrame(rows)
    if df.empty:
        print("No 5xx errors found.")
        return df
    os.makedirs("output", exist_ok=True)
    df.to_csv("output/errors.csv", index=False)
    return df

def plot_stats(df: pd.DataFrame):
    df["date"] = df["timestamp"].dt.date
    stats = df.groupby("date")["status"].count()
    plt.figure()
    stats.plot(kind="bar")
    plt.title("Daily 5xx Error Count")
    plt.xlabel("Date")
    plt.ylabel("5xx Errors")
    plt.tight_layout()
    plt.savefig("output/error_stats.png")
    print("Saved error_stats.png")

if __name__ == "__main__":
    df_errors = parse_logs()
    if not df_errors.empty:
        plot_stats(df_errors)
