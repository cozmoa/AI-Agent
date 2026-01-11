from functions.get_file_content import get_file_content
from config import MAX_CHARS

def test_lorem_truncation():
    content = get_file_content("calculator", "lorem.txt")

    assert isinstance(content, str)

    assert len(content) > MAX_CHARS

    assert f'truncated at {MAX_CHARS} characters' in content


def main():
    test_lorem_truncation()
    print("✔ lorem.txt truncation test passed")

    print("\n--- main.py ---")
    print(get_file_content("calculator", "main.py"))

    print("\n--- pkg/calculator.py ---")
    print(get_file_content("calculator", "pkg/calculator.py"))

    print("\n--- /bin/cat (should error) ---")
    print(get_file_content("calculator", "/bin/cat"))

    print("\n--- pkg/does_not_exist.py (should error) ---")
    print(get_file_content("calculator", "pkg/does_not_exist.py"))


if __name__ == "__main__":
    main()