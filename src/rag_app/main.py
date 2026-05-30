import os
import sys
from rag_app.config import OPENAI_API_KEY
from rag_app.ingestion.loaders import load_file, chunk_text
from rag_app.indexing.vector_store import get_chroma_collection, add_to_vector_store
from rag_app.generation.llm_chain import run_rag_inference

def main():
    collection_name = "my_knowledge_base"
    raw_data_dir = "./data/raw"
    
    # Initialize Vector DB
    print("[1/4] Connecting to local Chroma Vector DB...")
    collection = get_chroma_collection(collection_name, OPENAI_API_KEY)
    
    # Run Ingestion Check
    raw_files = [f for f in os.listdir(raw_data_dir) if f.endswith(('.txt', '.pdf'))]
    
    if not raw_files and collection.count() == 0:
        print(f"\nYour '{raw_data_dir}' folder is empty!")
        print("Please drop some .txt or .pdf files into it and re-run.")
        sys.exit(0)
        
    if raw_files:
        print(f"[2/4] Found {len(raw_files)} documents. Processing ingestion pipeline...")
        for filename in raw_files:
            file_path = os.path.join(raw_data_dir, filename)
            
            print(f" -> Parsing and Chunking: {filename}")
            full_text = load_file(file_path)
            chunks = chunk_text(full_text)
            
            print(f" -> Indexing {len(chunks)} fragments into Vector Database...")
            add_to_vector_store(collection, chunks, filename)
            
            # Clean up/move processed file so you don't double-index next run
            os.remove(file_path)
        print(" Processing Complete. Knowledge store updated successfully.")
    else:
        print("[2/4] No new data files detected. Ready to query existing index database.")

    # Interaction Loop
    print(f"\n[3/4] Ready! Database currently holds {collection.count()} text chunks.")
    print("-" * 50)
    
    while True:
        try:
            query = input("\nAsk something about your docs (or type 'exit' to quit): ")
            if query.strip().lower() == 'exit':
                break
            if not query.strip():
                continue
                
            print("[4/4] Executing Semantic Search & Generation...")
            answer = run_rag_inference(query, collection, OPENAI_API_KEY)
            print(f"\nRESPONSE:\n{answer}")
            print("-" * 50)
        except KeyboardInterrupt:
            break

if __name__ == "__main__":
    main()