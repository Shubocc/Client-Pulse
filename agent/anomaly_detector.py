def detect_anomalies(client_profile, today_metrics, yesterday_metrics):
    """
    Returns a list of anomaly dicts. Empty list = normal day, caller should stay silent.
    """
    anomalies = []
    key_metrics = client_profile["key_metrics"]

    for channel, channel_config in key_metrics.items():
        if channel not in today_metrics or channel not in yesterday_metrics:
            continue

        today_channel = today_metrics[channel]
        yesterday_channel = yesterday_metrics[channel]

        for metric_name, config in channel_config.items():
            today_val = today_channel.get(metric_name)
            yesterday_val = yesterday_channel.get(metric_name)

            if today_val is None or yesterday_val is None or yesterday_val == 0:
                continue

            pct_change = ((today_val - yesterday_val) / abs(yesterday_val)) * 100

            # Ranking position is inverted: a higher avg position number means rankings got worse.
            # All other metrics treat an increase as an improvement or neutral.
            is_inverted = (metric_name == "keyword_rankings_avg")

            threshold_breached = False
            anomaly_type = None

            # Absolute threshold checks fire first — they represent hard lines from the client contract
            if "alert_if_above" in config and today_val > config["alert_if_above"]:
                threshold_breached = True
                anomaly_type = "problem"
            elif "alert_if_below" in config and today_val < config["alert_if_below"]:
                threshold_breached = True
                anomaly_type = "problem"

            # Percentage checks only run if no threshold already fired
            if anomaly_type is None and "alert_on_drop_pct" in config:
                drop_threshold = config["alert_on_drop_pct"]
                triggered = pct_change >= drop_threshold if is_inverted else pct_change <= -drop_threshold
                if triggered:
                    anomaly_type = "problem"

            if anomaly_type is None and "alert_on_spike_pct" in config:
                spike_threshold = config["alert_on_spike_pct"]
                triggered = pct_change <= -spike_threshold if is_inverted else pct_change >= spike_threshold
                if triggered:
                    anomaly_type = "win"

            if anomaly_type is None:
                continue

            # High severity requires both a threshold breach and a large percentage swing.
            # A threshold breach alone on a 3% move is a warning; threshold + 36% swing is urgent.
            severity = "high" if (threshold_breached and abs(pct_change) >= 20) else "medium"

            anomalies.append({
                "metric": metric_name,
                "channel": channel,
                "type": anomaly_type,
                "today_value": today_val,
                "yesterday_value": yesterday_val,
                "pct_change": round(pct_change, 1),
                "threshold_breached": threshold_breached,
                "severity": severity,
            })

    return anomalies
