from app.parser.tree_sitter_parser import parse_file

files = [
    "sample_code.py",
    "sample_code.java"
]

for file_path in files:

    result = parse_file(file_path)

    print("\nFile:", result["file"])
    print("Classes:", result["classes"])
    print("Functions:", result["functions"])
    print("Methods:", result["methods"])
    print("Syntax errors:", result.get("has_syntax_errors"))