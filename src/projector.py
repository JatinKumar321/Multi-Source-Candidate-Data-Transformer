from typing import Dict, Any, List
from src.schema import CanonicalProfile
import re

class Projector:
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.on_missing = self.config.get('on_missing', 'null') # 'null', 'omit', 'error'
        
    def _resolve_path(self, data: Any, path: str) -> Any:
        """Resolves a dotted path or list index, e.g. emails[0] or skills[].name"""
        parts = re.split(r'\.|(\[\d*\])', path)
        parts = [p for p in parts if p and p != '[]'] # simplify
        
        current = data
        for part in parts:
            if current is None:
                return None
            
            if part.startswith('[') and part.endswith(']'):
                # Handle array index
                if not isinstance(current, list):
                    return None
                
                idx_str = part[1:-1]
                if idx_str:
                    try:
                        idx = int(idx_str)
                        current = current[idx] if idx < len(current) else None
                    except ValueError:
                        return None
                else:
                    # '[]' means map over the array - we need special handling
                    # For simplicity in this assignment, we'll return the list and handle '.name' in the next loop
                    pass 
            elif isinstance(current, list):
                # Mapping over list
                try:
                    current = [getattr(c, part) if hasattr(c, part) else c.get(part) for c in current]
                except AttributeError:
                    return None
            elif hasattr(current, part):
                current = getattr(current, part)
            elif isinstance(current, dict) and part in current:
                current = current[part]
            else:
                return None
                
        return current

    def _apply_normalization(self, value: Any, normalizer_name: str) -> Any:
        if value is None:
            return value
            
        from src import normalizers
        if normalizer_name == 'E164':
            return normalizers.normalize_phone_e164(str(value))
        elif normalizer_name == 'canonical':
            if isinstance(value, list):
                return [normalizers.canonicalize_skill(str(v)) for v in value]
            return normalizers.canonicalize_skill(str(value))
            
        return value

    def project(self, profile: CanonicalProfile) -> Dict[str, Any]:
        output = {}
        
        for field_config in self.config.get('fields', []):
            out_path = field_config.get('path')
            from_path = field_config.get('from', out_path)
            req_type = field_config.get('type')
            is_required = field_config.get('required', False)
            normalizer = field_config.get('normalize')
            
            # Resolve value from canonical profile
            val = self._resolve_path(profile, from_path)
            
            # Apply normalizer
            if normalizer:
                val = self._apply_normalization(val, normalizer)
                
            # Convert Pydantic objects to dicts for JSON serialization
            if isinstance(val, list):
                val = [v.model_dump() if hasattr(v, 'model_dump') else (v.dict() if hasattr(v, 'dict') else v) for v in val]
            elif hasattr(val, 'model_dump'):
                val = val.model_dump()
            elif hasattr(val, 'dict'):
                val = val.dict()
                
            # Handle missing
            if val is None or (isinstance(val, list) and not val):
                if is_required and self.on_missing == 'error':
                    raise ValueError(f"Required field missing: {out_path} (from {from_path})")
                elif self.on_missing == 'omit':
                    continue
                else:
                    output[out_path] = None
            else:
                output[out_path] = val
                
        if self.config.get('include_confidence', False):
            output['overall_confidence'] = profile.overall_confidence
            output['provenance'] = [p.model_dump() if hasattr(p, 'model_dump') else p.dict() for p in profile.provenance]
            
        return output
