"""
MIGRACIÓN DE SQLITE A SUPABASE - VANELUX
=========================================

Este script:
1. Crea las tablas en Supabase (users, vlx_bookings)
2. Migra los datos existentes de SQLite a Supabase
3. Verifica que todo se haya migrado correctamente

IMPORTANTE: Ejecutar este script UNA SOLA VEZ
"""

import os
from supabase import create_client, Client
import sqlite3
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SQLITE_DB_PATH = r"C:\Users\elkin\OneDrive\Desktop\app de prueba\logistics.db"

# Conectar a Supabase
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

print("=" * 80)
print("MIGRACIÓN SQLITE → SUPABASE - VANELUX")
print("=" * 80)

# ==============================================================================
# PASO 1: CREAR TABLAS EN SUPABASE (VÍA SQL)
# ==============================================================================

print("\n[1/4] Creando tablas en Supabase...")
print("⚠️  IMPORTANTE: Ve a Supabase → SQL Editor y ejecuta el siguiente SQL:\n")

sql_create_tables = """
-- Tabla de usuarios
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(255) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    roles JSONB DEFAULT '[]'::jsonb,
    allowed_apps JSONB DEFAULT '[]'::jsonb,
    status VARCHAR(50) DEFAULT 'active',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW(),
    full_name VARCHAR(255)
);

-- Tabla de reservas VaneLux
CREATE TABLE IF NOT EXISTS vlx_bookings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    pickup_address TEXT NOT NULL,
    pickup_lat DOUBLE PRECISION,
    pickup_lng DOUBLE PRECISION,
    destination_address TEXT NOT NULL,
    destination_lat DOUBLE PRECISION,
    destination_lng DOUBLE PRECISION,
    pickup_time TIMESTAMP NOT NULL,
    vehicle_name VARCHAR(255),
    passengers INTEGER DEFAULT 1,
    price DECIMAL(10,2) NOT NULL,
    distance_miles DOUBLE PRECISION,
    distance_text VARCHAR(100),
    duration_text VARCHAR(100),
    service_type VARCHAR(50) DEFAULT 'standard',
    is_scheduled BOOLEAN DEFAULT true,
    status VARCHAR(50) DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Índices para mejorar performance
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_username ON users(username);
CREATE INDEX IF NOT EXISTS idx_vlx_bookings_user_id ON vlx_bookings(user_id);
CREATE INDEX IF NOT EXISTS idx_vlx_bookings_status ON vlx_bookings(status);
CREATE INDEX IF NOT EXISTS idx_vlx_bookings_pickup_time ON vlx_bookings(pickup_time);

-- Trigger para actualizar updated_at automáticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER update_users_updated_at
    BEFORE UPDATE ON users
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_vlx_bookings_updated_at
    BEFORE UPDATE ON vlx_bookings
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();
"""

print(sql_create_tables)
print("\n" + "=" * 80)
input("Presiona ENTER después de ejecutar el SQL en Supabase...")

# ==============================================================================
# PASO 2: MIGRAR USUARIOS DE SQLITE A SUPABASE
# ==============================================================================

print("\n[2/4] Migrando usuarios de SQLite a Supabase...")

try:
    # Conectar a SQLite
    conn_sqlite = sqlite3.connect(SQLITE_DB_PATH)
    conn_sqlite.row_factory = sqlite3.Row
    cursor = conn_sqlite.cursor()
    
    # Obtener todos los usuarios
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    
    print(f"   → Encontrados {len(users)} usuarios en SQLite")
    
    # Insertar en Supabase
    users_migrated = 0
    for user in users:
        try:
            import json
            user_data = {
                "username": user["username"],
                "email": user["email"],
                "password_hash": user["password_hash"],
                "roles": json.loads(user["roles"]) if user["roles"] else [],
                "allowed_apps": json.loads(user["allowed_apps"]) if user["allowed_apps"] else [],
                "status": user["status"],
                "full_name": user["full_name"] if "full_name" in user.keys() else None,
                "created_at": user["created_at"] if "created_at" in user.keys() else None,
                "updated_at": user["updated_at"] if "updated_at" in user.keys() else None
            }
            
            # Insertar en Supabase
            result = supabase.table("users").insert(user_data).execute()
            users_migrated += 1
            print(f"   ✓ Usuario migrado: {user['email']}")
            
        except Exception as e:
            print(f"   ✗ Error migrando {user['email']}: {str(e)}")
    
    conn_sqlite.close()
    print(f"\n   → Total migrados: {users_migrated}/{len(users)}")
    
