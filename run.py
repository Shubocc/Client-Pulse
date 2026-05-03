import json
import os
import sys

from agent.anomaly_detector import detect_anomalies
from agent.message_generator import generate_alert_message


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))

    client_profile = load_json(os.path.join(base_dir, "data", "client_profile.json"))
    metrics = load_json(os.path.join(base_dir, "data", "metrics.json"))

    today_metrics = metrics["today"]
    yesterday_metrics = metrics["yesterday"]

    anomalies = detect_anomalies(client_profile, today_metrics, yesterday_metrics)

    client_name = client_profile["client_name"]
    today_date = today_metrics["date"]

    if not anomalies:
        print(f"No significant changes detected for {client_name} today. No alert generated.")
        return

    problems = [a for a in anomalies if a["type"] == "problem"]
    wins = [a for a in anomalies if a["type"] == "win"]
    p_label = f"{len(problems)} problem{'s' if len(problems) != 1 else ''}"
    w_label = f"{len(wins)} win{'s' if len(wins) != 1 else ''}"

    divider = "=" * 60
    print(f"\n{divider}")
    print("CLIENT PULSE ALERT")
    print(f"Client:    {client_name}")
    print(f"Date:      {today_date}")
    print(f"Anomalies: {len(anomalies)} ({p_label}, {w_label})")
    print(f"{divider}\n")

    message = generate_alert_message(anomalies, client_profile)

    if message:
        print(message)
    else:
        # LLM call failed — print raw data so the demo still shows something useful
        print("Alert generation failed. Raw anomaly summary:\n")
        for a in anomalies:
            sign = "+" if a["pct_change"] > 0 else ""
            print(
                f"  [{a['type'].upper()}] {a['channel']}.{a['metric']}: "
                f"{a['yesterday_value']} → {a['today_value']} ({sign}{a['pct_change']}%) "
                f"| severity: {a['severity']}"
            )

    print(f"\n{divider}\n")


if __name__ == "__main__":
    main()
