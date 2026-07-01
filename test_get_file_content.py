import os
from functions.get_file_content import get_file_content

lorem_dir = "calculator"
lorem_path = os.path.join(lorem_dir, "lorem.txt")
os.makedirs(lorem_dir, exist_ok=True)

with open(lorem_path, "w", encoding="utf-8") as f:
    f.write("lorem ipsum " * 1000)

result = get_file_content("calculator", "lorem.txt")
print(f"lorem.txt truncated: { '...file \"lorem.txt\" truncated' in result }")
print(f"lorem.txt length: {len(result)}")
print(f"lorem.txt truncated: {'truncated' in result}")

print("\n--- Other Tests ---")
print(get_file_content("calculator", "main.py"))
print(get_file_content("calculator", "pkg/calculator.py"))
print(get_file_content("calculator", "/bin/cat"))
print(get_file_content("calculator", "pkg/does_not_exist.py"))