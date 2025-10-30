import os
import datetime
import uuid
from flask import Flask, render_template, request

# --- SUPABASE IMPORTS ---
from supabase import create_client, Client

# ----------------------------

# --- SUPABASE INITIALIZATION ---
# Make sure your keys are correct here
# --- SUPABASE INITIALIZATION ---
# Get the keys from the hosting environment's variables
SUPABASE_URL = os.environ.get("SUPABASE_URL")
SUPABASE_KEY = os.environ.get("SUPABASE_KEY")

# Check if the keys are missing
if not SUPABASE_URL or not SUPABASE_KEY:
    print("!!! ERROR: SUPABASE_URL or SUPABASE_KEY not set in environment.")
    # In a real app, you'd stop here

supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# ---------------------------------

# --- Flask Configuration ---
script_directory = os.path.dirname(os.path.abspath(__file__))
template_dir = os.path.join(script_directory, "templates")
app = Flask(__name__, template_folder=template_dir)


# -------------------------

# --- Utility Function to get years ---
def get_years_list():
    start_year = 2023
    current_year = datetime.datetime.now().year
    return list(range(current_year, start_year - 1, -1))


# --- Route 1: The NEW Homepage (GET request) ---
@app.route("/")
def home():
    # This just serves our new home.html
    return render_template("home.html")


# --- Route 2: The UPLOAD PAGE (GET request) ---
@app.route("/upload-page")
def upload_page():
    # This serves the upload form
    return render_template("upload_page.html", years=get_years_list())


# --- Route 3: The Upload Handler (POST request) ---
@app.route("/upload", methods=["POST"])
def handle_upload():
    subject = request.form.get("subject")
    exam_type = request.form.get("exam_type")
    year = request.form.get("year")
    uploaded_file = request.files.get("file")

    if not uploaded_file:
        return "Error: No file was uploaded."

    try:
        original_filename = uploaded_file.filename
        unique_filename = f"{uuid.uuid4()}_{original_filename}"

        print(f"Uploading file to Supabase: {unique_filename}")

        uploaded_file.seek(0)
        file_bytes = uploaded_file.read()

        supabase.storage.from_("papers").upload(
            f"public/{unique_filename}",
            file_bytes,
            {"contentType": uploaded_file.content_type}
        )

        public_url = supabase.storage.from_("papers").get_public_url(f"public/{unique_filename}")
        print(f"File uploaded successfully. URL: {public_url}")

        paper_data = {
            'subject': subject,
            'exam_type': exam_type,
            'year': int(year),
            'file_url': public_url,
            'original_filename': original_filename
        }

        supabase.table('papers').insert(paper_data).execute()

        print("Details saved to database.")

        return "<p>Success! File uploaded.</p><a href='/'>Back to Home</a>"

    except Exception as e:
        print(f"--- AN ERROR OCCURRED ---")
        print(e)
        return "An error occurred during the upload. Please check the console."


# --- Route 4: The SEARCH Page (GET request) ---
# --- THIS FUNCTION IS NOW FIXED ---
@app.route("/search", methods=["GET"])
def search():
    # 1. Get the search terms from the form (from the URL)
    search_subject = request.args.get("subject")
    search_exam_type = request.args.get("exam_type")
    search_year = request.args.get("year")

    # Start with an empty list for the papers
    papers_data = []

    # --- NEW LOGIC ---
    # Only run a query IF the user has submitted the form.
    # We check if 'request.args' (the URL parameters) is not empty.
    if request.args:
        # 2. Start building the Supabase query
        query = supabase.table("papers").select("*")

        # 3. Add filters ONLY if the user provided them
        # (An empty string is "falsy", so this check works)
        if search_subject:
            query = query.eq("subject", search_subject)

        if search_exam_type:
            query = query.eq("exam_type", search_exam_type)

        if search_year:
            query = query.eq("year", int(search_year))

        # 4. Execute the query and get the data
        response = query.order("year", desc=True).execute()
        papers_data = response.data

    # 5. Render the page.
    # If no search was run, papers_data will be [] and
    # the "{% if papers %}" block in the HTML will be false.
    return render_template(
        "search.html",
        papers=papers_data,
        years=get_years_list()
    )


# ------------------------------------


# --- This is the part that starts the server ---
