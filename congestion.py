# congestion.py

# This file contains logic for deciding traffic signal behavior
# based on the number of vehicles detected at an intersection


def analyze_traffic(vehicle_count):
    # Heavy traffic condition
    if vehicle_count > 50:
        return {
            "signal": "GREEN",
            "duration": 30,
            "reason": "Heavy traffic"
        }

    # Moderate traffic condition
    elif vehicle_count > 20:
        return {
            "signal": "GREEN",
            "duration": 20,
            "reason": "Moderate traffic"
        }

    # Low traffic condition
    else:
        return {
            "signal": "RED",
            "duration": 15,
            "reason": "Low traffic"
        }