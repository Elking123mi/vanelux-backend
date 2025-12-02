# 🚀 GUÍA COMPLETA VANELUX - BACKEND CON SUPABASE

## 📋 Resumen
Este backend sigue la **misma arquitectura de ConexaShip**:
- ✅ Backend: FastAPI + Supabase (en lugar de SQLite)
- ✅ Base de datos: PostgreSQL en Supabase (cloud)
- ✅ Autenticación: JWT (igual que ConexaShip)
- ✅ Sincronización global: Todas las apps conectan al mismo backend

---

## 🔧 PASO 1: CONFIGURAR SUPABASE

### 1.1 Crear tablas en Supabase

1. Ve a https://supabase.com/dashboard
2. Selecciona tu proyecto
3. Ve a **SQL Editor**
4. Copia y ejecuta este SQL:

```sql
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

-- Índices
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
CREATE INDEX idx_vlx_bookings_user_id ON vlx_bookings(user_id);
CREATE INDEX idx_vlx_bookings_status ON vlx_bookings(status);

-- Trigger para updated_at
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
```

5. Verifica que las tablas se crearon: **Table Editor** → Deberías ver `users` y `vlx_bookings`

---

## 📦 PASO 2: MIGRAR DATOS DE SQLITE A SUPABASE (OPCIONAL)

Si ya tienes usuarios o reservas en SQLite local, migra los datos:

```powershell
cd "C:\Users\elkin\OneDrive\Desktop\vanelux app\backend"
python migrate_to_supabase.py
```

Esto copiará todos los usuarios y reservas de SQLite a Supabase.

---

## 💻 PASO 3: INSTALAR DEPENDENCIAS Y PROBAR LOCAL

### 3.1 Instalar dependencias

```powershell
cd "C:\Users\elkin\OneDrive\Desktop\vanelux app\backend"
pip install -r requirements.txt
```

### 3.2 Verificar archivo .env

El archivo `.env` ya tiene tus credenciales:
```
SUPABASE_URL=https://ujkddikmljvccpwrgnvz.supabase.co
SUPABASE_KEY=eyJhbG...
SECRET_KEY=vanelux_secret_key_2025_super_seguro
```

### 3.3 Iniciar el backend

```powershell
cd "C:\Users\elkin\OneDrive\Desktop\vanelux app\backend"
uvicorn main:app --reload --host 0.0.0.0 --port 3000
```

Deberías ver:
```
INFO:     Uvicorn running on http://0.0.0.0:3000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
```

### 3.4 Verificar que funciona

Abre tu navegador en:
- http://localhost:3000 → Mensaje de bienvenida
- http://localhost:3000/docs → Documentación interactiva (Swagger)
- http://localhost:3000/health → {"status":"ok","database":"supabase"}

---

## 🧪 PASO 4: PROBAR ENDPOINTS

### 4.1 Crear un usuario de prueba en Supabase

Ve a Supabase → Table Editor → `users` → Insert row:

```json
username: testuser
email: test@vanelux.com
password_hash: $2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5GyYuN.COwxRG
  (esto es "test123" hasheado)
roles: ["passenger"]
allowed_apps: ["vanelux", "conexaship"]
status: active
full_name: Test User
```

**Nota:** Para generar un hash de contraseña, ejecuta:
```python
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
print(pwd_context.hash("tu_contraseña"))
```

### 4.2 Probar LOGIN

```powershell
curl -X POST http://localhost:3000/api/auth/login `
  -H "Content-Type: application/json" `
  -d '{\"username\":\"test@vanelux.com\",\"password\":\"test123\",\"app\":\"vanelux\"}'
```

Respuesta esperada:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "username": "testuser",
    "email": "test@vanelux.com",
    ...
  }
}
```

**Guarda el `access_token` para los siguientes pasos.**

### 4.3 Probar CREAR RESERVA

```powershell
$token = "PEGA_AQUI_EL_ACCESS_TOKEN"

curl -X POST http://localhost:3000/api/vlx/bookings `
  -H "Authorization: Bearer $token" `
  -H "Content-Type: application/json" `
  -d '{\"pickup_address\":\"Aeropuerto Tocumen\",\"destination_address\":\"Hotel Miramar\",\"pickup_time\":\"2025-12-10T14:00:00Z\",\"passengers\":2,\"price\":150.50}'
