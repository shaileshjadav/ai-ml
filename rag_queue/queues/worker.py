from langchain_qdrant import QdrantVectorStore
from langchain_ollama import OllamaEmbeddings
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os


load_dotenv()  

embeddings = OllamaEmbeddings(
    model="nomic-embed-text",
    # base_url='http://192.168.0.200:11434',
    # api_key  = "ollama"
)

doc_store = QdrantVectorStore.from_existing_collection(
    embedding=embeddings,
    collection_name="pdf_rag",
    url="http://localhost:6333",
    api_key="Test",
)

llm = ChatOpenAI(
    model="gpt-4o",
    temperature=0,
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_KEY")
)


def retrive_context(user_query:str):
    """Retrieve information to answer a query."""
    results = doc_store.similarity_search(query = user_query, k = 2)
    serialized = ""
    for result in results:
        serialized += f"\n\n Page Number: {result.metadata['page']}\nContent: {result.page_content}"
    return serialized

def chat_llm(context:str, user_query:str):
    """Chat with LLL"""
    response = llm.invoke([
        {
        "role":"system",
        "content":f"""You are a helpful assistant that help user to understand pdf docs. You are given context and based on that you will give answer for user query.
            Provide the page number(s) from the given context as a reference so the user can locate more details in the PDF.
            context: {context}
            """
    },
    {
        "role": "user",
        "content": user_query
    },
    
    ])
    return response 


def process_query(user_query:str):
    context = retrive_context(user_query=user_query)
    response = chat_llm(context=context, user_query=user_query)
    print(f"Resesponse from LLM 🤖: {response.content} ")
    return response.content

if __name__ == "__main__":
    import sys
    if len(sys.argv) < 2:
        print("Usage: python -m rag_queue.queues.worker <query>")
        sys.exit(1)
    q = " ".join(sys.argv[1:])
    print(process_query(q))