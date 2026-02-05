from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pathlib import Path
from langchain_qdrant import QdrantVectorStore
from langchain_ollama import OllamaEmbeddings


pdf_path = Path(__file__).parent /"book.pdf"

loader = PyPDFLoader(pdf_path)

## load pdf
docs = loader.load()

# print(docs[5].page_content)


## Chunking
text_splitter = RecursiveCharacterTextSplitter(
    chunk_size = 1000,
    chunk_overlap = 100
)

documents = text_splitter.split_documents(documents = docs)

# print(chunks)

embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    # base_url='http://192.168.0.200:11434',
    # api_key  = "ollama"
)

# vector = embeddings.embed_documents(documents)
# print(vector[:3])

doc_store = QdrantVectorStore.from_documents(
    documents, embeddings, url="http://localhost:6333", api_key="Test", collection_name="pdf_rag"
)



