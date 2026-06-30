import re
from typing import Optional, List

def normalize_phone_e164(phone: str) -> Optional[str]:
    if not phone:
        return None
    cleaned=re.sub(r'[^\d+]', '', phone)
    if not re.search(r'\d', cleaned):
        return None
    if not cleaned.startswith('+'):
        digits_only=re.sub(r'\D', '', cleaned)
        if len(digits_only)==10:
            return f"+1{digits_only}"
        return f"+{digits_only}"
    return cleaned

def canonicalize_skill(skill: str) -> str:
    if not skill:
        return ""
    skill=skill.lower()
    skill=re.sub(r'\s+', ' ', skill).strip()
    return skill

def normalize_email(email: str) -> Optional[str]:
    if not email:
        return None
    return email.strip().lower()

def normalize_date(date_str: str) -> Optional[str]:
    if not date_str:
        return None
    m=re.match(r'^(\d{1,2})[-/](\d{4})$', date_str.strip())
    if m:
        month, year=m.groups()
        return f"{year}-{int(month):02d}"
    m=re.match(r'^(\d{4})[-/](\d{1,2})', date_str.strip())
    if m:
        year, month=m.groups()
        return f"{year}-{int(month):02d}"
    m=re.match(r'^(\d{4})$', date_str.strip())
    if m:
        return f"{m.group(1)}-01"
    return date_str
