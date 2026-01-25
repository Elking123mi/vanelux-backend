"""
EMAIL SERVICE - MAILGUN
========================
Servicio para enviar emails automáticos usando Mailgun API
"""

import os
import requests
from typing import Optional

MAILGUN_API_KEY = os.getenv("MAILGUN_API_KEY")
MAILGUN_DOMAIN = os.getenv("MAILGUN_DOMAIN")
MAILGUN_FROM_EMAIL = os.getenv("MAILGUN_FROM_EMAIL", "VaneLux <noreply@vanelux.com>")
MAILGUN_BASE_URL = os.getenv("MAILGUN_BASE_URL", "https://api.mailgun.net")


def send_email(to_email: str, subject: str, html_body: str, text_body: Optional[str] = None) -> dict:
    """
    Envía un email usando Mailgun API
    
    Args:
        to_email: Email del destinatario
        subject: Asunto del email
        html_body: Contenido HTML del email
        text_body: Contenido en texto plano (opcional)
    
    Returns:
        dict: Respuesta de Mailgun
    """
    try:
        response = requests.post(
            f"{MAILGUN_BASE_URL}/v3/{MAILGUN_DOMAIN}/messages",
            auth=("api", MAILGUN_API_KEY),
            data={
                "from": MAILGUN_FROM_EMAIL,
                "to": to_email,
                "subject": subject,
                "html": html_body,
                "text": text_body or subject,
            }
        )
        
        if response.status_code == 200:
            print(f"✅ Email enviado a {to_email}: {subject}")
            return {"success": True, "message_id": response.json().get("id")}
        else:
            print(f"❌ Error enviando email: {response.status_code} - {response.text}")
            return {"success": False, "error": response.text}
            
    except Exception as e:
        print(f"❌ Excepción enviando email: {str(e)}")
        return {"success": False, "error": str(e)}


def send_booking_confirmation(
    to_email: str,
    booking_id: int,
    customer_name: str,
    pickup_address: str,
    destination_address: str,
    pickup_time: str,
    vehicle_name: str,
    price: float,
) -> dict:
    """
    Envía email de confirmación de reserva
    """
    subject = f"Booking Confirmation #{booking_id} - VaneLux"
    
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f8fafc; padding: 30px; border-radius: 0 0 10px 10px; }}
            .booking-details {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; }}
            .detail-row {{ padding: 10px 0; border-bottom: 1px solid #e2e8f0; }}
            .detail-label {{ font-weight: bold; color: #1e3a8a; }}
            .price {{ font-size: 24px; color: #059669; font-weight: bold; }}
            .footer {{ text-align: center; color: #64748b; margin-top: 30px; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>🚗 VaneLux Luxury Transportation</h1>
                <p>Booking Confirmed!</p>
            </div>
            <div class="content">
                <p>Dear {customer_name},</p>
                <p>Thank you for choosing VaneLux! Your booking has been confirmed.</p>
                
                <div class="booking-details">
                    <h2>Booking Details</h2>
                    <div class="detail-row">
                        <span class="detail-label">Booking ID:</span> #{booking_id}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Pickup:</span> {pickup_address}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Destination:</span> {destination_address}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Date & Time:</span> {pickup_time}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Vehicle:</span> {vehicle_name}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Total:</span> <span class="price">${price:.2f}</span>
                    </div>
                </div>
                
                <p>Your driver will be assigned shortly and you'll receive a notification.</p>
                <p>If you have any questions, please contact us at +1 917 599-5522</p>
                
                <div class="footer">
                    <p>VaneLux - Luxury Transportation Services</p>
                    <p>New York, NY | www.vanelux.com</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    text_body = f"""
    VaneLux - Booking Confirmation
    
    Booking ID: #{booking_id}
    Pickup: {pickup_address}
    Destination: {destination_address}
    Date & Time: {pickup_time}
    Vehicle: {vehicle_name}
    Total: ${price:.2f}
    
    Thank you for choosing VaneLux!
    Contact: +1 917 599-5522
    """
    
    return send_email(to_email, subject, html_body, text_body)


def send_payment_confirmation(
    to_email: str,
    booking_id: int,
    customer_name: str,
    amount: float,
    payment_method: str = "Credit Card",
) -> dict:
    """
    Envía email de confirmación de pago
    """
    subject = f"Payment Confirmed - Booking #{booking_id}"
    
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #059669 0%, #10b981 100%); color: white; padding: 30px; text-align: center; border-radius: 10px 10px 0 0; }}
            .content {{ background: #f0fdf4; padding: 30px; border-radius: 0 0 10px 10px; }}
            .payment-box {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; text-align: center; }}
            .amount {{ font-size: 36px; color: #059669; font-weight: bold; }}
            .checkmark {{ font-size: 64px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <div class="checkmark">✓</div>
                <h1>Payment Successful!</h1>
            </div>
            <div class="content">
                <p>Dear {customer_name},</p>
                <p>Your payment has been processed successfully.</p>
                
                <div class="payment-box">
                    <p>Amount Paid</p>
                    <div class="amount">${amount:.2f}</div>
                    <p style="color: #64748b;">Booking #{booking_id}</p>
                    <p style="color: #64748b;">Payment Method: {payment_method}</p>
                </div>
                
                <p>You will receive your booking confirmation shortly.</p>
                <p>Thank you for choosing VaneLux!</p>
            </div>
        </div>
    </body>
    </html>
    """
    
    return send_email(to_email, subject, html_body)
