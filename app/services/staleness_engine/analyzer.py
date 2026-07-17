'''import difflib
import logging
from typing import Dict, Any, List, Optional, Set
from datetime import datetime

logger = logging.getLogger(__name__)

class StalenessEngine:
    """
    Evaluates QA test cases against a version diff report.
    Matches test cases to sections via path and content_hash.
    """

    def analyze(
        self,
        version_diff: Dict[str, List[Dict[str, Any]]],
        test_cases: List[Dict[str, Any]]
    ) -> Dict[str, List[Dict[str, Any]]]:
        """
        Analyzes a list of test cases against a version diff report.

        Args:
            version_diff: The output from VersionManager.compare()
                          Expects keys: "added", "removed", "modified", "unchanged"
                          Each item should have "path" and optionally "hash_old"/"hash_new"/"text_old"/"text_new".
            test_cases: List of test case dicts from MongoDB.
                        Must contain "section_path" and "source_hash".

        Returns:
            Dict with keys: "valid", "stale", "orphaned"
        """
        # Build lookup maps for O(1) access
        modified_map = {
            item["path"]: item for item in version_diff.get("modified", [])
        }
        removed_set = {
            item["path"] for item in version_diff.get("removed", [])
        }
        added_set = {
            item["path"] for item in version_diff.get("added", [])
        }
        # Unchanged list (we use this to double-check validity)
        unchanged_set = {
            item["path"] for item in version_diff.get("unchanged", [])
        }

        report = {
            "valid": [],
            "stale": [],
            "orphaned": []
        }

        for tc in test_cases:
            # Extract the unique section path stored at generation time
            section_path = tc.get("section_path", tc.get("section", ""))
            source_hash = tc.get("source_hash", "")
            
            # Handle edge case: If we can't match, mark as orphaned (safety)
            if not section_path:
                report["orphaned"].append({
                    **tc,
                    "reason": "No section path referenced in test case.",
                    "status": "orphaned"
                })
                continue

            # 1. Check if the section was REMOVED in the new version
            if section_path in removed_set:
                report["orphaned"].append({
                    **tc,
                    "status": "orphaned",
                    "reason": "The section was removed in the latest document version.",
                    "diff": {
                        "deleted_section": section_path
                    }
                })
                continue

            # 2. Check if the section was MODIFIED
            if section_path in modified_map:
                diff_item = modified_map[section_path]
                old_hash = diff_item.get("hash_old", "")
                new_hash = diff_item.get("hash_new", "")

                # Double-check: did the actual hash change? (Safety net)
                if source_hash and source_hash == new_hash:
                    # Rare case: modified in structure but text identical? Treat as valid.
                    report["valid"].append({
                        **tc,
                        "status": "valid",
                        "reason": "Structure changed but content hash unchanged."
                    })
                else:
                    # GENERATE THE LIGHTWEIGHT DIFF SUMMARY (Architecture requirement)
                    diff_summary = self._generate_diff_summary(
                        diff_item.get("text_old", ""),
                        diff_item.get("text_new", "")
                    )
                    
                    report["stale"].append({
                        **tc,
                        "status": "stale",
                        "reason": "Section content has changed.",
                        "diff": {
                            "old_hash": old_hash,
                            "new_hash": new_hash,
                            "summary": diff_summary.get("summary", "Content modified"),
                            "diff_lines": diff_summary.get("diff_lines", [])
                        }
                    })
                continue

            # 3. Check if it's valid (unchanged)
            if section_path in unchanged_set or section_path in added_set:
                # Added sections don't have old tests, so they shouldn't be here.
                # But if they are, they are "valid" in the sense they didn't change.
                report["valid"].append({
                    **tc,
                    "status": "valid",
                    "reason": "Section remains unchanged."
                })
                continue

            # 4. Fallback: Section exists but wasn't in any diff list? (Shouldn't happen, but safety)
            # This means the version diff didn't mention this path. Treat as valid.
            report["valid"].append({
                **tc,
                "status": "valid",
                "reason": "Section found but not flagged in diff (assuming unchanged)."
            })

        return report

    # ---------------------------------------------------------------

    def _generate_diff_summary(self, old_text: str, new_text: str) -> Dict[str, Any]:
        """
        Creates a lightweight, readable diff summary for the staleness report.
        Uses difflib to show unified diff lines (capped at 10 lines).
        """
        if not old_text and not new_text:
            return {"summary": "No content to compare."}

        if not old_text:
            return {"summary": "New content added to section."}

        if not new_text:
            return {"summary": "Content was removed from section."}

        # Normalize and split lines for comparison
        old_lines = old_text.strip().splitlines()
        new_lines = new_text.strip().splitlines()

        diff = difflib.unified_diff(
            old_lines, 
            new_lines,
            fromfile='Version Old',
            tofile='Version New',
            lineterm='',
            n=3  # Context lines
        )
        diff_lines = list(diff)

        # Build a human-readable summary
        if not diff_lines:
            return {"summary": "No visible difference (hash mismatch due to whitespace?)."}
        
        # Count removals/additions
        removals = sum(1 for line in diff_lines if line.startswith('-') and not line.startswith('---'))
        additions = sum(1 for line in diff_lines if line.startswith('+') and not line.startswith('+++'))
        
        summary = f"Diff found: {removals} line(s) removed, {additions} line(s) added."

        # Cap diff lines to 15 for performance
        if len(diff_lines) > 15:
            diff_lines = diff_lines[:15] + ["... (truncated)"]

        return {
            "summary": summary,
            "diff_lines": diff_lines,
            "lines_removed": removals,
            "lines_added": additions
        }

    # ---------------------------------------------------------------

    def batch_update_mongo_statuses(
        self, 
        mongo_crud, 
        report: Dict[str, List[Dict[str, Any]]]
    ):
        """
        Applies the staleness report directly to MongoDB.
        This is called when a new version is ingested (caching the staleness).
        """
        updated_count = 0
        for status in ["valid", "stale", "orphaned"]:
            for tc in report.get(status, []):
                test_case_id = tc.get("_id") or tc.get("id")
                if test_case_id:
                    # Update the status and reason in the database
                    mongo_crud.update_test_case_status(
                        test_case_id,
                        status=status,
                        reason=tc.get("reason"),
                        diff=tc.get("diff")
                    )
                    updated_count += 1
        logger.info(f"Batch updated {updated_count} test cases with staleness status.")
        return {"updated": updated_count}'''