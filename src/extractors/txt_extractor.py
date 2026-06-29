import re
import os
from typing import List
from src.extractors.base import BaseExtractor
from src.schema import RawProfile
from src.normalizers import normalize_email, normalize_phone_e164, canonicalize_skill

class TXTExtractor(BaseExtractor):
    """
    Extracts data from an unstructured text file (e.g. Recruiter Notes).
    Uses regex and simple heuristics.
    """
    def __init__(self, trust_score: float = 0.5):
        self.source_name = "recruiter_notes"
        self.trust_score = trust_score
        
    def extract(self, source_path: str) -> List[RawProfile]:
        profiles = []
        with open(source_path, 'r', encoding='utf-8') as f:
            text = f.read()
            
        # We assume each txt file represents ONE candidate for this simple implementation
        # A more complex one might split by Candidate markers.
        
        # Name: assume first line or explicitly marked
        name_match = re.search(r'(?:Name|Candidate):\s*([^\n]+)', text, re.IGNORECASE)
        full_name = name_match.group(1).strip() if name_match else None
        if not full_name:
            # Fallback to first non-empty line
            lines = [l.strip() for l in text.split('\n') if l.strip()]
            if lines:
                full_name = lines[0]
                
        # Email: regex
        emails = []
        email_matches = re.findall(r'[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+', text)
        for e in email_matches:
            norm = normalize_email(e)
            if norm and norm not in emails:
                emails.append(norm)
                
        # Phone: very basic regex
        phones = []
        phone_matches = re.findall(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', text)
        for p in phone_matches:
            norm = normalize_phone_e164(p)
            if norm and norm not in phones:
                phones.append(norm)
                
        # Skills: look for "Skills:" keyword
        skills = []
        skills_match = re.search(r'Skills?:\s*([^\n]+)', text, re.IGNORECASE)
        if skills_match:
            raw_skills = [s.strip() for s in re.split(r'[,|]', skills_match.group(1))]
            for rs in raw_skills:
                if rs:
                    skills.append(rs) # Raw skills
                    
        # Headline: look for "Headline:" or "Title:"
        headline_match = re.search(r'(?:Headline|Title):\s*([^\n]+)', text, re.IGNORECASE)
        headline = headline_match.group(1).strip() if headline_match else None
                
        profile = RawProfile(
            source_name=self.source_name,
            trust_score=self.trust_score,
            full_name=full_name,
            emails=emails,
            phones=phones,
            skills=skills,
            headline=headline
        )
        
        profiles.append(profile)
        return profiles
