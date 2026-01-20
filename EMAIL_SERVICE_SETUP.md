# 📧 Configuración de SendGrid para Vanelux
## Emails automáticos en TODAS las plataformas

---

## ✅ PLATAFORMAS SOPORTADAS:

Este sistema envía emails cuando se hace una reserva desde:
- 📱 **Android App**
- 🍎 **iOS App**
- 🌐 **Web App**
- 💻 **Desktop App (Windows/Mac/Linux)**

**Todos usan el mismo backend**, así que solo configuras SendGrid UNA VEZ.

---

## 📋 PASO 1: Completar Configuración en SendGrid

### **A) Terminar el setup del dominio (donde estás ahora):**

1. **En la pantalla que viste:**
   - Haz clic en **"Next"**
   
2. **SendGrid te dará registros DNS:**
   Ejemplo:
   ```
   Type: CNAME
   Host: em1234.vane-lux.com
   Value: u1234567.wl.sendgrid.net
   
   Type: CNAME
   Host: s1._domainkey.vane-lux.com
   Value: s1.domainkey.u1234567.wl.sendgrid.net
   
   Type: CNAME
   Host: s2._domainkey.vane-lux.com
   Value: s2.domainkey.u1234567.wl.sendgrid.net
   ```

### **B) Agregar registros DNS en GoDaddy:**

1. Ve a: https://dcc.godaddy.com
2. Haz clic en tu dominio: **vane-lux.com**
3. Haz clic en **"DNS"** o **"Manage DNS"**
4. Haz clic en **"Add"** o **"Add Record"**
5. Para cada registro que SendGrid te dio:
   - **Type:** CNAME
   - **Host/Name:** (lo que dice SendGrid, ej: `em1234`)
   - **Points to/Value:** (lo que dice SendGrid, ej: `u1234567.wl.sendgrid.net`)
   - **TTL:** 1 Hour (o el valor por defecto)
6. Haz clic en **"Save"**

**⏰ Espera:** 1-24 horas para que se propague (usualmente 1-2 horas)

### **C) Verificar en SendGrid:**

1. Vuelve a SendGrid
2. Ve a **Settings → Sender Authentication**
3. Deberías ver tu dominio con estado: **"Verified" ✅**

---

## 📋 PASO 2: Obtener API Key de SendGrid

1. En SendGrid, ve a: **Settings → API Keys**
2. Haz clic en **"Create API Key"**
3. **Name:** `vanelux-production`
4. **API Key Permissions:** Selecciona **"Full Access"**
5. Haz clic en **"Create & View"**
6. **COPIA LA API KEY** (solo se muestra una vez!)
   - Ejemplo: `SG.abc123xyz...`

---

## 📋 PASO 3: Configurar API Key en Railway

1. Ve a: https://railway.app
2. Selecciona tu proyecto **Vanelux Backend**
3. Ve a la pestaña **"Variables"**
4. Haz clic en **"New Variable"**
5. **Name:** `SENDGRID_API_KEY`
6. **Value:** Pega tu API Key de SendGrid
7. Haz clic en **"Add"**

---

## 📋 PASO 4: Configurar Email del Admin

1. En Railway, agrega otra variable:
   - **Name:** `ADMIN_EMAIL`
   - **Value:** Tu email donde quieres recibir notificaciones (ej: `elkinchila2006@gmail.com`)

---

## 📋 PASO 5: Redesplegar Backend

1. En Railway, ve a **"Deployments"**
2. Haz clic en **"Deploy"** o espera a que se redespliegue automáticamente
3. El backend instalará `sendgrid` automáticamente

---

## 🧪 PASO 6: Probar que Funciona

### **Opción A: Desde cualquier app (Android/iOS/Web/Desktop)**

1. Abre tu app Vanelux
2. Haz una reserva de prueba
3. Deberías recibir 2 emails:
   - ✅ Email al cliente con detalles de la reserva
   - ✅ Email al admin notificando la nueva reserva

### **Opción B: Probar directamente**

Crea este archivo de prueba:

