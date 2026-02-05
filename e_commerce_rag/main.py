import pandas as pd
from neo4j import GraphDatabase
from dotenv import load_dotenv

import os

load_dotenv()

# Read CSV file
df = pd.read_csv("ecommerce_customer_behavior_dataset.csv")

# # Display first 5 rows
# print(df.head())
uri = os.getenv("NEO4J_URL")
username = os.getenv("NEO4J_USERNAME")
password = os.getenv("NEO4J_PASSWORD")


driver = GraphDatabase.driver(uri, auth=(username, password))


def insert_order(tx, row):
    query = """
    MERGE (c:Customer {id: $Customer_ID})
      ON CREATE SET c.age = $Age, c.gender = $Gender, c.city = $City

    MERGE (p:Product {category: $Product_Category})
    
    CREATE (o:Order {
        id: $Order_ID,
        date: $Date,
        total_amount: $Total_Amount,
        payment_method: $Payment_Method,
        device_type: $Device_Type,
        session_duration: $Session_Duration_Minutes,
        pages_viewed: $Pages_Viewed,
        is_returning: $Is_Returning_Customer,
        delivery_days: $Delivery_Time_Days,
        rating: $Customer_Rating
    })
    
    MERGE (c)-[:PLACED]->(o)
    MERGE (o)-[:CONTAINS]->(p)
    """
    tx.run(query, **row.to_dict())

# Write data
def insert_order(tx, row):
    query = """
    MERGE (c:Customer {id: $Customer_ID})
      ON CREATE SET c.age = $Age, c.gender = $Gender, c.city = $City

    MERGE (p:Product {category: $Product_Category})
    
    CREATE (o:Order {
        id: $Order_ID,
        date: $Date,
        total_amount: $Total_Amount,
        payment_method: $Payment_Method,
        device_type: $Device_Type,
        session_duration: $Session_Duration_Minutes,
        pages_viewed: $Pages_Viewed,
        is_returning: $Is_Returning_Customer,
        delivery_days: $Delivery_Time_Days,
        rating: $Customer_Rating
    })
    
    MERGE (c)-[:PLACED]->(o)
    MERGE (o)-[:CONTAINS]->(p)
    """
    tx.run(query, **row.to_dict())

# Write data
with driver.session() as session:
    for _, row in df.iterrows():
        print(f"Inserting order:", row.index)
        session.execute_write(insert_order, row)

