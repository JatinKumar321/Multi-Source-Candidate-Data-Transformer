import csv
from typing import List
from src.extractors.base import BaseExtractor
from src.schema import RawProfile, Experience
from src.normalizers import normalize_email, normalize_phone_e164

class CSVExtractor(BaseExtractor):
    def __init__(self, trust_score: float = 0.8):
        self.source_name = "recruiter_csv"
        self.trust_score = trust_score
        
    def extract(self, source_path: str) -> List[RawProfile]:
        profiles = []
        with open(source_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                emails = []
                if row.get('email'):
                    norm_email = normalize_email(row['email'])
                    if norm_email:
                        emails.append(norm_email)
                
                phones = []
                if row.get('phone'):
                    norm_phone = normalize_phone_e164(row['phone'])
                    if norm_phone:
                        phones.append(norm_phone)
                        
                experience = []
                if row.get('current_company') or row.get('title'):
                    exp = Experience(
                        company=row.get('current_company', ''),
                        title=row.get('title', '')
                    )
                    experience.append(exp)
                    
                profile = RawProfile(
                    source_name=self.source_name,
                    trust_score=self.trust_score,
                    candidate_id=row.get('candidate_id'), # might be missing
                    full_name=row.get('name'),
                    emails=emails,
                    phones=phones,
                    experience=experience
                )
                profiles.append(profile)
        return profiles
