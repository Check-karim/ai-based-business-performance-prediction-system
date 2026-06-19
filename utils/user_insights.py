SERVICE_UNITS = ("Irembo", "E-Government", "Shared ICT")


def validate_service_unit(value):
    unit = (value or "").strip()
    if unit in SERVICE_UNITS:
        return unit, None
    return None, "Please select a valid service unit."


def unit_health(score):
    score = float(score)
    if score >= 70:
        return "Healthy", "health-good"
    if score >= 40:
        return "At Risk", "health-mid"
    return "Critical", "health-low"


def pct_change(current, predicted):
    if current == 0:
        return 0.0
    return round((predicted - current) / current * 100, 1)


def enrich_prediction(row):
    revenue = float(row["revenue"])
    expenses = float(row["expenses"])
    predicted_revenue = float(row["predicted_revenue"])
    predicted_profit = float(row["predicted_profit"])
    current_profit = revenue - expenses
    score = float(row["performance_score"])

    health_label, health_class = unit_health(score)
    row["current_profit"] = current_profit
    row["revenue_change_pct"] = pct_change(revenue, predicted_revenue)
    row["profit_change_pct"] = pct_change(current_profit, predicted_profit)
    row["health_label"] = health_label
    row["health_class"] = health_class
    return row


def score_trend(predictions):
    if len(predictions) < 2:
        return None, "stable"
    latest = float(predictions[0]["performance_score"])
    previous = float(predictions[1]["performance_score"])
    delta = round(latest - previous, 1)
    if delta > 1:
        return delta, "up"
    if delta < -1:
        return delta, "down"
    return delta, "stable"


def build_track_alerts(predictions):
    if not predictions:
        return []

    alerts = []
    latest = predictions[0]
    score = float(latest["performance_score"])
    confidence = float(latest["confidence_score"])
    unit = latest.get("service_unit") or "Service unit"
    trend_delta, trend_dir = score_trend(predictions)

    if score < 40:
        alerts.append(
            {
                "level": "danger",
                "title": "Capacity risk",
                "message": f"{unit} performance score is critical ({score:.0f}/100). Plan staffing or infrastructure support.",
            }
        )
    elif score < 70:
        alerts.append(
            {
                "level": "warning",
                "title": "Service pressure",
                "message": f"{unit} is at risk ({score:.0f}/100). Review workload and outreach efficiency.",
            }
        )

    if confidence < 70:
        alerts.append(
            {
                "level": "warning",
                "title": "Forecast uncertainty",
                "message": f"AI confidence is {confidence:.0f}%. Submit more consistent metrics before major decisions.",
            }
        )

    if trend_dir == "down" and trend_delta is not None:
        alerts.append(
            {
                "level": "warning",
                "title": "Declining trend",
                "message": f"Performance score dropped {abs(trend_delta):.1f} points since your last submission.",
            }
        )
    elif trend_dir == "up" and trend_delta is not None:
        alerts.append(
            {
                "level": "success",
                "title": "Improving trend",
                "message": f"Performance score rose {trend_delta:.1f} points since your last submission.",
            }
        )

    return alerts
