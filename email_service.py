# 📧 Email Service con SendGrid - Vanelux
# Este servicio funciona para TODAS las plataformas: Android, iOS, Web, PC

import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail, Email, To, Content
from datetime import datetime
from typing import Optional

class EmailService:
    """
    Servicio de emails para Vanelux usando SendGrid
    
    Funciona para todas las plataformas:
    - Android App
    - iOS App  
    - Web App
    - Desktop App
    
    Los emails se envían desde el backend (Railway), 
    no desde las apps directamente.
    """
    
    def __init__(self):
        # API Key de SendGrid (configurar en Railway como variable de entorno)
        self.api_key = os.getenv('SENDGRID_API_KEY')
        if not self.api_key:
            raise ValueError("SENDGRID_API_KEY no configurada en variables de entorno")
        
        self.client = SendGridAPIClient(self.api_key)
        
        # Email del sistema (debe ser verificado en SendGrid)
        self.from_email = Email("noreply@vane-lux.com", "Vanelux")
        
        # Email del administrador para notificaciones
        self.admin_email = "admin@vane-lux.com"
    
    def enviar_confirmacion_reserva(
        self,
        cliente_email: str,
        cliente_nombre: str,
        booking_id: str,
        origen: str,
        destino: str,
        fecha: str,
        hora: str,
        vehiculo: str,
        precio: float,
        plataforma: str = "web"  # web, android, ios, desktop
    ) -> bool:
        """
        Envía email de confirmación de reserva al cliente
        
        Args:
            cliente_email: Email del cliente
            cliente_nombre: Nombre del cliente
            booking_id: ID de la reserva
            origen: Dirección de origen
            destino: Dirección de destino
            fecha: Fecha del viaje
            hora: Hora del viaje
            vehiculo: Tipo de vehículo
            precio: Precio total
            plataforma: Desde qué plataforma se hizo la reserva
        
        Returns:
            True si se envió exitosamente, False si hubo error
        """
        
        subject = f"✅ Reserva #{booking_id} confirmada - Vanelux"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                body {{
                    font-family: Arial, sans-serif;
                    line-height: 1.6;
                    color: #333;
                }}
                .container {{
                    max-width: 600px;
                    margin: 0 auto;
                    padding: 20px;
                }}
                .header {{
                    background: linear-gradient(135deg, #0B3254 0%, #4169E1 100%);
                    color: white;
                    padding: 30px;
                    text-align: center;
                    border-radius: 10px 10px 0 0;
                }}
                .content {{
                    background: #f9f9f9;
                    padding: 30px;
                    border-radius: 0 0 10px 10px;
                }}
                .booking-details {{
                    background: white;
                    padding: 20px;
                    border-radius: 8px;
                    margin: 20px 0;
                }}
                .detail-row {{
                    display: flex;
                    justify-content: space-between;
                    padding: 10px 0;
                    border-bottom: 1px solid #eee;
                }}
                .detail-label {{
                    font-weight: bold;
                    color: #0B3254;
                }}
                .price {{
                    font-size: 24px;
                    font-weight: bold;
                    color: #4CAF50;
                    text-align: center;
                    margin: 20px 0;
                }}
                .footer {{
                    text-align: center;
                    padding: 20px;
                    color: #666;
                    font-size: 12px;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>VANELUX</h1>
                    <p>Luxury Transportation Service</p>
                </div>
                
                <div class="content">
                    <h2>¡Reserva Confirmada!</h2>
                    <p>Estimado/a {cliente_nombre},</p>
                    <p>Tu reserva ha sido confirmada exitosamente. A continuación los detalles:</p>
                    
                    <div class="booking-details">
                        <div class="detail-row">
                            <span class="detail-label">Número de Reserva:</span>
                            <span>#{booking_id}</span>
                        </div>
                        
                        <div class="detail-row">
                            <span class="detail-label">📍 Origen:</span>
                            <span>{origen}</span>
                        </div>
                        
                        <div class="detail-row">
                            <span class="detail-label">📍 Destino:</span>
                            <span>{destino}</span>
                        </div>
                        
                        <div class="detail-row">
                            <span class="detail-label">📅 Fecha:</span>
                            <span>{fecha}</span>
                        </div>
                        
                        <div class="detail-row">
                            <span class="detail-label">🕐 Hora:</span>
                            <span>{hora}</span>
                        </div>
                        
                        <div class="detail-row">
                            <span class="detail-label">🚗 Vehículo:</span>
                            <span>{vehiculo}</span>
                        </div>
                        
                        <div class="detail-row">
                            <span class="detail-label">📱 Plataforma:</span>
                            <span>{plataforma.capitalize()}</span>
                        </div>
                    </div>
                    
                    <div class="price">
                        Total: ${precio:.2f}
                    </div>
                    
                    <p><strong>¿Qué sigue?</strong></p>
                    <ul>
                        <li>Recibirás una notificación cuando tu conductor esté en camino</li>
                        <li>Podrás rastrear tu viaje en tiempo real</li>
                        <li>Nuestro equipo está disponible 24/7 para asistirte</li>
                    </ul>
                    
                    <p>Si necesitas hacer cambios o cancelar, por favor contáctanos lo antes posible.</p>
                    
                    <p>¡Gracias por elegir Vanelux!</p>
                </div>
                
                <div class="footer">
                    <p>Vanelux - Luxury Transportation Service</p>
                    <p>📞 +1 917 599-5522 | 🌐 vane-lux.com</p>
                    <p>Este email fue enviado a {cliente_email}</p>
                </div>
            </div>
        </body>
        </html>
        """
        
        try:
            message = Mail(
                from_email=self.from_email,
                to_emails=To(cliente_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.client.send(message)
            
            if response.status_code == 202:
                print(f"✅ Email enviado exitosamente a {cliente_email}")
                return True
            else:
                print(f"⚠️ Email enviado con código: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Error enviando email: {str(e)}")
            return False
    
    def notificar_admin_nueva_reserva(
        self,
        booking_id: str,
        cliente_nombre: str,
        cliente_email: str,
        origen: str,
        destino: str,
        fecha: str,
        precio: float,
        plataforma: str
    ) -> bool:
        """
        Notifica al administrador sobre una nueva reserva
        """
        
        subject = f"🔔 Nueva reserva #{booking_id} desde {plataforma}"
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <body style="font-family: Arial, sans-serif;">
            <h2>Nueva Reserva Recibida</h2>
            
            <p><strong>Reserva:</strong> #{booking_id}</p>
            <p><strong>Cliente:</strong> {cliente_nombre} ({cliente_email})</p>
            <p><strong>Plataforma:</strong> {plataforma.upper()}</p>
            <p><strong>Ruta:</strong> {origen} → {destino}</p>
            <p><strong>Fecha:</strong> {fecha}</p>
            <p><strong>Precio:</strong> ${precio:.2f}</p>
            
            <hr>
            <p style="color: #666; font-size: 12px;">
                Email automático del sistema Vanelux
            </p>
        </body>
        </html>
        """
        
        try:
            message = Mail(
                from_email=self.from_email,
                to_emails=To(self.admin_email),
                subject=subject,
                html_content=Content("text/html", html_content)
            )
            
            response = self.client.send(message)
            return response.status_code == 202
            
        except Exception as e:
            print(f"❌ Error notificando al admin: {str(e)}")
            return False


# Ejemplo de uso en tu endpoint de crear reserva
"""
from email_service import EmailService

email_service = EmailService()

# Cuando se crea una reserva desde CUALQUIER plataforma
@app.post("/api/v1/vlx/bookings")
async def crear_reserva(booking_data):
    # ... tu lógica para crear la reserva ...
    
    # Determinar desde qué plataforma viene la solicitud
    user_agent = request.headers.get('User-Agent', '').lower()
    if 'android' in user_agent:
        plataforma = 'android'
    elif 'iphone' in user_agent or 'ipad' in user_agent:
        plataforma = 'ios'
    elif 'electron' in user_agent or 'windows' in user_agent:
        plataforma = 'desktop'
    else:
        plataforma = 'web'
    
    # Enviar email al cliente
    email_service.enviar_confirmacion_reserva(
        cliente_email=booking_data.cliente_email,
        cliente_nombre=booking_data.cliente_nombre,
        booking_id=nueva_reserva.id,
        origen=booking_data.origen,
        destino=booking_data.destino,
        fecha=booking_data.fecha,
        hora=booking_data.hora,
        vehiculo=booking_data.vehiculo,
        precio=booking_data.precio,
        plataforma=plataforma
    )
    
    # Notificar al admin
    email_service.notificar_admin_nueva_reserva(
        booking_id=nueva_reserva.id,
        cliente_nombre=booking_data.cliente_nombre,
        cliente_email=booking_data.cliente_email,
        origen=booking_data.origen,
        destino=booking_data.destino,
        fecha=booking_data.fecha,
        precio=booking_data.precio,
        plataforma=plataforma
    )
    
    return {"message": "Reserva creada y emails enviados"}
"""
