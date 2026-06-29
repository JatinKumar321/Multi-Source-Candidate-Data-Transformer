import re
from typing import Optional, List

def normalize_phone_e164(phone: str) -> Optional[str]:
    """Strips non-digits and ensures + prefix for E.164. Simple heuristic."""
    if not phone:
        return None
    # Keep only digits and '+'
    cleaned = re.sub(r'[^\d+]', '', phone)
    
    # If no digits left
    if not re.search(r'\d', cleaned):
        return None
        
    if not cleaned.startswith('+'):
        # For assignment purposes, assume US +1 if no code provided and length is 10
        digits_only = re.sub(r'\D', '', cleaned)
        if len(digits_only) == 10:
            return f"+1{digits_only}"
        return f"+{digits_only}"
        
    return cleaned

def canonicalize_skill(skill: str) -> str:
    """Lowercases and strips extra whitespace from a skill."""
    if not skill:
        return ""
    # Lowercase
    skill = skill.lower()
    # Replace multiple spaces with a single space and strip
    skill = re.sub(r'\s+', ' ', skill).strip()
    return skill

def normalize_email(email: str) -> Optional[str]:
    if not email:
        return None
    return email.strip().lower()

def normalize_date(date_str: str) -> Optional[str]:
    """Attempts to normalize dates to YYYY-MM."""
    if not date_str:
        return None
        
    # E.g. "05/2020" -> "2020-05"
    m = re.match(r'^(\d{1,2})[-/](\d{4})$', date_str.strip())
    if m:
        month, year = m.groups()
        return f"{year}-{int(month):02d}"
        
    # E.g. "2020-05" -> "2020-05"
    m = re.match(r'^(\d{4})[-/](\d{1,2})', date_str.strip())
    if m:
        year, month = m.groups()
        return f"{year}-{int(month):02d}"
        
    # E.g. "2020" -> "2020-01" (defaulting to Jan if only year)
    m = re.match(r'^(\d{4})$', date_str.strip())
    if m:
        return f"{m.group(1)}-01"
        
    return date_str # Return as is if unable to parse simply
