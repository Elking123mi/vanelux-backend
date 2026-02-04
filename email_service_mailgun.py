# 📧 Email Service con Mailgun - Vanelux
import os
import requests
from datetime import datetime

MAILGUN_API_KEY = os.getenv('MAILGUN_API_KEY')
MAILGUN_DOMAIN = os.getenv('MAILGUN_DOMAIN')
MAILGUN_FROM_EMAIL = os.getenv('MAILGUN_FROM_EMAIL')
MAILGUN_BASE_URL = os.getenv('MAILGUN_BASE_URL', 'https://api.mailgun.net')

# Si no está configurado el FROM_EMAIL, construir uno válido con el dominio
if not MAILGUN_FROM_EMAIL and MAILGUN_DOMAIN:
    MAILGUN_FROM_EMAIL = f'VaneLux <mailgun@{MAILGUN_DOMAIN}>'
elif not MAILGUN_FROM_EMAIL:
    MAILGUN_FROM_EMAIL = 'VaneLux <noreply@sandbox.mailgun.org>'

def send_email(to_email: str, subject: str, html_content: str) -> bool:
    """Envía un email usando Mailgun"""
    try:
        response = requests.post(
            f"{MAILGUN_BASE_URL}/v3/{MAILGUN_DOMAIN}/messages",
            auth=("api", MAILGUN_API_KEY),
            data={
                "from": MAILGUN_FROM_EMAIL,
                "to": to_email,
                "subject": subject,
                "html": html_content
            }
        )
        
        if response.status_code == 200:
            print(f"✅ Email enviado exitosamente a {to_email}")
            return True
        else:
            print(f"❌ Error enviando email: {response.status_code} - {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Excepción enviando email: {str(e)}")
        return False

def send_booking_confirmation(
    to_email: str,
    booking_id: int,
    customer_name: str,
    pickup_address: str,
    destination_address: str,
    pickup_time: str,
    vehicle_name: str,
    price: float
) -> bool:
    """Envía email de confirmación de reserva"""
    
    subject = f"✅ Reserva #{booking_id} Confirmada - Vanelux"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #0B3254 0%, #4169E1 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
            .booking-details {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; }}
            .detail-row {{ display: flex; justify-content: space-between; padding: 10px 0; border-bottom: 1px solid #eee; }}
            .detail-label {{ font-weight: bold; color: #0B3254; }}
            .price {{ font-size: 24px; font-weight: bold; color: #4CAF50; text-align: center; margin: 20px 0; }}
            .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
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
                <p>Estimado/a {customer_name},</p>
                <p>Tu reserva ha sido confirmada exitosamente. A continuación los detalles:</p>
                
                <div class="booking-details">
                    <div class="detail-row">
                        <span class="detail-label">Número de Reserva:</span>
                        <span>#{booking_id}</span>
                    </div>
                    
                    <div class="detail-row">
                        <span class="detail-label">📍 Origen:</span>
                        <span>{pickup_address}</span>
                    </div>
                    
                    <div class="detail-row">
                        <span class="detail-label">📍 Destino:</span>
                        <span>{destination_address}</span>
                    </div>
                    
                    <div class="detail-row">
                        <span class="detail-label">📅 Fecha y Hora:</span>
                        <span>{pickup_time}</span>
                    </div>
                    
                    <div class="detail-row">
                        <span class="detail-label">🚗 Vehículo:</span>
                        <span>{vehicle_name}</span>
                    </div>
                </div>
                
                <div class="price">
                    Total: ${price:.2f}
                </div>
                
                <p>Nuestro conductor llegará 10 minutos antes de la hora programada.</p>
                <p>Si necesitas hacer cambios o tienes alguna pregunta, contáctanos:</p>
                <p>📞 +1 917 599-5522</p>
            </div>
            
            <div class="footer">
                <p>© 2026 Vanelux - Luxury Transportation Service</p>
                <p>Este es un email automático, por favor no respondas a este mensaje.</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_content)

def send_payment_confirmation(
    to_email: str,
    booking_id: int,
    customer_name: str,
    amount: float,
    payment_method: str = "Tarjeta de crédito"
) -> bool:
    """Envía email de confirmación de pago"""
    
    subject = f"💳 Pago Confirmado - Reserva #{booking_id}"
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #0B3254 0%, #4169E1 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 10px 10px; }}
            .payment-details {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; }}
            .success {{ background: #4CAF50; color: white; padding: 15px; border-radius: 8px; text-align: center; margin: 20px 0; }}
            .amount {{ font-size: 32px; font-weight: bold; color: #0B3254; text-align: center; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>VANELUX</h1>
                <p>Luxury Transportation Service</p>
            </div>
            
            <div class="content">
                <div class="success">
                    <h2>✅ ¡Pago Confirmado!</h2>
                </div>
                
                <p>Estimado/a {customer_name},</p>
                <p>Tu pago ha sido procesado exitosamente.</p>
                
                <div class="amount">
                    ${amount:.2f}
                </div>
                
                <div class="payment-details">
                    <p><strong>Reserva:</strong> #{booking_id}</p>
                    <p><strong>Método de Pago:</strong> {payment_method}</p>
                    <p><strong>Fecha:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M')}</p>
                </div>
                
                <p>Recibirás otro email con los detalles completos de tu reserva.</p>
                <p>¡Gracias por elegir Vanelux!</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_content)