```python
# test_email.py
import os
import sys

# Agregar el directorio backend al path
sys.path.append(os.path.dirname(__file__))

from email_service import EmailService

# Configurar la API key (solo para prueba)
os.environ['SENDGRID_API_KEY'] = 'TU_API_KEY_AQUI'

# Crear instancia del servicio
email_service = EmailService()

# Probar envío
resultado = email_service.enviar_confirmacion_reserva(
    cliente_email="tu-email@gmail.com",  # ← Cambia por tu email
    cliente_nombre="Test User",
    booking_id="TEST-001",
    origen="123 Main St, New York",
    destino="456 Park Ave, New York",
    fecha="2025-12-25",
    hora="14:00",
    vehiculo="Mercedes S-Class",
    precio=150.00,
    plataforma="web"
)

if resultado:
    print("✅ Email de prueba enviado exitosamente!")
else:
    print("❌ Error enviando email")
```

Ejecutar:
```bash
python test_email.py
```

---

## 📱 CÓMO FUNCIONA EN CADA PLATAFORMA:

### **Android App:**
```
Usuario hace reserva 
    ↓
App envía datos al backend (Railway)
    ↓
Backend crea la reserva
    ↓
Backend llama a EmailService
    ↓
SendGrid envía emails
    ↓
✅ Cliente recibe email
✅ Admin recibe notificación
```

### **iOS App:**
```
Mismo flujo que Android ↑
```

### **Web App:**
```
Mismo flujo que Android ↑
```

### **Desktop App:**
```
Mismo flujo que Android ↑
```

**🎯 Clave:** El email se envía desde el **backend**, NO desde las apps.

---

## 📧 EMAILS QUE SE ENVÍAN:

### **1. Email de Confirmación al Cliente:**
- ✅ Detalles completos de la reserva
- ✅ Número de reserva
- ✅ Origen y destino
- ✅ Fecha y hora
- ✅ Tipo de vehículo
- ✅ Precio total
- ✅ Diseño profesional con colores de Vanelux

### **2. Notificación al Administrador:**
- ✅ Nueva reserva recibida
- ✅ Datos del cliente
- ✅ Plataforma desde donde se hizo (Android/iOS/Web/Desktop)
- ✅ Detalles de la reserva

---

## 🔧 PERSONALIZAR LOS EMAILS:

Para cambiar el diseño o texto de los emails, edita:
```
backend/email_service.py
```

Busca la función `enviar_confirmacion_reserva()` y modifica el `html_content`.

---

## 📊 LÍMITES Y COSTOS:

### **Plan Gratuito de SendGrid:**
- ✅ **100 emails/día** gratis para siempre
- ✅ Suficiente para empezar
- ✅ Sin tarjeta de crédito requerida

### **Si necesitas más:**
- **Essentials:** $19.95/mes → 50,000 emails/mes
- **Pro:** $89.95/mes → 1,500,000 emails/mes

---

## ❓ PROBLEMAS COMUNES:

### **"Email no llega"**
- ✅ Revisa la carpeta de SPAM
- ✅ Verifica que el dominio esté verificado en SendGrid
- ✅ Espera 24 horas después de configurar DNS

### **"API Key inválida"**
- ✅ Verifica que la variable `SENDGRID_API_KEY` esté en Railway
- ✅ Asegúrate de copiar la API key completa
- ✅ Redesplega el backend después de agregar la variable

### **"Emails van a SPAM"**
- ✅ Completa la verificación del dominio en SendGrid
- ✅ Agrega SPF y DKIM correctamente
- ✅ Envía emails de prueba y márcalos como "No es spam"

---

## 🎯 RESUMEN RÁPIDO:

1. ✅ Termina la configuración de SendGrid con tu dominio
2. ✅ Agrega registros DNS en GoDaddy
3. ✅ Obtén API Key de SendGrid
4. ✅ Configura `SENDGRID_API_KEY` en Railway
5. ✅ Redesplega el backend
6. ✅ ¡Listo! Los emails se enviarán automáticamente desde todas las plataformas

---

**Última actualización:** 25 de diciembre, 2025
