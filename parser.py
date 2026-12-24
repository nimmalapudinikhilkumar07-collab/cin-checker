import re
from datetime import datetime

#Listing Status (character 1)
listing_status={
    "L":"Listed",
    "U":"Unlisted"
}
# company type / ownership codes (characters 13-15)
company_types={
    "PTC": "Private Limited Company",
    "PLC": "Public Limited Company",
    "OPC": "One Person Company",
    "NPL": "Section 8 Company (Not-for-Profit)",
    "GOI": "Central Government Company",
    "SGC": "State Government Company",
    "FTC": "Subsidiary of Foreign Company (Private)",
    "FLC": "Subsidiary of Foreign Company (Public)",
    "GAP": "Company Limited by Guarantee (Public)",
    "GAT": "Company Limited by Guarantee (Private)",
    "ULL": "Unlimited Company (Public)",
    "ULT": "Unlimited Company (Private)"

}
#state / roc codes (characters 7-8) - includes legacy codes & feb 2026 ROC updates

state_codes={
    "AN": "Andaman and Nicobar Islands",
    "AP": "Andhra Pradesh",
    "AR": "Arunachal Pradesh",
    "AS": "Assam",
    "BR": "Bihar",
    "CG": "Chhattisgarh",
    "CH": "Chandigarh",
    "DC": "Delhi (ROC Delhi-II, 2026 update)",
    "DD": "Daman and Diu",
    "DL": "Delhi",
    "DN": "Dadra and Nagar Haveli",
    "GA": "Goa",
    "GJ": "Gujarat",
    "HP": "Himachal Pradesh",
    "HR": "Haryana",
    "JH": "Jharkhand",
    "JK": "Jammu and Kashmir",
    "KA": "Karnataka",
    "KL": "Kerala",
    "LA": "Ladakh",
    "LD": "Lakshadweep",
    "ME": "Maharashtra (ROC Nagpur, 2026 update)",
    "MH": "Maharashtra",
    "ML": "Meghalaya",
    "MN": "Manipur",
    "MP": "Madhya Pradesh",
    "MR": "Maharashtra (ROC Mumbai-II / Navi Mumbai, 2026 update)",
    "MZ": "Mizoram",
    "NL": "Nagaland",
    "OD": "Odisha",
    "OR": "Odisha (Legacy code)",
    "PB": "Punjab",
    "PN": "Maharashtra (ROC Pune)",
    "PY": "Puducherry",
    "RJ": "Rajasthan",
    "SK": "Sikkim",
    "TG": "Telangana (Legacy code)",
    "TN": "Tamil Nadu",
    "TR": "Tripura",
    "TS": "Telangana",
    "TZ": "Tamil Nadu (ROC Coimbatore)",
    "UK": "Uttarakhand",
    "UP": "Uttar Pradesh",
    "UR": "Uttarakhand (Legacy code)",
    "UT": "Uttarakhand (Legacy code)",
    "UW": "Uttar Pradesh (ROC UP-II / Noida, 2026 update)",
    "WB": "West Bengal",
    "WR": "West Bengal (ROC Kolkata-II, 2026 update)"

}
LLPIN_PATTERN=re.compile(r"^[A-Z]{3}-\d{4}$")
CIN_PATTERN=re.compile(r"^[LU][0-9]{5}[A-Z]{2}[0-9]{4}[A-Z]{3}[0-9]{6}$")

def parse_identifier(raw_value:str) ->dict:
  cleaned=(raw_value or "").strip().upper()
  current_year=datetime.now().year

  # Case 1: LLPIN (e.g., AAB-1234)
  if "-" in cleaned or len(cleaned)==8:
    if LLPIN_PATTERN.match(cleaned):
      return {
          "input": raw_value,
          "normalized": cleaned,
          "is_valid": True,
          "entity_category": "LLP",
          "listing_status": "Not applicable (LLP)",
          "industry_code": None,
          "state": "Not encoded in LLPIN (check MCA master data)",
          "state_code": None,
          "incorporation_year": None,
          "company_type": "Limited Liability Partnership (LLP)",
          "company_type_code": "LLP",
          "registration_number": cleaned.split("-")[1],
          "errors": [] }
    return {
        "input":raw_value,
        "normalized":cleaned,
        "is_valid":False,
        "entity_category":"LLP",
        "errors":[f"Invalid LLPIN format '{cleaned}'. Expected 3 letters, a hyphen, and 4 digits (e.g., AAB-1234)."]
    }
  errors=[]
  if len(cleaned) !=21:
    errors.append(f"Invalid length: got {len(cleaned)} characters, excepted 21 for a CIN (or AAA-1234 for an LLIPN)")


  listing_char = cleaned[0:1]
  industry_str = cleaned[1:6]
  state_str = cleaned[6:8]
  year_str = cleaned[8:12]
  ctype_str = cleaned[12:15]
  reg_str = cleaned[15:21]

  # Check individual slices safely even if total length is off
  listing_label = listing_status.get(listing_char)
  if not listing_label:
      errors.append(
          f"Position 1 (Listing Status): '{listing_char or 'missing'}' is invalid — must be 'L' (Listed) or 'U' (Unlisted)."
        )

  if len(industry_str) < 5 or not industry_str.isdigit():
      errors.append(
          f"Positions 2–6 (Industry/NIC Code): '{industry_str or 'missing'}' must be 5 digits."
        )

  state_label = state_codes.get(state_str)
  if not state_label:
      errors.append(
          f"Positions 7–8 (State/ROC Code): '{state_str or 'missing'}' is not a recognized code."
        )

  parsed_year = None
  if len(year_str) == 4 and year_str.isdigit():
      parsed_year = int(year_str)
      if parsed_year < 1850 or parsed_year > current_year:
          errors.append(
              f"Positions 9–12 (Incorporation Year): {parsed_year} is outside valid range 1850–{current_year}."
            )
  else:
      errors.append(
          f"Positions 9–12 (Incorporation Year): '{year_str or 'missing'}' must be a 4-digit year."
        )

  ctype_label = company_types.get(ctype_str)
  if not ctype_label:
      errors.append(
          f"Positions 13–15 (Company Type): '{ctype_str or 'missing'}' is not a recognized 3-letter type code."
        )

  if len(reg_str) < 6 or not reg_str.isdigit():
      errors.append(
          f"Positions 16–21 (Registration Number): '{reg_str or 'missing'}' must be 6 digits."
        )

  is_valid = len(errors) == 0 and bool(CIN_PATTERN.match(cleaned))

  return {
      "input": raw_value,
      "normalized": cleaned,
      "is_valid": is_valid,
      "entity_category": "Company",
      "listing_status": listing_label,
      "industry_code": industry_str if len(industry_str) == 5 and industry_str.isdigit() else None,
      "state": state_label,
      "state_code": state_str if len(state_str) == 2 else None,
      "incorporation_year": parsed_year if not any("Incorporation Year" in e for e in errors) else None,
      "company_type": ctype_label,
      "company_type_code": ctype_str if len(ctype_str) == 3 else None,
      "registration_number": reg_str if len(reg_str) == 6 and reg_str.isdigit() else None,
      "errors": errors,
    }


