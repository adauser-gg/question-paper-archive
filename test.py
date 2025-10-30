import os
from flask import Flask

app = Flask(__name__)

# --- We will build the path and try to create it ---
script_dir = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(script_dir, "templates")
test_file_path = os.path.join(template_dir, "test_page.html")
test_content = "<h1>It works!</h1>"


@app.route("/")
def home_test():
    print("\n--- FILE CREATION TEST ---")

    try:
        # 1. Try to create the 'templates' folder
        print(f"Checking for folder: {template_dir}")
        os.makedirs(template_dir, exist_ok=True)
        print("... Folder exists or was created.")

        # 2. Try to create and write to a new file
        print(f"Creating test file: {test_file_path}")
        with open(test_file_path, "w", encoding="utf-8") as f:
            f.write(test_content)
        print("... Test file created and written.")

        # 3. Try to read the file we just created
        print(f"Reading back test file...")
        with open(test_file_path, "r", encoding="utf-8") as f:
            read_content = f.read()
        print("... File read back successfully.")

        if read_content == test_content:
            print("\n--- TEST PASSED! ---")
            print("Python can successfully create and read files in the templates folder.")
            return read_content
        else:
            return "TEST FAILED: Read content does not match."

    except Exception as e:
        print("\n!!!!!!!!!!    TEST FAILED    !!!!!!!!!!")
        print("Here is the EXACT error from Python:")
        print(f"ERROR TYPE: {type(e)}")
        print(f"ERROR DETAILS: {e}")
        print("!!!!!!!!!!  END OF ERROR  !!!!!!!!!!\n")

        return f"PYTHON FAILED TO CREATE OR READ THE FILE. See terminal for the exact error."


if __name__ == "__main__":
    app.run(port=5001, debug=True)