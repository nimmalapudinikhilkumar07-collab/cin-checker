from pathlib import Path
import re

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles

from parser import parse_identifier
from schemas import CheckRequest, CheckResponse, ParsedIdentifier, SummaryCounts

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(
    title="FileSure CIN & LLPIN Checker",
    description="Validate and decode Indian 21-character CINs and LLPINs with detailed field-level diagnostics.",
    version="1.0.0",
)

if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def split_identifiers(raw_text: str) -> list[str]:
    items: list[str] = []
    for line in (raw_text or "").splitlines():
        for part in re.split(r"[,\t]+", line):
            cleaned_piece = part.strip()
            if cleaned_piece:
                items.append(cleaned_piece)
    return items


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "service": "cin-checker"}


@app.post("/api/check", response_model=CheckResponse)
def check_identifiers(payload: CheckRequest) -> CheckResponse:
    entries = split_identifiers(payload.raw_text)
    if not entries:
        raise HTTPException(
            status_code=400,
            detail="Please paste at least one CIN or LLPIN before running a check.",
        )

    parsed_items: list[ParsedIdentifier] = []
    valid_count = 0
    company_count = 0
    llp_count = 0

    for entry in entries:
        raw_dict = parse_identifier(entry)
        item = ParsedIdentifier(**raw_dict)
        parsed_items.append(item)

        if item.is_valid:
            valid_count += 1
        if item.entity_category == "Company":
            company_count += 1
        elif item.entity_category == "LLP":
            llp_count += 1

    total_count = len(parsed_items)
    invalid_count = total_count - valid_count

    summary = SummaryCounts(
        total=total_count,
        valid=valid_count,
        invalid=invalid_count,
        companies=company_count,
        llps=llp_count,
    )

    return CheckResponse(summary=summary, results=parsed_items)


@app.get("/", response_class=HTMLResponse)
def serve_home():
    index_file = STATIC_DIR / "index.html"
    if index_file.exists():
        return FileResponse(index_file)
    return HTMLResponse(
        "<h2>CIN Checker API is running</h2><p>Visit <a href='/docs'>/docs</a> to test <code>POST /api/check</code>.</p>"
    )
