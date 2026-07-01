import os
from functions.run_python_file import run_python

def run_tests():
    working_dir = "calculator"
    
    test_cases = [
        ("main.py", None),
        ("main.py", ["3", "+", "5"]),
        ("tests.py", None),
        ("../main.py", None),
        ("nonexistent.py", None),
        ("lorem.txt", None)
    ]

    print("--- Running Python Execution Test Cases ---")
    for path, args in test_cases:
        print(f"Testing File: {path} | Args: {args}")
        result = run_python(working_dir, path, args)
        print(f"Result:\n{result}")
        print("-" * 40)

if __name__ == "__main__":
    run_tests()