
import os
import mysql.connector
from mysql.connector import Error
from dotenv import load_dotenv, find_dotenv

load_dotenv(find_dotenv())  # carga el archivo .env

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST") or "localhost",
            user=os.getenv("DB_USER") or "root",
            password=os.getenv("DB_PASS") or "",
            database=os.getenv("DB_NAME") or "lectortec3"
        )
        return connection
    except Error as e:
        print(f"❌ Error al conectar a la base de datos: {e}")
        return None