# CIN & LLPIN Checker

A FastAPI and vanilla HTML/CSS/JS web application to validate and decode Indian **Corporate Identity Numbers (21-character CIN)** and **Limited Liability Partnership Identification Numbers (LLPIN)**, built for CAs, legal professionals, and business teams.

## Features
- **21-Character CIN Decoder:** Breaks down Listing Status (`L`/`U`), 5-digit NIC/Industry code, 2-letter State/ROC jurisdiction code, 4-digit incorporation year, 3-letter entity type (`PTC`, `PLC`, `OPC`, `NPL`, `GOI`, `SGC`, `FTC`, etc.), and 6-digit registration number.
- **LLPIN Validation:** Validates `AAA-1234` formatting (`3 letters + hyphen + 4 digits`) and separates LLP entities from companies cleanly.
- **Legacy & Updated ROC Codes:** Supports legacy state/ROC codes alongside updated ROC jurisdiction codes (including Feb 2026 updates).
- **Field-Level Error Diagnostics:** Reports exact slice or format issues instead of a generic invalid message.
- **Bulk Checking, Filtering & CSV Export:** Paste multiline or comma-separated identifiers, filter by validity or entity type (`Company` / `LLP`), search results, and export a CSV report.

## Project Structure
```text
├── parser.py          # CIN & LLPIN validation, slice decoding, and lookup tables
├── schemas.py         # Pydantic request and response schemas
├── main.py            # FastAPI routes (/, /health, /api/check) and static UI serving
├── requirements.txt   # Python dependencies
└── static/
    └── index.html     # Responsive frontend UI
