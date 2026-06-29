from typing import List, Dict, Any
from src.schema import CanonicalProfile, RawProfile, Provenance, Skill, Experience, Education

class ProfileMerger:
    def __init__(self):
        pass

    def merge(self, raw_profiles: List[RawProfile]) -> CanonicalProfile:
        if not raw_profiles:
            return CanonicalProfile()

        # Sort profiles by trust_score descending to prefer higher trust by default
        sorted_profiles = sorted(raw_profiles, key=lambda p: p.trust_score, reverse=True)
        
        canonical = CanonicalProfile()
        
        # Track confidence sums for average
        confidence_sum = 0.0
        field_count = 0
        
        # Helper to set a primitive field with provenance
        def set_primitive(field_name: str):
            nonlocal confidence_sum, field_count
            for p in sorted_profiles:
                val = getattr(p, field_name)
                if val:
                    setattr(canonical, field_name, val)
                    canonical.provenance.append(Provenance(
                        field=field_name,
                        source=p.source_name,
                        method="highest_trust"
                    ))
                    confidence_sum += p.trust_score
                    field_count += 1
                    break

        set_primitive('candidate_id')
        set_primitive('full_name')
        set_primitive('headline')
        set_primitive('years_experience')

        # Location - object
        for p in sorted_profiles:
            if p.location:
                canonical.location = p.location
                canonical.provenance.append(Provenance(
                    field='location',
                    source=p.source_name,
                    method="highest_trust"
                ))
                confidence_sum += p.trust_score
                field_count += 1
                break

        # Lists (emails, phones) - union
        for list_field in ['emails', 'phones']:
            merged_list = []
            seen = set()
            for p in sorted_profiles:
                items = getattr(p, list_field)
                if items:
                    for item in items:
                        if item not in seen:
                            seen.add(item)
                            merged_list.append(item)
                            canonical.provenance.append(Provenance(
                                field=f'{list_field}[{len(merged_list)-1}]',
                                source=p.source_name,
                                method="union"
                            ))
                            confidence_sum += p.trust_score
                            field_count += 1
            setattr(canonical, list_field, merged_list)

        # Skills - specific handling to merge names
        merged_skills: Dict[str, Skill] = {}
        for p in sorted_profiles:
            for skill_name in p.skills:
                # Skill names are pre-canonicalized or handled here, assuming raw is already extracted
                # The normalizer will handle this later or they are already normalized? 
                # Let's assume canonicalization happens via normalizers earlier, or we just trust the string.
                # Since instructions said skill strings are lowered by our canonicalizer.
                # Wait, our extractors didn't call canonicalize_skill (except txt). 
                # Let's canonicalize here just in case.
                from src.normalizers import canonicalize_skill
                c_name = canonicalize_skill(skill_name)
                if not c_name: continue
                
                if c_name in merged_skills:
                    if p.source_name not in merged_skills[c_name].sources:
                        merged_skills[c_name].sources.append(p.source_name)
                        # Could update confidence to be max
                        merged_skills[c_name].confidence = max(merged_skills[c_name].confidence, p.trust_score)
                else:
                    merged_skills[c_name] = Skill(name=c_name, confidence=p.trust_score, sources=[p.source_name])
                    
        canonical.skills = list(merged_skills.values())
        if canonical.skills:
            confidence_sum += sum(s.confidence for s in canonical.skills)
            field_count += len(canonical.skills)
            canonical.provenance.append(Provenance(field='skills', source='multiple', method='union_dedup'))

        # Experience - union by company + title
        merged_exp = []
        seen_exp = set()
        for p in sorted_profiles:
            for exp in p.experience:
                key = f"{exp.company.lower()}_{exp.title.lower()}"
                if key not in seen_exp:
                    seen_exp.add(key)
                    merged_exp.append(exp)
                    canonical.provenance.append(Provenance(field=f'experience[{len(merged_exp)-1}]', source=p.source_name, method='union_dedup'))
                    confidence_sum += p.trust_score
                    field_count += 1
        canonical.experience = merged_exp
        
        # Calculate overall confidence
        if field_count > 0:
            canonical.overall_confidence = round(confidence_sum / field_count, 3)

        return canonical
