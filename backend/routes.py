from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from typing import Dict, Any, Optional

from backend.report_engine import generate_report
from backend.pdf_generator import generate_pdf


router = APIRouter()


# ------------------------------------------------
# Request Model
# ------------------------------------------------

class ReportRequest(BaseModel):

    patient_name: str = Field(..., example="John Doe")

    age: int = Field(..., example=45, ge=0, le=120)

    sex: str = Field(..., example="male")

    history: Optional[str] = Field("", example="Abdominal pain")

    findings_text: str = Field(
        ..., example="fatty liver gallstones"
    )

    referring_doctor: Optional[str] = Field(
        "", example="Dr Kumar"
    )


# ------------------------------------------------
# Generate Ultrasound Report
# ------------------------------------------------

@router.post("/generate-report")
def create_report(req: ReportRequest):

    try:

        data = req.model_dump()

        # normalize sex input
        data["sex"] = data.get("sex", "male").lower()

        if data["sex"] not in ["male", "female", "child", "fetus"]:
            data["sex"] = "male"

        if not data.get("findings_text"):
            raise HTTPException(
                status_code=400,
                detail="Findings text is required"
            )

        report = generate_report(data)

        if not report:
            raise HTTPException(
                status_code=500,
                detail="Report generation returned empty result"
            )

        return {
            "status": "success",
            "report": report
        }

    except HTTPException as http_err:
        raise http_err

    except Exception as e:

        print("REPORT ENGINE ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=f"Report generation failed: {str(e)}"
        )


# ------------------------------------------------
# Export Report as PDF
# ------------------------------------------------

@router.post("/export-pdf")
def export_pdf(payload: Dict[str, Any]):

    try:

        if not payload:
            raise HTTPException(
                status_code=400,
                detail="Empty payload received"
            )

        # unwrap response if coming from generate-report
        if "report" in payload:
            report = payload["report"]
        else:
            report = payload

        # basic validation
        if "patient" not in report or "report" not in report:
            raise HTTPException(
                status_code=400,
                detail="Invalid report structure"
            )

        pdf_buffer = generate_pdf(report)

        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": "attachment; filename=ultrasound_report.pdf"
            }
        )

    except HTTPException as http_err:
        raise http_err

    except Exception as e:

        print("PDF GENERATION ERROR:", e)

        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(e)}"
        )