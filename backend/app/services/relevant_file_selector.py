
import re

from pathlib import Path

from app.parser.tree_sitter_parser import parse_file


SUPPORTED_EXTENSIONS = {".py", ".java"}

IGNORED_DIRECTORIES = {
    "venv",
    ".venv",
    "__pycache__",
    "node_modules",
    ".git",
    "target",
    "build",
    "dist"
}


def tokenize(text: str):
    """
    Convert text into lowercase keywords.
    """

    return set(
        re.findall(r"[a-zA-Z_][a-zA-Z0-9_]*", text.lower())
    )


def select_relevant_files(
    repository_path: str,
    task: str,
    limit: int = 10
):
    """
    Find files relevant to a user's task.

    Uses:
    - File names
    - Class names
    - Function names
    - Method names
    - Source code keywords
    """

    root = Path(repository_path).resolve()

    if not root.is_dir():
        raise ValueError("Repository directory does not exist")

    task_keywords = tokenize(task)

    if not task_keywords:
        return []

    results = []

    for file_path in root.rglob("*"):

        # Skip directories and unsupported files
        if not file_path.is_file():
            continue

        if file_path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue

        # Ignore generated and dependency directories
        if any(
            part in IGNORED_DIRECTORIES
            for part in file_path.relative_to(root).parts
        ):
            continue

        try:
            relative_path = file_path.relative_to(root)

            parsed = parse_file(str(file_path))

            if parsed.get("error"):
                continue

            source_code = file_path.read_text(
                encoding="utf-8",
                errors="replace"
            )

            file_name = file_path.stem

            class_names = parsed["classes"]
            function_names = parsed["functions"]
            method_names = parsed["methods"]

            # Collect searchable information
            searchable_text = " ".join([
                str(relative_path),
                file_name,
                " ".join(class_names),
                " ".join(function_names),
                " ".join(method_names),
                source_code
            ])

            file_keywords = tokenize(searchable_text)

            matched_keywords = task_keywords.intersection(
                file_keywords
            )

            if not matched_keywords:
                continue

            # Calculate relevance score
            score = 0
            reasons = []

            filename_matches = task_keywords.intersection(
                tokenize(file_name)
            )

            symbol_matches = task_keywords.intersection(
                tokenize(
                    " ".join(
                        class_names + function_names + method_names
                    )
                )
            )

            code_matches = task_keywords.intersection(
                tokenize(source_code)
            )

            if filename_matches:
                score += 5
                reasons.append("Relevant file name")

            if symbol_matches:
                score += 10
                reasons.append("Matching class or function names")

            if code_matches:
                score += min(len(code_matches) * 2, 10)
                reasons.append("Matching code keywords")

            results.append({
                "file": str(relative_path),
                "score": score,
                "matched_keywords": sorted(matched_keywords),
                "classes": class_names,
                "functions": function_names,
                "methods": method_names,
                "reasons": reasons
            })

        except (OSError, ValueError):
            continue

    results.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    return results[:limit]
