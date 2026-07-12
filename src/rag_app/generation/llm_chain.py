from openai import OpenAI

def run_rag_inference(query: str, collection, api_key: str) -> str:
    """Retrieves chunks from DB, compiles the prompt, and gets an answer from OpenAI."""
    client = OpenAI(api_key=api_key)
    
    # 1. Query Vector Store (Chroma handles embedding the query text automatically)
    results = collection.query(query_texts=[query], n_results=3)
    
    # Check if results exist
    if not results or not results.get('documents') or not results['documents'][0]:
        return "No relevant context found in database to answer this question."
        
    retrieved_context = "\n\n".join(results['documents'][0])
    
    # 2. Structure System Instructions with Context Boundaries
    system_prompt = (
        "You are an elite research assistant. Answer the user's question using ONLY "
        "the provided context snippets below. Synthesize and rephrase the information "
        "in your own words — do NOT copy sentences verbatim from the context. "
        "Combine related points into a coherent, natural-sounding answer while "
        "preserving the original meaning and all factual details. "
        "If the context does not contain the answer, respond clearly with: "
        "'I cannot find the answer within the uploaded docs.'\n\n"
        f"CONTEXT:\n{retrieved_context}"
    )
    
    # 3. Call Chat Completions API
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ],
        temperature=0.4
    )
    
    return response.choices[0].message.content