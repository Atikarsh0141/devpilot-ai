
from pathlib import Path

from tree_sitter import Parser
from app.parser.language_config import get_language


CLASS_TYPES = {
    "class_definition",
    "class_declaration",
    "abstract_class_declaration",
    "interface_declaration",
    "enum_declaration",
}

FUNCTION_TYPES = {
    "function_definition",
    "function_declaration",
    "generator_function_declaration",
}

METHOD_TYPES = {
    "method_declaration",
    "constructor_declaration",
    "method_definition",
}


def extract_node_text(node, source_code: bytes):
    return source_code[node.start_byte:node.end_byte].decode(
        "utf-8", errors="replace"
    )


def parse_file(file_path: str):
    path = Path(file_path)
    language = get_language(path.suffix)

    if language is None:
        return {
            "file": path.name,
            "language": "unsupported",
            "classes": [],
            "functions": [],
            "methods": [],
            "error": "Unsupported file type",
        }

    try:
        source_code = path.read_bytes()

        if len(source_code) > 2 * 1024 * 1024:
            raise ValueError("File exceeds 2 MB parsing limit")

        parser = Parser()
        parser.language = language

        tree = parser.parse(source_code)
        root_node = tree.root_node

        classes = []
        functions = []
        methods = []

        def traverse(node, inside_class=False):
            is_class = node.type in CLASS_TYPES

            if is_class:
                name_node = node.child_by_field_name("name")
                if name_node:
                    classes.append(
                        extract_node_text(name_node, source_code)
                    )

            elif node.type in FUNCTION_TYPES:
                name_node = node.child_by_field_name("name")
                if name_node:
                    name = extract_node_text(name_node, source_code)

                    if inside_class:
                        methods.append(name)
                    else:
                        functions.append(name)

            elif node.type in METHOD_TYPES:
                name_node = node.child_by_field_name("name")
                if name_node:
                    methods.append(
                        extract_node_text(name_node, source_code)
                    )

            # Detect arrow functions and function expressions
            # assigned to variables.
            elif node.type == "variable_declarator":
                value_node = node.child_by_field_name("value")
                name_node = node.child_by_field_name("name")

                if (
                    value_node
                    and name_node
                    and value_node.type in {
                        "arrow_function",
                        "function_expression",
                    }
                ):
                    name = extract_node_text(name_node, source_code)

                    if inside_class:
                        methods.append(name)
                    else:
                        functions.append(name)

            for child in node.children:
                traverse(child, inside_class or is_class)

        traverse(root_node)

        return {
            "file": path.name,
            "language": path.suffix.lower(),
            "classes": sorted(set(classes)),
            "functions": sorted(set(functions)),
            "methods": sorted(set(methods)),
            "has_syntax_errors": root_node.has_error,
            "error": None,
        }

    except (OSError, ValueError) as error:
        return {
            "file": path.name,
            "language": path.suffix.lower(),
            "classes": [],
            "functions": [],
            "methods": [],
            "error": str(error),
        }
