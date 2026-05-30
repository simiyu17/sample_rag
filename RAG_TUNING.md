1. Changing Chunk Size and Overlap (Retrieval)
In your loaders.py, we set a hardcoded chunk size of 400 words with a 50-word overlap.

The Problem: If chunks are too small, the LLM loses the broader context of the paragraph. If chunks are too large, you inject irrelevant "noise" into the prompt, and you can't fit as many distinct matching pieces into the LLM context window.

The Fix: Experiment with sizes like 200, 500, or 1000 tokens. Also, switch from a simple "word splitter" to a Recursive Character Text Splitter, which tries to split by paragraphs first, then sentences, keeping semantic ideas intact.

💰 Billing Impact: Neutral to Slightly Higher. Changing chunk size doesn't cost anything internally. However, if larger chunks mean your top-3 retrieved results contain significantly more words, you will send more input tokens to OpenAI during the generation phase, slightly increasing your LLM billing.

2. Optimizing "Top-K" / n_results (Retrieval)
In your llm_chain.py, we set n_results=3, meaning ChromaDB pulls the top 3 closest matching chunks.

The Problem: If the answer to a user's question is scattered across 5 different pages in your PDF, pulling only 3 chunks means the LLM will miss critical information. If you pull too many (e.g., n_results=10), the LLM gets overwhelmed, a phenomenon known as "lost in the middle."

The Fix: Tune this number based on your data density. Usually, n_results=4 or 5 is a sweet spot for simple text documents.

💰 Billing Impact: Higher. Every extra chunk you pass to the LLM increases your input token count. If 1 chunk is roughly 500 tokens, moving from n_results=3 (1,500 tokens) to n_results=6 (3,000 tokens) doubles the cost of the input portion of that specific API call.

3. Switching Embedding Models (Retrieval)
Right now, you are using text-embedding-3-small in your vector_store.py.

The Problem: Small embedding models are incredibly fast and cheap, but they might struggle to find the subtle semantic mathematical relationships in highly complex or technical text.

The Fix: Upgrade to OpenAI's text-embedding-3-large. It captures much deeper semantic meaning, resulting in better search accuracy.

💰 Billing Impact: Higher (But negligible). OpenAI charges for embedding generation when you ingest documents. text-embedding-3-large costs slightly more than text-embedding-3-small, but because embeddings are incredibly cheap to begin with, this will likely only add pennies to your bill unless you are processing millions of pages.
(Note: You will have to wipe your Chroma database and re-ingest your documents if you change embedding models, as old vectors cannot be compared with new ones).

4. Upgrading or Downgrading the LLM (Generation)
Currently, your app uses gpt-4o-mini.

The Problem: gpt-4o-mini is blazing fast and highly capable, but for incredibly dense logic, complex reasoning over disjointed facts, or strict compliance with formatting instructions, it can occasionally trip up.

The Fix: Switch the model parameter to the flagship gpt-4o for complex reasoning tasks, or use a model highly optimized for reasoning like o1-mini if you are asking it to synthesize complex logic from your documents.

💰 Billing Impact: Massively Higher. The model selection is the #1 driver of your API bill. Flagship models like gpt-4o can be 10x to 20x more expensive per token than gpt-4o-mini.

5. Improving System Prompts (Generation)
Your prompt in llm_chain.py explicitly tells the AI how to act.

The Problem: A generic prompt leads to generic answers. If your user asks for a summary, but your prompt tells the AI to give short answers, accuracy drops from the user's perspective.

The Fix: Implement techniques like Few-Shot Prompting (giving the LLM 2 or 3 examples of a "perfect" answer inside the system prompt) or forcing the LLM to write out its reasoning step-by-step before answering.

💰 Billing Impact: Slightly Higher. Adding examples or forcing the LLM to explain its reasoning increases both input tokens (for the examples) and output tokens (for the reasoning chain).