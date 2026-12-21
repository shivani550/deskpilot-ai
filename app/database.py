import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

def get_db_connection(): #we are establisghing the connection

    connection = psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )

    return connection

if __name__ == "__main__":

    with get_db_connection() as conn: #with use kra hai taaki con aur cursor individually close or open na krne vo automatically close ho jayenge and automatic resource manage ho jayegiment

        with conn.cursor() as cursor:  #cursor object create hoga

            cursor.execute("SELECT current_database();") #sql query execute hogi

            result = cursor.fetchone()#fetchone ek row return krega   

            print("Connected to:", result[0])  #fetchone se jo row recive hui hai uski first column dega