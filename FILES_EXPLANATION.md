### The Big Picture: How Data Flows
Before looking at the code, it helps to visualize how your data travels through the files you just ran:

- main.py acts as the project controller, driving the whole process.

- It sends your raw files to loaders.py to get chopped into clean text strings.

- Those strings go to vector_store.py, which ships them to OpenAI to turn into math (vectors) and stores them locally in ChromaDB.

- When you ask a question, llm_chain.py queries ChromaDB, grabs the best matching text, and hands it to GPT-4o-mini to write your answer.

### File-by-File Breakdown
1. src/rag_app/config.py (The Gatekeeper)
What it does: It pulls your OPENAI_API_KEY out of your hidden .env file and loads it into Python's memory.

Why it's structured this way: If you accidentally delete your .env file or forget to paste your API key, this file crashes the app immediately with a loud error message (CRITICAL: OPENAI_API_KEY missing...). This stops your code from making broken API calls down the line.

2. src/rag_app/ingestion/loaders.py (The Shredder)
This file is broken into two distinct tasks: reading files and breaking them down.

load_file(): LLMs don't understand PDFs or file streams; they only understand raw strings. This function looks at the file extension. If it's a .txt, it reads it cleanly. If it's a .pdf, it uses pypdf to loop through every page, extract the text, and stitch it into one giant Python string.

chunk_text(): An LLM has a limit on how much text it can process at once (context window), and vector databases search better against small, focused paragraphs rather than whole books. This function splits your massive text string into a list of smaller text fragments (defaulting to 400 words each).

The Overlap: It includes a 50-word overlap. This ensures that if a critical sentence gets cut in half by a chunk boundary, the context is preserved in the next chunk.

3. src/rag_app/indexing/vector_store.py (The Brain/Storage)
This file interacts with ChromaDB, your local vector database.

get_chroma_collection(): This spins up a lightweight database right inside your project directory (data/chroma_db/). Crucially, we pass it OpenAI's text-embedding-3-small function. This tells Chroma: "Whenever I give you text, automatically send it to OpenAI behind the scenes, get back the mathematical embedding vector, and store it."

add_to_vector_store(): This takes your list of text chunks, attaches a unique ID to each one (e.g., my_document.pdf_chunk_0), and injects them into the database. Chroma handles the math and indexes them so they can be searched instantly later.

4. src/rag_app/generation/llm_chain.py (The Orchestrator & Speaker)
This is where the actual "Retrieval-Augmented Generation" happens. It contains the function run_rag_inference() which performs a three-step dance every time you type a question:

Retrieval: It takes your plain-text question (e.g., "What is the company's remote work policy?") and asks ChromaDB to find the top 3 closest matching chunks in your database. Chroma automatically converts your question into a vector, matches it geometrically against your stored documents, and hands you back the raw text of those 3 snippets.

Augmentation: It takes those 3 snippets and wraps them tightly into a strict prompt template (The system_prompt). It tells the LLM: "You are an elite research assistant. You are only allowed to use this text to answer. If it's not here, say 'I don't know'." This completely prevents the LLM from hallucinating or making things up using its general internet training data.

Generation: It ships that entire package (Prompt + Context + Question) to OpenAI's gpt-4o-mini via the API and returns the precise text response back to your terminal.

5. src/rag_app/main.py (The Conductor)
This ties all the independent pieces together into an application loop.

When you type python -m rag_app.main:

It boots up the database connection.

It scans your data/raw/ folder. If it finds new files, it feeds them to loaders.py, passes the resulting chunks to vector_store.py, and then deletes the raw file from the folder so you don't accidentally index it twice next time.

It opens up a while True: loop in your terminal, holding the application open and waiting for you to type a question. When you type something, it fires off llm_chain.py, prints the answer, and waits for your next question.