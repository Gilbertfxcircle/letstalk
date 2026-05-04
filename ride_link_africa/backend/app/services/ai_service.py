def journey_analysis(distance_km: float, status: str) -> dict:
    route_quality = "good" if status == "completed" and distance_km <= 20 else "average"
    comfort = 4.5 if status == "completed" else 3.0
    summary = f"Trip covered {distance_km:.1f} km and ended with status '{status}'."
    return {
        "summary": summary,
        "route_quality": route_quality,
        "comfort_score": comfort,
    }
