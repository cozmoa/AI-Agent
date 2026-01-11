from functions.run_python_file import run_python_file

def main():
    print("\n--- run main.py (no args) ---")
    print(run_python_file("calculator", "main.py"))

    print("\n--- run main.py with args ---")
    print(run_python_file("calculator", "main.py", ["3 + 5"]))

    print("\n--- run tests.py ---")
    print(run_python_file("calculator", "tests.py"))

    print("\n--- outside working directory ---")
    print(run_python_file("calculator", "../main.py"))

    print("\n--- nonexistent file ---")
    print(run_python_file("calculator", "nonexistent.py"))

    print("\n--- not a python file ---")
    print(run_python_file("calculator", "lorem.txt"))

if __name__ == "__main__":
    main()