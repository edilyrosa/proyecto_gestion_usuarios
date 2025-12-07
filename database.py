
#* Conexión a Supabase: funciones para:
# 1. Crear la instancia de cliente Supabase con el que se hacen queries.
# 2. Testeador de conexion con la BDD. 
import os
from supabase import create_client
from dotenv import load_dotenv

load_dotenv()

_client = None 

def get_client():
    #vamos a obtener el cliente supabase.
    global _client #!Ojito!! agregar
    if _client is None:
        # url = os.getenv("SUPABASE_URL")
        # key = os.getenv("SUPABASE_KEY")
        url = os.getenv("SUPABASE_URL") or "https://uvsmckucvuragveeiyrx.supabase.co"
        key = os.getenv("SUPABASE_KEY") or "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InV2c21ja3VjdnVyYWd2ZWVpeXJ4Iiwicm9sZSI6ImFub24iLCJpYXQiOjE3NTM0OTE5MjAsImV4cCI6MjA2OTA2NzkyMH0.Ruk5SfgnNarcqPxEcaLd3OlikmG_AplDZWQTQVJcVxk"
 
        _client = create_client(url, key)
    return _client

def test_connection():
    try:
        result = get_client().table('usuarios').select("*").execute()
        print(result.data)
        return True
    except Exception as e:
        print('Error detalle', e)
        return False