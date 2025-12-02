"""
PRUEBA RÁPIDA DE CONEXIÓN A SUPABASE
======================================
Este script verifica que la conexión a Supabase funciona correctamente.
"""

import os
from dotenv import load_dotenv
from supabase import create_client, Client

# Cargar variables de entorno
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

print("=" * 80)
print("VERIFICANDO CONEXIÓN A SUPABASE")
print("=" * 80)
print(f"\n✓ URL: {SUPABASE_URL}")
print(f"✓ Key: {SUPABASE_KEY[:20]}...")

try:
    # Crear cliente de Supabase
    supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
    print("\n✓ Cliente de Supabase creado correctamente")
    
    # Intentar consultar la tabla users
    print("\n[1/2] Consultando tabla 'users'...")
    response = supabase.table("users").select("*").limit(5).execute()
    print(f"   ✓ Usuarios encontrados: {len(response.data)}")
    if len(response.data) > 0:
        print(f"   ✓ Primer usuario: {response.data[0].get('email', 'N/A')}")
    
    # Intentar consultar la tabla vlx_bookings
    print("\n[2/2] Consultando tabla 'vlx_bookings'...")
    response = supabase.table("vlx_bookings").select("*").limit(5).execute()
    print(f"   ✓ Reservas encontradas: {len(response.data)}")
    
    print("\n" + "=" * 80)
    print("✅ CONEXIÓN A SUPABASE FUNCIONANDO CORRECTAMENTE")
    print("=" * 80)
    print("\nPróximos pasos:")
    print("1. Asegúrate de haber creado las tablas en Supabase (ver README.md)")
    print("2. Migra los datos de SQLite si es necesario (python migrate_to_supabase.py)")
    print("3. Prueba los endpoints del backend (http://localhost:3000/docs)")
    
except Exception as e:
    print("\n" + "=" * 80)
    print("❌ ERROR DE CONEXIÓN")
    print("=" * 80)
    print(f"\nError: {str(e)}")
    print("\nPosibles soluciones:")
    print("1. Verifica que las tablas existan en Supabase")
    print("2. Verifica las credenciales en el archivo .env")
    print("3. Revisa el README.md para crear las tablas")
