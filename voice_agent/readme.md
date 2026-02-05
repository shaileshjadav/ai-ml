## commands
- Setup venv
- Install venev if not in system
    `sudo apt install python3-venv`
 - Create venv
    `python3 -m venv .venv`
-  Activate venv (Ubuntu)
    `source .venv/bin/activate`

-  Activate venv (Windows)
    `.venv/Scripts/activate`

- RQ setup
- start worker
    `rq worker`

- Start app
   - `python3 -m rag_queue.main`

- Install pyaudio
`sudo apt-get install python-pyaudio python3-pyaudio`

## List of components
- Extracting text from PDF documents
- Chunking or Segmentation of text
- Embedding the text and Ingestion in Vectorstore
- Conversation using LLMs
- Processing parallely using RQ package



## Refs
- https://reference.langchain.com/python/integrations/langchain_openai/OpenAIEmbeddings/#langchain_openai.embeddings.OpenAIEmbeddings

- https://python-rq.org/docs/

- https://redis.io/blog/what-is-valkey/

