from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
import io


# ---------------------------------------------------
# Detect abnormal findings
# ---------------------------------------------------

def is_abnormal(text):

    abnormal_keywords = [
        "stone",
        "mass",
        "lesion",
        "cyst",
        "dilated",
        "enlarged",
        "abscess",
        "tumor",
        "fatty",
        "cirrhosis",
        "hydronephrosis",
        "echogenicity",
        "shadow"
    ]

    text_lower = text.lower()

    for word in abnormal_keywords:

        if word in text_lower:
            return True

    return False


# ---------------------------------------------------
# Generate PDF
# ---------------------------------------------------

def generate_pdf(report):

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    elements = []

    metadata = report.get("metadata", {})
    patient = report.get("patient", {})
    report_data = report.get("report", {})

    exam_type = report_data.get("exam_type", "Abdominal Ultrasound")

    # ---------------------------------------------------
    # HEADER
    # ---------------------------------------------------

    elements.append(
        Paragraph(f"<b>{metadata.get('hospital','')}</b>", styles["Title"])
    )

    elements.append(
        Paragraph("<b>ABDOMEN ULTRASOUND REPORT</b>", styles["Heading2"])
    )

    elements.append(Spacer(1,20))

    # ---------------------------------------------------
    # METADATA
    # ---------------------------------------------------

    elements.append(
        Paragraph(
            f"UHID: {metadata.get('uhid','')} &nbsp;&nbsp;&nbsp;"
            f"Scan ID: {metadata.get('scan_id','')}",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph(
            f"Date: {metadata.get('date','')} &nbsp;&nbsp;&nbsp;"
            f"Time: {metadata.get('time','')}",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph(
            f"Referring Doctor: {metadata.get('referring_doctor','')}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1,10))

    # ---------------------------------------------------
    # PATIENT DETAILS
    # ---------------------------------------------------

    elements.append(
        Paragraph(
            f"Patient: {patient.get('name','')} &nbsp;&nbsp;&nbsp;"
            f"Age: {patient.get('age','')} &nbsp;&nbsp;&nbsp;"
            f"Sex: {patient.get('sex','')}",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph(
            f"History: {patient.get('history','')}",
            styles["Normal"]
        )
    )

    elements.append(
        Paragraph(
            f"Exam Type: {exam_type}",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1,20))

    # ---------------------------------------------------
    # FINDINGS
    # ---------------------------------------------------

    elements.append(
        Paragraph("<b>FINDINGS</b>", styles["Heading2"])
    )

    findings = report_data.get("findings", {})

    for organ, organ_findings in findings.items():

        organ_name = organ.replace("_", " ").upper()

        if isinstance(organ_findings, list):

            for finding in organ_findings:

                if is_abnormal(finding):

                    formatted_text = (
                        f"<font color='red'><b>{finding}</b></font>"
                    )

                else:

                    formatted_text = (
                        f"<font color='green'>Normal.</font> {finding}"
                    )

                elements.append(
                    Paragraph(
                        f"<b>{organ_name}:</b> {formatted_text}",
                        styles["Normal"]
                    )
                )

        else:

            if is_abnormal(organ_findings):

                formatted_text = (
                    f"<font color='red'><b>{organ_findings}</b></font>"
                )

            else:

                formatted_text = (
                    f"<font color='green'>Normal.</font> {organ_findings}"
                )

            elements.append(
                Paragraph(
                    f"<b>{organ_name}:</b> {formatted_text}",
                    styles["Normal"]
                )
            )

        elements.append(Spacer(1,6))

    elements.append(Spacer(1,20))

    # ---------------------------------------------------
    # IMPRESSION
    # ---------------------------------------------------

    elements.append(
        Paragraph("<b>IMPRESSION</b>", styles["Heading2"])
    )

    for imp in report_data.get("impressions", []):

        elements.append(
            Paragraph(f"• {imp}", styles["Normal"])
        )

    elements.append(Spacer(1,20))

    # ---------------------------------------------------
    # RISK
    # ---------------------------------------------------

    risk = report_data.get("risk", {})

    elements.append(
        Paragraph(
            f"<b>Risk Level:</b> {risk.get('level','Low')} "
            f"(Score: {risk.get('score',0)})",
            styles["Normal"]
        )
    )

    elements.append(Spacer(1,20))

    # ---------------------------------------------------
    # RECOMMENDATIONS
    # ---------------------------------------------------

    elements.append(
        Paragraph("<b>RECOMMENDATIONS</b>", styles["Heading2"])
    )

    for rec in report_data.get("recommendations", []):

        elements.append(
            Paragraph(f"• {rec}", styles["Normal"])
        )

    elements.append(Spacer(1,40))

    # ---------------------------------------------------
    # SIGNATURE
    # ---------------------------------------------------

    elements.append(
        Paragraph("Consultant Radiologist", styles["Normal"])
    )

    doc.build(elements)

    buffer.seek(0)

    return buffer