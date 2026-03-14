"""
risk_engine.py

Calculate patient risk score based on detected diseases.
"""


def calculate_risk(weights):
    """
    Calculate risk level using severity weights.
    """

    if not weights:

        return {
            "score": 0,
            "level": "Low"
        }

    total = sum(weights)

    if total <= 3:

        level = "Low"

    elif total <= 6:

        level = "Moderate"

    elif total <= 10:

        level = "High"

    else:

        level = "Critical"

    return {
        "score": total,
        "level": level
    }