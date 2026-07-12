### Step 1: Virtual Environment Configuration

# Create environment

`python3 -m venv .venv`

# Activate it (Mac/Linux)

`source .venv/bin/activate`

# Activate it (Windows PowerShell)

`.venv\Scripts\Activate.ps1`

# Install requirements

`pip install -r requirements.txt`

### Step 2: Add Your Data

Drop any basic plain text file (.txt) or single/multi-page text-based PDF (.pdf) into the data/raw/ directory.

### Step 3: Run the Application

Execute the codebase via Python's module path flag (-m). This resolves the src/ reference structure perfectly without dependency resolution headaches:

- Run as one command: `export PYTHONPATH=src ; python3 -m rag_app.main`
