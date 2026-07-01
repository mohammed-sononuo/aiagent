import os
from functions.write_file import write_file

def run_tests():
    working_dir = "calculator"
    if not os.path.exists(working_dir):
        os.makedirs(working_dir)

    test_cases = [
        ("lorem.txt", "wait, this isn't lorem ipsum"),
        ("pkg/morelorem.txt", "lorem ipsum dolor sit amet"),
        ("/tmp/temp.txt", "this should not be allowed")
    ]

    print("--- Running Test Cases ---")
    for path, content in test_cases:
        result = write_file(working_dir, path, content)
        print(f"Testing path: {path}")
        print(f"Result: {result}")
        print("-" * 30)

if __name__ == "__main__":
    run_tests()