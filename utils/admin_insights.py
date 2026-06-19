from utils.user_insights import unit_health


def activity_level(metrics_count, predictions_count):
    total = int(metrics_count) + int(predictions_count)
    if total == 0:
        return "Inactive", "activity-inactive"
    if total < 3:
        return "Low", "activity-low"
    if total < 8:
        return "Moderate", "activity-mid"
    return "Active", "activity-high"


def enrich_staff_user(user, max_activity):
    user = dict(user)
    metrics_count = int(user.get("metrics_count") or 0)
    predictions_count = int(user.get("predictions_count") or 0)
    activity_total = metrics_count + predictions_count
    avg_score = float(user.get("avg_score") or 0)

    label, activity_class = activity_level(metrics_count, predictions_count)
    health_label, health_class = unit_health(avg_score) if predictions_count else ("—", "")

    user["activity_total"] = activity_total
    user["activity_pct"] = round(activity_total / max(max_activity, 1) * 100)
    user["activity_label"] = label
    user["activity_class"] = activity_class
    user["avg_score"] = round(avg_score, 1) if predictions_count else None
    user["health_label"] = health_label if predictions_count else "No data"
    user["health_class"] = health_class
    return user


def enrich_staff_users(users):
    max_activity = max(
        (int(u.get("metrics_count") or 0) + int(u.get("predictions_count") or 0) for u in users),
        default=1,
    )
    enriched = [enrich_staff_user(u, max_activity) for u in users]
    return sorted(enriched, key=lambda u: u["activity_total"], reverse=True)


def enrich_admin_prediction(row):
    row = dict(row)
    score = float(row["performance_score"])
    health_label, health_class = unit_health(score)
    row["health_label"] = health_label
    row["health_class"] = health_class
    return row


def build_low_performers(users):
    performers = []
    for user in users:
        if user.get("avg_score") is not None and user["avg_score"] < 70:
            performers.append(
                {
                    "name": user["name"],
                    "username": user["username"],
                    "avg_score": user["avg_score"],
                    "predictions_count": user["predictions_count"],
                    "activity_label": user["activity_label"],
                    "health_class": user["health_class"],
                    "health_label": user["health_label"],
                }
            )
    return sorted(performers, key=lambda u: u["avg_score"])


def build_capacity_alerts(stats, service_units, low_performers, recent_predictions):
    alerts = []
    total_users = int(stats.get("total_users") or 0)
    total_metrics = int(stats.get("total_metrics") or 0)
    avg_performance = float(stats.get("avg_performance") or 0)
    inactive_users = int(stats.get("inactive_users") or 0)

    if total_users > 0 and total_metrics == 0:
        alerts.append(
            {
                "level": "warning",
                "title": "No submissions yet",
                "message": "Staff accounts exist but no unit metrics have been submitted. Encourage teams to begin reporting.",
            }
        )

    if inactive_users > 0:
        alerts.append(
            {
                "level": "warning",
                "title": "Inactive staff accounts",
                "message": f"{inactive_users} registered staff member(s) have never submitted metrics.",
            }
        )

    if avg_performance > 0 and avg_performance < 40:
        alerts.append(
            {
                "level": "danger",
                "title": "Organization-wide capacity risk",
                "message": f"Average performance is critical ({avg_performance:.1f}/100). Plan ICT scaling and staffing support.",
            }
        )
    elif avg_performance > 0 and avg_performance < 70:
        alerts.append(
            {
                "level": "warning",
                "title": "Service delivery pressure",
                "message": f"Average performance is {avg_performance:.1f}/100. Review workload across Irembo and e-government units.",
            }
        )

    for unit in service_units:
        avg_score = float(unit.get("avg_score") or 0)
        submissions = int(unit.get("submissions") or 0)
        if submissions > 0 and avg_score < 40:
            alerts.append(
                {
                    "level": "danger",
                    "title": f"{unit['service_unit']} capacity alert",
                    "message": f"{unit['service_unit']} avg. score is {avg_score:.1f}/100 across {submissions} submission(s). Prioritize infrastructure and staffing.",
                }
            )

    for pred in recent_predictions[:5]:
        growth = float(pred.get("growth_rate") or 0)
        score = float(pred.get("performance_score") or 0)
        unit = pred.get("service_unit") or "Unit"
        staff = pred.get("name") or pred.get("username")
        if growth >= 15:
            alerts.append(
                {
                    "level": "warning",
                    "title": "Demand peak forecast",
                    "message": f"{staff} — {unit} projects {growth:.1f}% volume growth. Plan ICT capacity before peak load.",
                }
            )
        if score < 40:
            alerts.append(
                {
                    "level": "danger",
                    "title": "Low efficiency unit",
                    "message": f"{staff} — {unit} scored {score:.0f}/100. Prioritize for improvement support.",
                }
            )

    if low_performers and not any(a["title"] == "Low efficiency units" for a in alerts):
        names = ", ".join(p["name"] for p in low_performers[:3])
        alerts.append(
            {
                "level": "warning",
                "title": "Units needing priority support",
                "message": f"Below-target performers: {names}{'…' if len(low_performers) > 3 else ''}.",
            }
        )

    return alerts[:8]


def build_capacity_signals(recent_predictions):
    signals = []
    for pred in recent_predictions[:8]:
        growth = float(pred.get("growth_rate") or 0)
        score = float(pred.get("performance_score") or 0)
        if growth >= 10 or score < 70:
            tags = []
            if growth >= 10:
                tags.append({"label": f"+{growth:.1f}% demand forecast", "class": "signal-demand"})
            if score < 70:
                tags.append({"label": f"Score {score:.0f}/100", "class": "signal-risk"})
            signals.append(
                {
                    "name": pred.get("name") or pred.get("username"),
                    "service_unit": pred.get("service_unit") or "Unit",
                    "period": f"{pred.get('month', '')[:3]} {pred.get('year', '')}",
                    "tags": tags,
                }
            )
    return signals
