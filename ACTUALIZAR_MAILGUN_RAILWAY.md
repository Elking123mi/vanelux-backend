# 📧 INSTRUCCIONES PARA ACTUALIZAR MAILGUN EN RAILWAY

## ✅ Variables a actualizar en Railway:

Ve a Railway → Tu servicio backend → Variables

Cambia estas 2 variables:

1. **MAILGUN_DOMAIN**
   - Valor anterior: `sandboxc3de86f5c935441aa8d97158b3600168.mailgun.org`
   - Valor nuevo: `mail.vane-lux.com`

2. **MAILGUN_FROM_EMAIL**
   - Valor anterior: `VaneLux <mailgun@sandboxc3de86f5c935441aa8d97158b3600168.mailgun.org>`
   - Valor nuevo: `VaneLux <noreply@mail.vane-lux.com>`

## 🔄 Después de cambiar:
Railway se redesplega automáticamente (2-3 minutos).

## 🧪 Para probar:
Una vez verificado el dominio en Mailgun y actualizado Railway, los emails llegarán a CUALQUIER dirección de email.
