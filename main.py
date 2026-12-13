from datetime import datetime
from pathlib import Path
import re
import uuid

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field, field_validator


BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Rashan Realtor",
    description="Official website for Rashan Realtor — real estate brokerage, leasing, valuation, and contract-based property advisory.",
    docs_url=None,
    redoc_url=None,
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


COMPANY_INFO = {
    "name": "Rashan Realtor",
    "short_name": "Rashan Realtor",
    "tagline": "Fee & Contract-Based Real Estate Brokerage, Leasing & Advisory",
    "phone": "8910455998",
    "phone_href": "tel:8910455998",
    "email": "info@rashanrealtor.online",
    "email_href": "mailto:info@rashanrealtor.online",
    "website": "https://rashanrealtor.online",
    "year": datetime.now().year,
    "effective_date": "December 13, 2026",
}

SERVICES = [
    {
        "number": "01",
        "title": "Residential Brokerage & Acquisitions",
        "category": "residential",
        "description": (
            "End-to-end representation for homebuyers and sellers across luxury residences, "
            "apartments, independent plots, and gated developments with transparent fee mandates."
        ),
        "deliverables": [
            "Curated shortlisting & private viewings",
            "Comparable market pricing analysis",
            "Offer structuring & closing coordination",
        ],
    },
    {
        "number": "02",
        "title": "Commercial & Retail Leasing",
        "category": "commercial",
        "description": (
            "Strategic tenant and landlord representation for Grade-A offices, high-street retail, "
            "warehousing, and mixed-use commercial spaces."
        ),
        "deliverables": [
            "Footfall & catchment suitability review",
            "Lease term sheet & lock-in negotiation",
            "Renewal, expansion & exit advisory",
        ],
    },
    {
        "number": "03",
        "title": "Property Valuation & Market Appraisal",
        "category": "advisory",
        "description": (
            "Independent, data-backed asset appraisals and yield benchmarking for owners, "
            "family offices, and institutional stakeholders."
        ),
        "deliverables": [
            "Micro-market rental & capital benchmarks",
            "Highest-and-best-use assessment",
            "Structured appraisal briefs",
        ],
    },
    {
        "number": "04",
        "title": "Contract-Based Asset Management",
        "category": "advisory",
        "description": (
            "Dedicated retainer and contract-based stewardship covering tenant onboarding, "
            "lease administration, and ongoing asset performance."
        ),
        "deliverables": [
            "Tenant screening & documentation",
            "Escalation & compliance tracking",
            "Periodic portfolio reporting",
        ],
    },
    {
        "number": "05",
        "title": "Land & Development Mandates",
        "category": "commercial",
        "description": (
            "Feasibility, joint-development structuring, and land parcel transactions "
            "supported by clear milestone-driven engagement terms."
        ),
        "deliverables": [
            "Site assembly & title coordination",
            "Joint-venture & mandate structuring",
            "Developer & investor matchmaking",
        ],
    },
    {
        "number": "06",
        "title": "Transaction & Documentation Support",
        "category": "residential",
        "description": (
            "Meticulous coordination across agreement drafting, due diligence checklists, "
            "registration scheduling, and smooth handover."
        ),
        "deliverables": [
            "Due diligence document verification",
            "Escrow & milestone coordination",
            "Seamless possession handover",
        ],
    },
]

MANDATES = [
    {
        "title": "Urban Residential & Penthouse Residences",
        "sector": "residential",
        "tag": "Acquisition & Sale Mandate",
        "summary": "Targeted buyer representation and discreet off-market disposition for prime residential assets.",
        "metric_label": "Mandate Model",
        "metric_value": "Success-Fee",
    },
    {
        "title": "Corporate Office & Studio Floorplates",
        "sector": "commercial",
        "tag": "Commercial Leasing",
        "summary": "Multi-year lease structuring, fit-out period negotiation, and landlord coordination for growing enterprises.",
        "metric_label": "Engagement",
        "metric_value": "Contract Retainer",
    },
    {
        "title": "High-Street Retail & Flagship Storefronts",
        "sector": "commercial",
        "tag": "Tenant Representation",
        "summary": "Visibility-led site selection and revenue-aligned lease terms across high-demand commercial corridors.",
        "metric_label": "Coverage",
        "metric_value": "End-to-End",
    },
    {
        "title": "Private Portfolio & Yield Management",
        "sector": "advisory",
        "tag": "Asset Stewardship",
        "summary": "Ongoing contract administration, tenant lifecycle management, and annual rental benchmarking for landlords.",
        "metric_label": "Reporting",
        "metric_value": "Quarterly",
    },
]

