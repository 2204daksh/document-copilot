from pathlib import Path
from docling.document_converter import DocumentConverter

source_root = Path("../data/downloads")
target_root = Path("../data/markdown")
converter = DocumentConverter()

for source_file in sorted(source_root.rglob("*.htm")):
    target_file = (target_root / source_file.relative_to(source_root)).with_suffix(".md")
    target_file.parent.mkdir(parents=True, exist_ok=True)
    result = converter.convert(str(source_file))
    markdown_text = result.document.export_to_markdown()
    target_file.write_text(markdown_text, encoding="utf-8")
    print(f"converted {source_file} -> {target_file}")

print("done")
