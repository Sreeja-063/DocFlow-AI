'''import os
import sys

sys.path.append(os.getcwd())

from app.services.parser.pdf_parser import PDFParser
from app.services.hierarchy_builder.hierarchy_builder import HierarchyBuilder
from app.services.version_manager.version_manager import VersionManager
from app.services.staleness_engine.analyzer import StalenessEngine


# Parse Version 1
parser_v1 = PDFParser("data/input/ct200_manual.pdf")
elements_v1 = parser_v1.parse()
tree_v1 = HierarchyBuilder().build(elements_v1)

# Parse Version 2
parser_v2 = PDFParser("data/input/ct200_manual_v2.pdf")
elements_v2 = parser_v2.parse()
tree_v2 = HierarchyBuilder().build(elements_v2)

# Compare versions
version_manager = VersionManager()
diff = version_manager.compare(tree_v1, tree_v2)

# Create sample test cases
sample_test_cases = [
    {
        "id": "TC-001",
        "title": "Verify Error Codes",
        "section_path": "7. Troubleshooting > 7.1 Error Codes",
        "source_hash": ""
    },
    {
        "id": "TC-002",
        "title": "Verify Battery",
        "section_path": "2. Physical and Electrical",
        "source_hash": ""
    }
]

# Analyze staleness
engine = StalenessEngine()
report = engine.analyze(diff, sample_test_cases)

print("\n========== STALENESS REPORT ==========")
print(f"Valid      : {len(report['valid'])}")
print(f"Stale      : {len(report['stale'])}")
print(f"Orphaned   : {len(report['orphaned'])}")

print("\n----- STALE TEST CASES -----")
for tc in report["stale"]:
    print(tc["title"])
    print(tc["reason"])
    print()

print("\n----- ORPHANED TEST CASES -----")
for tc in report["orphaned"]:
    print(tc["title"])
    print(tc["reason"])'''