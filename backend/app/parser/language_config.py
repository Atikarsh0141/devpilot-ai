from tree_sitter import Language

import tree_sitter_python
import tree_sitter_java

LANGUAGE_CONFIG = {
    ".py": Language(tree_sitter_python.language()),
    ".java": Language(tree_sitter_java.language()),
}

def get_language(file_extension: str):
    return LANGUAGE_CONFIG.get(file_extension.lower())