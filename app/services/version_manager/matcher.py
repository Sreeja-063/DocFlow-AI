from typing import List, Dict, Any, Optional, Tuple
from difflib import SequenceMatcher

def similarity(a: str, b: str) -> float:
    """Return a similarity ratio between two strings."""
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()

def match_sections(
    sections_v1: List[Dict[str, Any]],
    sections_v2: List[Dict[str, Any]],
    threshold: float = 0.8
) -> List[Dict[str, Any]]:
    """
    Match sections between two versions.
    Returns a list of match records with:
      - v1_id, v2_id (or None if unmatched)
      - similarity score
      - status: 'matched', 'orphaned' (v1 only), 'new' (v2 only)
    """
    matches = []
    
    # For each section in v1, find best match in v2
    for s1 in sections_v1:
        best_match = None
        best_score = 0.0
        for s2 in sections_v2:
            score = similarity(s1["heading"], s2["heading"])
            if score > best_score:
                best_score = score
                best_match = s2
        if best_match and best_score >= threshold:
            matches.append({
                "v1_id": s1["id"],
                "v2_id": best_match["id"],
                "similarity": best_score,
                "status": "matched"
            })
        else:
            matches.append({
                "v1_id": s1["id"],
                "v2_id": None,
                "similarity": 0.0,
                "status": "orphaned"
            })
    
    # Find sections in v2 that are new (not matched)
    matched_v2_ids = {m["v2_id"] for m in matches if m["v2_id"] is not None}
    for s2 in sections_v2:
        if s2["id"] not in matched_v2_ids:
            matches.append({
                "v1_id": None,
                "v2_id": s2["id"],
                "similarity": 0.0,
                "status": "new"
            })
    
    return matches

def compare_hashes(v1_section: Dict, v2_section: Dict) -> bool:
    """Return True if hashes are different (i.e., content changed)."""
    return v1_section.get("content_hash") != v2_section.get("content_hash")