except Exception as e:
    print(f"   ✗ Error: {str(e)}")

# ==============================================================================
# PASO 3: MIGRAR RESERVAS DE SQLITE A SUPABASE
# ==============================================================================

print("\n[3/4] Migrando reservas de SQLite a Supabase...")

try:
    # Conectar a SQLite
    conn_sqlite = sqlite3.connect(SQLITE_DB_PATH)
    conn_sqlite.row_factory = sqlite3.Row
    cursor = conn_sqlite.cursor()
    
    # Verificar si existe la tabla vlx_bookings
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='vlx_bookings'")
    if cursor.fetchone() is None:
        print("   ⚠️  Tabla vlx_bookings no existe en SQLite. Saltando migración de reservas.")
    else:
        # Obtener todas las reservas
        cursor.execute("SELECT * FROM vlx_bookings")
        bookings = cursor.fetchall()
        
        print(f"   → Encontradas {len(bookings)} reservas en SQLite")
        
        # Insertar en Supabase
        bookings_migrated = 0
        for booking in bookings:
            try:
                booking_data = {
                    "user_id": booking["user_id"],
                    "pickup_address": booking["pickup_address"],
                    "pickup_lat": booking["pickup_lat"] if "pickup_lat" in booking.keys() else None,
                    "pickup_lng": booking["pickup_lng"] if "pickup_lng" in booking.keys() else None,
                    "destination_address": booking["destination_address"],
                    "destination_lat": booking["destination_lat"] if "destination_lat" in booking.keys() else None,
                    "destination_lng": booking["destination_lng"] if "destination_lng" in booking.keys() else None,
                    "pickup_time": booking["pickup_time"],
                    "vehicle_name": booking["vehicle_name"] if "vehicle_name" in booking.keys() else None,
                    "passengers": booking["passengers"] if "passengers" in booking.keys() else 1,
                    "price": float(booking["price"]),
                    "distance_miles": booking["distance_miles"] if "distance_miles" in booking.keys() else None,
                    "distance_text": booking["distance_text"] if "distance_text" in booking.keys() else None,
                    "duration_text": booking["duration_text"] if "duration_text" in booking.keys() else None,
                    "service_type": booking["service_type"] if "service_type" in booking.keys() else "standard",
                    "is_scheduled": bool(booking["is_scheduled"]) if "is_scheduled" in booking.keys() else True,
                    "status": booking["status"] if "status" in booking.keys() else "pending",
                    "created_at": booking["created_at"] if "created_at" in booking.keys() else None,
                    "updated_at": booking["updated_at"] if "updated_at" in booking.keys() else None
                }
                
                # Insertar en Supabase
                result = supabase.table("vlx_bookings").insert(booking_data).execute()
                bookings_migrated += 1
                print(f"   ✓ Reserva migrada: ID {booking['id']}")
                
            except Exception as e:
                print(f"   ✗ Error migrando reserva ID {booking['id']}: {str(e)}")
        
        print(f"\n   → Total migradas: {bookings_migrated}/{len(bookings)}")
    
    conn_sqlite.close()
    
except Exception as e:
    print(f"   ✗ Error: {str(e)}")

# ==============================================================================
# PASO 4: VERIFICAR MIGRACIÓN
# ==============================================================================

print("\n[4/4] Verificando migración...")

try:
    # Verificar usuarios
    users_response = supabase.table("users").select("*").execute()
    print(f"   ✓ Usuarios en Supabase: {len(users_response.data)}")
    
    # Verificar reservas
    bookings_response = supabase.table("vlx_bookings").select("*").execute()
    print(f"   ✓ Reservas en Supabase: {len(bookings_response.data)}")
    
except Exception as e:
    print(f"   ✗ Error verificando: {str(e)}")

print("\n" + "=" * 80)
print("✅ MIGRACIÓN COMPLETADA")
print("=" * 80)
print("\nPróximos pasos:")
print("1. Actualizar el backend para usar Supabase (ver backend_supabase.py)")
print("2. Probar endpoints con Postman o curl")
print("3. Desplegar en Railway")
