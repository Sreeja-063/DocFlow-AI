'''from app.services.hierarchy_builder.hierarchy_builder import HierarchyBuilder
from app.services.version_manager.version_manager import VersionManager
from app.services.parser.pdf_parser import PDFParser

# Parse V1
parser1 = PDFParser("data/input/ct200_manual.pdf")
elements1 = parser1.parse()
tree1 = HierarchyBuilder().build(elements1)

# Parse V2
parser2 = PDFParser("data/input/ct200_manual_v2.pdf")
elements2 = parser2.parse()
tree2 = HierarchyBuilder().build(elements2)

# Compare
matcher = VersionManager()
result = matcher.compare(tree1, tree2)

# Print results
print(f"Added: {len(result['added'])}")
print(f"Removed: {len(result['removed'])}")
print(f"Modified: {len(result['modified'])}")
print(f"Unchanged: {len(result['unchanged'])}")

# Check if both 7.1 duplicates are present
all_paths = [item['path'] for item in result['unchanged'] + result['modified']]
print("\nPath containing '7.1':")
for p in all_paths:
    if "7.1" in p:
        print(f"  {p}")
# Expected: TWO separate entries with different parent paths!'''