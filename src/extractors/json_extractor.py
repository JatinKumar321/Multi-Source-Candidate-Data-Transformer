import json
from typing import List
from src.extractors.base import BaseExtractor
from src.schema import RawProfile, Experience, Location
from src.normalizers import normalize_email, normalize_phone_e164

class ATSJSONExtractor(BaseExtractor):
    """
    Extracts data from a semi-structured ATS JSON blob.
    """
    def __init__(self, trust_score: float = 0.9):
        self.source_name = "ats_json"
        self.trust_score = trust_score
        
    def extract(self, source_path: str) -> List[RawProfile]:
        with open(source_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        profiles = []
        # JSON might be a list of candidates or a single candidate object
        candidates = data if isinstance(data, list) else [data]
        
        for cand in candidates:
            # Handle potentially mismatched keys
            name = cand.get('name') or cand.get('fullName') or cand.get('candidateName')
            
            emails = []
            email = cand.get('email') or cand.get('contactEmail')
            if email:
                norm = normalize_email(email)
                if norm: emails.append(norm)
                
            phones = []
            phone = cand.get('phone') or cand.get('mobile')
            if phone:
                norm = normalize_phone_e164(phone)
                if norm: phones.append(norm)
                
            loc_data = cand.get('location') or cand.get('address')
            location = None
            if isinstance(loc_data, dict):
                location = Location(
                    city=loc_data.get('city'),
                    region=loc_data.get('state') or loc_data.get('region'),
                    country=loc_data.get('country')
                )
            elif isinstance(loc_data, str):
                # Simple fallback
                location = Location(city=loc_data)
                
            experience = []
            exp_list = cand.get('workHistory') or cand.get('experience') or []
            for exp in exp_list:
                experience.append(Experience(
                    company=exp.get('companyName') or exp.get('employer', ''),
                    title=exp.get('jobTitle') or exp.get('role', ''),
                    start=exp.get('startDate'),
                    end=exp.get('endDate')
                ))
                
            skills = cand.get('skills') or []
            if isinstance(skills, str):
                skills = [s.strip() for s in skills.split(',')]
                
            profiles.append(RawProfile(
                source_name=self.source_name,
                trust_score=self.trust_score,
                candidate_id=str(cand.get('id') or ''),
                full_name=name,
                emails=emails,
                phones=phones,
                location=location,
                experience=experience,
                skills=skills
            ))
            
        return profiles
