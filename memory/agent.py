from mem0 import Memory
from dotenv import load_dotenv
from openai import OpenAI

import os
import json

load_dotenv()

config = {
    "vector_store": {
        "provider": "qdrant",
        "config": {
            "collection_name": "mem0_test",
            "host": "localhost",
            "port": 6333,
            "embedding_model_dims": 768,  # Change this according to your local model's dimensions
        },
    },
    "llm": {
        "provider": "openai",
        "config": {
            "model": "meta-llama/llama-3.1-70b-instruct",
            "temperature": 0,
            "max_tokens": 2000,
        },
    },
    "embedder": {
        "provider": "ollama",
        "config": {
            "model": "nomic-embed-text:latest",
            # Alternatively, you can use "snowflake-arctic-embed:latest"
            "ollama_base_url": "http://localhost:11434",
        },
    },
}

# Initialize Memory with the configuration
m = Memory.from_config(config)

client = OpenAI(api_key=os.getenv('OPENROUTER_API_KEY'), base_url='https://openrouter.ai/api/v1')

def call_llm(prompt):
    memories = m.search(prompt, user_id="shailesh")
    
    context = "\n".join(str(mem.get("memory")) for mem in memories.get('results'))
    
    # print(f"context: {context}")

    SYSTEM_PROMPT = f"""
            Here is the context about the user:
            {context}
        """

    response = client.chat.completions.create(
    model="openai/gpt-4o",
        messages= [
            {
            "role": "system",
            "content": SYSTEM_PROMPT
            },
            {
            "role": "user",
            "content": prompt
            }
        ]
    )
    return response.choices[0].message.content


conversation_history = []

while True:
    user_input = input("Enter: ")

    if user_input.lower() == 'exit':
        print("Exiting chat. Goodbye!")
        break # Exit the loop if the user types 'exit'
    
    llm_response = call_llm(user_input)
    
    conversation_history.append({"role":"user", "content": user_input })
    conversation_history.append({"role":"assistant", "content": llm_response })
    
    m.add(conversation_history, user_id = 'shailesh', metadata = {"category":"personal"})
    
    print(f"AI: {llm_response}")
    

