from supabase import create_client
import os
from dotenv import load_dotenv

load_dotenv()

client = create_client(os.getenv('SUPABASE_URL'), os.getenv('SUPABASE_KEY'))

# Buscar el usuario específico
result = client.table('users').select('*').eq('email', 'leonardoroshi20006@gmail.com').execute()

if result.data:
    print("✅ USUARIO ENCONTRADO:")
    user = result.data[0]
    print(f"ID: {user.get('id')}")
    print(f"Email: {user.get('email')}")
    print(f"Username: {user.get('username')}")
    print(f"Full Name: {user.get('full_name')}")
    print(f"Status: {user.get('status')}")
    print(f"Roles: {user.get('roles')}")
    print(f"Allowed Apps: {user.get('allowed_apps')}")
else:
    print("❌ Usuario NO encontrado")
    print("\nListando todos los usuarios:")
    all_users = client.table('users').select('email,username').execute()
    for u in all_users.data[:5]:
        print(f"  - {u.get('email')} ({u.get('username')})")
