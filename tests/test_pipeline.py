import pytest
from src.normalizers import normalize_phone_e164, canonicalize_skill, normalize_email, normalize_date
from src.merger import ProfileMerger
from src.schema import RawProfile, Experience
from src.projector import Projector

def test_normalize_phone():
    assert normalize_phone_e164("(415) 555-1234") == "+14155551234"
    assert normalize_phone_e164("+44 7911 123456") == "+447911123456"
    assert normalize_phone_e164("invalid") is None

def test_canonicalize_skill():
    assert canonicalize_skill("React.js") == "react.js"
    assert canonicalize_skill("  Python   ") == "python"

def test_merger():
    p1 = RawProfile(source_name="csv", trust_score=0.8, full_name="John", phones=["+14155551234"], skills=["python", "java"])
    p2 = RawProfile(source_name="ats", trust_score=0.9, full_name="Jonathan", emails=["john@example.com"], skills=["python", "docker"])
    
    merger = ProfileMerger()
    canonical = merger.merge([p1, p2])
    
    assert canonical.full_name == "Jonathan" # From ats (0.9 > 0.8)
    assert canonical.emails == ["john@example.com"]
    assert canonical.phones == ["+14155551234"]
    assert len(canonical.skills) == 3 # Python, java, docker
    assert canonical.overall_confidence > 0.8

def test_projector():
    merger = ProfileMerger()
    p1 = RawProfile(source_name="csv", trust_score=0.8, full_name="John Doe", emails=["john@example.com"], phones=["415-555-1234"])
    canonical = merger.merge([p1])
    
    config = {
        "fields": [
            {"path": "name", "from": "full_name"},
            {"path": "primary_email", "from": "emails[0]"},
            {"path": "phone", "from": "phones[0]", "normalize": "E164"}
        ]
    }
    projector = Projector(config)
    output = projector.project(canonical)
    
    assert output["name"] == "John Doe"
    assert output["primary_email"] == "john@example.com"
    assert output["phone"] == "+14155551234" # Normalized
