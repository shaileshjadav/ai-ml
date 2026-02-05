from openai import OpenAI
from dotenv import load_dotenv
from neo4j import GraphDatabase
from dotenv import load_dotenv

import json
import os

load_dotenv()


client = OpenAI(api_key=os.getenv('OPENROUTER_API_KEY'), base_url='https://openrouter.ai/api/v1')

uri = os.getenv("NEO4J_URL")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")


driver = GraphDatabase.driver(uri, auth=(username, password))

schema = """Node properties are the following:
Customer {
    id: STRING,
    age: INTEGER,
    gender: STRING, (Female, Male)
    city: STRING
},
Order {
    id: STRING,
    date: DATE,
    total_amount: FLOAT,
    payment_method: STRING,
    device_type: STRING,
    session_duration: FLOAT,
    pages_viewed: INTEGER,
    is_returning: BOOLEAN,
    delivery_days: INTEGER,
    rating: FLOAT
},
Product {
    category: STRING (Home, ...)
},
PaymentMethod {
    name: STRING
},
Device {
    type: STRING
},
City {
    name: STRING
}

Relationship properties are the following:
PLACED { },
CONTAINS { quantity: INTEGER, unit_price: FLOAT, discount_amount: FLOAT, total_amount: FLOAT },
USES_PAYMENT { },
USES_DEVICE { },
LIVES_IN { },
DELIVERED_IN { delivery_days: INTEGER }

The relationships are the following:
(:Customer)-[:PLACED]->(:Order),
(:Order)-[:CONTAINS]->(:Product),
(:Order)-[:USES_PAYMENT]->(:PaymentMethod),
(:Order)-[:USES_DEVICE]->(:Device),
(:Customer)-[:LIVES_IN]->(:City),
(:Order)-[:DELIVERED_IN]->(:City)
"""

def generate_cypher_query(user_input):
    prompt = f"""
    You are an experienced and useful Python and Neo4j/Cypher developer.
    I have database for e commerge custore behaviour dataset.
    Here is the graph schema:
    {schema}

    Return ONLY a valid JSON object like this:
    {{
      "cypher": "MATCH (n) RETURN n LIMIT 5;"
    }}
    Question: {user_input}
    """
    print("LLM calling")
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    text = response.choices[0].message.content
    print(text)
    try:
        result = json.loads(text)
        return result["cypher"]
    except Exception:
        # fallback if not JSON
        return text
    
    

def run_cypher_query(cypher_query):
    with driver.session() as session:
        result = session.run(cypher_query)
        return [record.data() for record in result]


user_input = input("Enter:")

cypher_query = generate_cypher_query(user_input)
print("Generated Cypher:", cypher_query)

results = run_cypher_query(cypher_query)
print("Results:", results)