```

### 4.4 Probar LISTAR RESERVAS

```powershell
curl http://localhost:3000/api/vlx/bookings `
  -H "Authorization: Bearer $token"
```

---

## 🌐 PASO 5: ACTUALIZAR FRONTEND FLUTTER

Actualiza la URL del backend en tu app Flutter:

**Archivo:** `lib/config/api_config.dart`

```dart
class ApiConfig {
  // DESARROLLO LOCAL
  static const String baseUrl = 'http://localhost:3000';
  
  // PRODUCCIÓN (después de desplegar en Railway)
  // static const String baseUrl = 'https://tu-backend.railway.app';
  
  static const Duration timeout = Duration(seconds: 30);
}
```

---

## 🚀 PASO 6: DESPLEGAR EN RAILWAY (PRODUCCIÓN)

### 6.1 Crear cuenta en Railway
1. Ve a https://railway.app
2. Conéctate con GitHub

### 6.2 Subir código a GitHub

```powershell
cd "C:\Users\elkin\OneDrive\Desktop\vanelux app\backend"
git init
git add .
git commit -m "Backend Vanelux con Supabase"

# Crea un repositorio en GitHub (puede ser privado)
git remote add origin https://github.com/TU-USUARIO/vanelux-backend.git
git push -u origin main
```

### 6.3 Desplegar en Railway

1. Railway Dashboard → **New Project**
2. **Deploy from GitHub repo**
3. Selecciona tu repositorio `vanelux-backend`
4. Railway detectará automáticamente que es Python/FastAPI

### 6.4 Configurar variables de entorno en Railway

Railway → Tu proyecto → **Variables**

Agrega:
```
SUPABASE_URL=https://ujkddikmljvccpwrgnvz.supabase.co
SUPABASE_KEY=eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
SECRET_KEY=vanelux_secret_key_2025_super_seguro
```

### 6.5 Obtener URL pública

Railway te dará una URL tipo:
```
https://vanelux-backend-production-xxxx.up.railway.app
```

**Guarda esta URL**, la necesitarás para el frontend.

### 6.6 Probar en producción

```powershell
curl https://tu-backend.railway.app/health
```

---

## 📱 PASO 7: CONECTAR APPS CON BACKEND EN PRODUCCIÓN

### 7.1 Actualizar Flutter

`lib/config/api_config.dart`:
```dart
static const String baseUrl = 'https://tu-backend.railway.app';
```

### 7.2 Reconstruir y desplegar

```powershell
cd "C:\Users\elkin\OneDrive\Desktop\vanelux app\luxury_taxi_app"
flutter build web --release
```

---

## ✅ VERIFICACIÓN FINAL

### Checklist de sincronización global:

- [ ] Backend corriendo en Railway
- [ ] Supabase con tablas `users` y `vlx_bookings`
- [ ] Frontend apunta a URL de Railway
- [ ] Login funciona desde cualquier dispositivo
- [ ] Crear reserva en Windows → aparece en Android
- [ ] Crear reserva en Android → aparece en Windows
- [ ] Todas las apps ven las mismas reservas

---

## 🆘 SOLUCIÓN DE PROBLEMAS

### Error: "Could not validate credentials"
- Verifica que el token JWT no haya expirado
- Genera un nuevo token con login

### Error: "User does not have access to vanelux"
- Ve a Supabase → Table Editor → `users`
- Edita el usuario y asegúrate de que `allowed_apps` incluya `["vanelux"]`

### Error de conexión a Supabase
- Verifica las variables de entorno `SUPABASE_URL` y `SUPABASE_KEY`
- Asegúrate de que Supabase no tenga reglas RLS bloqueando el acceso

### Las reservas no se sincronizan
- Verifica que todas las apps apunten a la misma URL de backend
- Revisa los logs del backend en Railway → Deployments → View Logs

---

## 📞 SIGUIENTE PASO: DOMINIO PERSONALIZADO

Sigue las instrucciones del documento de ConexaShip para:
1. Desplegar frontend en Netlify
2. Conectar dominio de GoDaddy
3. Configurar SSL automático

---

## 🎉 ¡LISTO!

Tu backend está configurado igual que ConexaShip:
✅ FastAPI + Supabase
✅ Autenticación JWT
✅ Sincronización global
✅ Listo para producción en Railway
