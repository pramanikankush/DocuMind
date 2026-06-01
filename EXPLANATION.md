# Code Explanation - Docs RAG

## app.py

### 1. Chunking and Embedding
```python
def chunk_text(text, chunk_size=800):
    return [text[i:i+chunk_size] for i in range(0, len(text), chunk_size)]

def get_embeddings(texts):
    # calls genai.embed_content(model="models/text-embedding-004", ...)
```
- Text is split into fixed-size chunks of 800 characters.
- Each chunk is converted into a vector embedding using Google's `text-embedding-004` model.

### 2. FAISS Vector Database
```python
dimension = embeddings.shape[1]
index = faiss.IndexFlatL2(dimension)
index.add(embeddings)
```
- FAISS (Facebook AI Similarity Search) is used to store and search the vectors locally.
- `IndexFlatL2` measures the Euclidean distance between vectors to find the closest matches.

### 3. Retrieval and Generation
```python
D, I = st.session_state.vectors.search(query_embedding, 3)
context = "\n\n".join([st.session_state.chunks[idx] for idx in I[0]])
```
- When a user asks a question, the question is embedded.
- We search the FAISS index for the 3 most similar chunks.
- These chunks are passed to Gemini as "Context" to ground the answer.

### 4. Grounded Prompt
```python
prompt = f"Context:\n{context}\n\nAnswer only from context. Q: {query}"
```
- The prompt instructs Gemini to *only* answer using the provided context, reducing hallucinations.
