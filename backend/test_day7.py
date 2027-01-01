
import sys

from pathlib import Path

from app.parser.tree_sitter_parser import parse_file
from app.services.relevant_file_selector import select_relevant_files


def main():

    if len(sys.argv) < 3:
        print(
            'Usage: py test_day7.py "REPOSITORY_PATH" "YOUR TASK"'
        )
        return

    repository_path = sys.argv[1]
    task = sys.argv[2]

    print("\n========== DEV PILOT AI DAY 7 ==========")

    print("\nTASK:")
    print(task)

    print("\n========== RELEVANT FILES ==========")

    results = select_relevant_files(
        repository_path=repository_path,
        task=task,
        limit=10
    )

    if not results:
        print("No relevant files found.")
        return

    for index, result in enumerate(results, start=1):

        print(f"\n{index}. File: {result['file']}")
        print("Score:", result["score"])
        print("Matched keywords:", result["matched_keywords"])
        print("Classes:", result["classes"])
        print("Functions:", result["functions"])
        print("Methods:", result["methods"])
        print("Reasons:", result["reasons"])

    print("\n========== DAY 7 COMPLETED ==========")


if __name__ == "__main__":
    main()
