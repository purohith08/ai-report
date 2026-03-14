"""
impression_engine.py
Generate clinical impressions from detected diseases
"""


def generate_impression(detected_diseases, diseases):

    impressions = []

    disease_map = {
        d.get("disease", "").lower(): d for d in diseases
    }

    severity_list = []

    # ----------------------------------
    # Collect diseases with severity
    # ----------------------------------

    for disease_name in detected_diseases:

        disease_info = disease_map.get(disease_name)

        if not disease_info:
            continue

        severity = disease_info.get("severity_weight", 1)

        severity_list.append((severity, disease_name))

    # ----------------------------------
    # Sort by severity
    # ----------------------------------

    severity_list.sort(reverse=True)

    # ----------------------------------
    # Generate impressions
    # ----------------------------------

    for _, disease_name in severity_list:

        disease_info = disease_map.get(disease_name)

        if not disease_info:
            continue

        impression_text = disease_info.get("impression")

        if impression_text and impression_text not in impressions:
            impressions.append(impression_text)

    # ----------------------------------
    # Default case
    # ----------------------------------

    if not impressions:

        impressions.append(
            "No significant abnormality detected in the abdomen."
        )

    else:

        impressions.append(
            "Remaining visualized abdominal organs appear normal."
        )

    return impressions