PROCESS_STEPS = [
    {
        "step": "01",
        "title": "Discovery & Mandate Definition",
        "detail": "We align on your property objectives, timeline, budget, and clear fee or contract scope before any outreach begins.",
    },
    {
        "step": "02",
        "title": "Market Intelligence & Shortlisting",
        "detail": "Every opportunity is vetted against pricing benchmarks, title readiness, and micro-market demand.",
    },
    {
        "step": "03",
        "title": "Negotiation & Diligence",
        "detail": "We lead commercial term negotiations and coordinate seamlessly with legal and valuation specialists.",
    },
    {
        "step": "04",
        "title": "Closing & Post-Handover Care",
        "detail": "From final agreement execution to possession and ongoing contract management, every detail is accounted for.",
    },
]


class InquiryRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    phone: str = Field(..., min_length=7, max_length=25)
    email: str = Field(..., min_length=5, max_length=150)
    service_interest: str = Field(default="General Real Estate Inquiry", max_length=120)
    message: str = Field(..., min_length=5, max_length=2000)

    @field_validator("name", "service_interest", "message")
    @classmethod
    def strip_text(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("Field cannot be empty.")
        return cleaned

    @field_validator("email")
    @classmethod
    def validate_email(cls, value: str) -> str:
        cleaned = value.strip()
        if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", cleaned):
            raise ValueError("Please provide a valid email address.")
        return cleaned

    @field_validator("phone")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        cleaned = value.strip()
        digits = re.sub(r"\D", "", cleaned)
        if len(digits) < 7 or len(digits) > 15:
            raise ValueError("Please provide a valid phone number.")
        return cleaned


def build_context(**extra: object) -> dict[str, object]:
    """Build shared template context for every rendered page."""
    context: dict[str, object] = {
        "company": COMPANY_INFO,
    }
    context.update(extra)
    return context


@app.get("/", response_class=HTMLResponse)
async def home(request: Request) -> HTMLResponse:
    """Render the single-page Rashan Realtor landing page."""
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context=build_context(
            page_title="Rashan Realtor | Real Estate Brokerage, Leasing & Advisory",
            page_description=(
                "Rashan Realtor provides transparent fee and contract-based real estate brokerage, "
                "commercial leasing, property valuation, and transaction advisory."
            ),
            active_page="home",
            services=SERVICES,
            mandates=MANDATES,
            process_steps=PROCESS_STEPS,
        ),
    )


@app.get("/privacy-policy", response_class=HTMLResponse)
async def privacy_policy(request: Request) -> HTMLResponse:
    """Render the Rashan Realtor Privacy Policy page."""
    return templates.TemplateResponse(
        request=request,
        name="privacy.html",
        context=build_context(
            page_title="Privacy Policy | Rashan Realtor",
            page_description="Privacy Policy detailing how Rashan Realtor collects, uses, and safeguards client information.",
            active_page="privacy",
        ),
    )


@app.get("/terms-and-conditions", response_class=HTMLResponse)
async def terms_and_conditions(request: Request) -> HTMLResponse:
    """Render the Rashan Realtor Terms & Conditions page."""
    return templates.TemplateResponse(
        request=request,
        name="terms.html",
        context=build_context(
            page_title="Terms & Conditions | Rashan Realtor",
            page_description="Terms and Conditions governing use of the Rashan Realtor website and real estate advisory services.",
            active_page="terms",
        ),
    )


@app.post("/api/inquiry")
async def submit_inquiry(payload: InquiryRequest) -> dict[str, str]:
    """Validate and acknowledge a client consultation inquiry."""
    if not payload.name:
        raise HTTPException(status_code=400, detail="Name is required.")
    reference_id = f"RR-{uuid.uuid4().hex[:8].upper()}"
    return {
        "status": "success",
        "reference_id": reference_id,
        "message": (
            f"Thank you, {payload.name}. Your inquiry ({reference_id}) has been received. "
            f"Our team will reach out shortly via {COMPANY_INFO['phone']} or {COMPANY_INFO['email']}."
        ),
    }


@app.get("/health")
async def health_check() -> dict[str, str]:
    """Health check endpoint for uptime monitoring."""
    return {"status": "ok"}
