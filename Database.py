import psycopg2
from config import *

def connect_to_database():
    try:
        connection = psycopg2.connect(
            host=DB_HOST,
            database=DB_NAME,
            user=DB_USER,
            password=DB_PASSWORD,
            port=DB_PORT
        )
        print("Connected to Postgre SQL Database")
        return connection
    except Exception as error:
        print("Error Connection to Database",error)
        return None
    
if __name__=="__main__":
    conn=connect_to_database()
    if conn:
        conn.close()
        print("Connection Closed")
