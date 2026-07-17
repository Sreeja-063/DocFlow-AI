'''from app.services.parser.pdf_parser import PDFParser
from app.services.hierarchy_builder.hierarchy_builder import HierarchyBuilder

parser = PDFParser("data/input/ct200_manual.pdf")

elements = parser.parse()

builder = HierarchyBuilder()

tree = builder.build(elements)

print(tree)'''