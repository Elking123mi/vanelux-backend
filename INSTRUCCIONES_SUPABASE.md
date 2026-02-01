# 🔧 INSTRUCCIONES PARA AGENTE SUPABASE

## 🎯 PROBLEMA:
La tabla `vlx_bookings` requiere `user_id` (NOT NULL), pero necesitamos permitir bookings de guests sin usuario autenticado.

## ✅ SOLUCIÓN:
Modificar la tabla para permitir `user_id` NULL.

---

## 📋 PASOS:

### 1. Conectarse a Supabase:
- URL: `https://ujkddikmljvccpwrgnvz.supabase.co`
- Ir a: **SQL Editor**

### 2. Ejecutar este SQL:
```sql
ALTER TABLE vlx_bookings 
ALTER COLUMN user_id DROP NOT NULL;
```

### 3. Verificar el cambio:
```sql
SELECT column_name, is_nullable, data_type 
FROM information_schema.columns 
WHERE table_name = 'vlx_bookings' AND column_name = 'user_id';
```

**Resultado esperado:**
- `column_name`: user_id
- `is_nullable`: **YES**
- `data_type`: integer

---

## 🧪 PRUEBA (opcional):
Después de ejecutar, intentar insertar un booking con user_id=NULL:
```sql
INSERT INTO vlx_bookings (
  user_id, pickup_address, destination_address, 
  pickup_time, vehicle_name, passengers, price, 
  service_type, is_scheduled, status
) VALUES (
  NULL, 'Test Address', 'Test Destination',
  NOW(), 'Test Vehicle', 1, 10.00,
  'standard', true, 'pending'
);
```

Si se inserta correctamente, ✅ **problema resuelto**.

---

## 📌 CONTEXTO:
- **Backend:** Railway (https://web-production-700fe.up.railway.app)
- **Repo GitHub:** Elking123mi/backend-conexaship-vanelux
- **Último commit:** aef0a9f (ya sin error de autenticación)
- **Error actual:** NOT NULL constraint en user_id
- **Una vez arreglado:** El pago completo funcionará sin errores

---

## ✅ RESULTADO ESPERADO:
Después de ejecutar el SQL, los bookings de guests (sin login) podrán crearse correctamente con `user_id = NULL`, permitiendo el flujo completo de pago sin autenticación.

---

**Después de ejecutar el SQL, el flujo de pago estará 100% funcional.**
