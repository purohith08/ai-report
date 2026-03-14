import json
import random
from pathlib import Path
from datetime import datetime

from backend.risk_engine import calculate_risk
from backend.impression_engine import generate_impression


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


# --------------------------------------------------
# LOAD JSON DATA
# --------------------------------------------------

def load_json(filename):

    path = DATA_DIR / filename

    if not path.exists():
        return []

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


diseases = load_json("diseases.json")
templates = load_json("templates.json")


# --------------------------------------------------
# GROUP FINDINGS + REMOVE DUPLICATES
# --------------------------------------------------

def group_findings_by_organ(findings):

    organ_map = {}

    for item in findings:

        organ = item.get("organ", "").strip()
        finding = item.get("finding", "").strip()

        if not organ or not finding:
            continue

        if organ not in organ_map:
            organ_map[organ] = []

        if finding not in organ_map[organ]:
            organ_map[organ].append(finding)

    return organ_map


# --------------------------------------------------
# REPORT GENERATION
# --------------------------------------------------

def generate_report(data):

    text = data.get("findings_text", "").lower()
    sex = data.get("sex", "male").lower()

    findings = []
    detected_diseases = []
    recommendations = []
    severity_weights = []

    # --------------------------------------------------
    # LOAD ORGAN TEMPLATE
    # --------------------------------------------------

    template = templates.get(sex, templates.get("male", {}))

    exam_type = template.get("exam_type", "Abdominal Ultrasound")
    organs = template.get("organs", {})

    for organ, desc in organs.items():

        findings.append({
            "organ": organ,
            "finding": f"NORMAL: {desc}"
        })

    # --------------------------------------------------
    # ADDITIONAL STRUCTURES (avoid duplicates)
    # --------------------------------------------------

    additional_structures = {

        "cbd": "NORMAL: Common bile duct measures within normal limits (<6 mm).",
        "portal_vein": "NORMAL: Portal vein measures within normal limits (<13 mm).",
        "ivc": "NORMAL: Inferior vena cava appears normal in caliber.",
        "retroperitoneum": "NORMAL: No retroperitoneal lymphadenopathy detected.",
        "bowel_loops": "NORMAL: Visualized bowel loops appear normal.",
        "lymph_nodes": "NORMAL: No enlarged abdominal lymph nodes detected.",
        "ascites": "NORMAL: No free fluid detected in abdomen."

    }

    existing_organs = {f["organ"] for f in findings}

    for organ, desc in additional_structures.items():

        if organ not in existing_organs:

            findings.append({
                "organ": organ,
                "finding": desc
            })

    # --------------------------------------------------
    # DISEASE DETECTION
    # --------------------------------------------------

    for disease in diseases:

        disease_name = disease.get("disease", "").lower()

        if disease_name and disease_name in text:

            organ = disease.get("organ")

            if not organ:
                continue

            # Remove normal finding for that organ
            findings = [f for f in findings if f["organ"] != organ]

            abnormal_desc = disease.get("description", "")

            findings.append({
                "organ": organ,
                "finding": f"ABNORMAL: {abnormal_desc}"
            })

            detected_diseases.append(disease_name)

            severity_weights.append(
                disease.get("severity_weight", 1)
            )

            rec = disease.get("recommendation")

            if rec and rec not in recommendations:
                recommendations.append(rec)

    # --------------------------------------------------
    # GROUP ORGAN FINDINGS
    # --------------------------------------------------

    organ_findings = group_findings_by_organ(findings)

    # --------------------------------------------------
    # IMPRESSION
    # --------------------------------------------------

    impressions = generate_impression(detected_diseases, diseases)

    # --------------------------------------------------
    # RISK CALCULATION
    # --------------------------------------------------

    risk = calculate_risk(severity_weights)

    # --------------------------------------------------
    # METADATA
    # --------------------------------------------------

    metadata = {

        "hospital": "AI Diagnostic Imaging Center",
        "uhid": f"UHID-{random.randint(10000,99999)}",
        "scan_id": f"USG-{random.randint(1000,9999)}",
        "date": datetime.now().strftime("%d-%m-%Y"),
        "time": datetime.now().strftime("%H:%M"),
        "referring_doctor": data.get("referring_doctor", "Not Provided")

    }

    # --------------------------------------------------
    # FINAL REPORT
    # --------------------------------------------------

    report = {

        "metadata": metadata,

        "patient": {

            "name": data.get("patient_name", ""),
            "age": data.get("age", ""),
            "sex": data.get("sex", ""),
            "history": data.get("history", "")

        },

        "report": {

            "exam_type": exam_type,
            "findings": organ_findings,
            "impressions": impressions,
            "risk": risk,
            "recommendations": recommendations

        }
    }

    return report