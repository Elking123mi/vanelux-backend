"""
BACKEND VANELUX - FASTAPI + SUPABASE
=====================================
Arquitectura: Igual a ConexaShip
- Backend: FastAPI en Railway  
- Base de datos: Supabase (PostgreSQL)
- Frontend: Flutter Web en Netlify
- Dominio: GoDaddy → Netlify
- Stripe Checkout: Enabled
- Mailgun Emails: Configured
"""

import os
from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
import jwt
from dotenv import load_dotenv
from supabase import create_client, Client
from passlib.context import CryptContext
import stripe
import email_service_mailgun as email_service

# ==============================================================================
# CONFIGURACIÓN
# ==============================================================================

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SECRET_KEY = os.getenv("SECRET_KEY", "vanelux_secret_key_2025")
ALGORITHM = "HS256"
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")

# Mailgun Configuration
MAILGUN_API_KEY = os.getenv("MAILGUN_API_KEY")
MAILGUN_DOMAIN = os.getenv("MAILGUN_DOMAIN")
MAILGUN_FROM_EMAIL = os.getenv("MAILGUN_FROM_EMAIL")

# Configurar Stripe
stripe.api_key = STRIPE_SECRET_KEY

# Clientes
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
security = HTTPBearer()

# App
app = FastAPI(
    title="Vanelux API",
    description="Backend para VaneLux Luxury Transportation",
    version="1.0.0"
)

# CORS - Permitir todos los orígenes (ajustar en producción)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción: ["https://tudominio.com"]
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==============================================================================
# MODELOS PYDANTIC
# ==============================================================================

class LoginRequest(BaseModel):
    username: str
    password: str
    app: str = "vanelux"

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: dict

class BookingCreate(BaseModel):
    user_id: Optional[int] = 0
    pickup_address: str
    pickup_lat: Optional[float] = None
    pickup_lng: Optional[float] = None
    destination_address: str
    destination_lat: Optional[float] = None
    destination_lng: Optional[float] = None
    pickup_time: str
    vehicle_name: Optional[str] = None
    passengers: int = 1
    price: float
    distance_miles: Optional[float] = None
    distance_text: Optional[str] = None
    duration_text: Optional[str] = None
    service_type: Optional[str] = "standard"
    is_scheduled: bool = True
    customer_email: Optional[str] = None
    customer_name: Optional[str] = None

class PaymentIntentRequest(BaseModel):
    amount: float
    currency: str = "usd"
    booking_id: Optional[int] = None
    customer_email: Optional[str] = None

class CheckoutSessionRequest(BaseModel):
    booking_id: int
    amount: float
    currency: str = "usd"
    customer_email: Optional[str] = None
    success_url: str
    cancel_url: str

class PaymentConfirmRequest(BaseModel):
    payment_intent_id: str
    booking_id: int

# ==============================================================================
# FUNCIONES AUXILIARES
# ==============================================================================

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verifica contraseña hasheada"""
    return pwd_context.verify(plain_password, hashed_password)

def create_access_token(data: dict) -> str:
    """Crea token JWT"""
    return jwt.encode(data.copy(), SECRET_KEY, algorithm=ALGORITHM)

def decode_token(token: str) -> dict:
    """Decodifica token JWT"""
    try:
        return jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
    except jwt.PyJWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
            headers={"WWW-Authenticate": "Bearer"},
        )

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """Obtiene usuario actual desde el token JWT"""
    token = credentials.credentials
    payload = decode_token(token)
    user_id = payload.get("user_id")
    if user_id is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials",
        )
    return user_id

# ==============================================================================
# ENDPOINTS PÚBLICOS
# ==============================================================================

@app.get("/")
def root():
    return {
        "message": "Vanelux API is running",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
def health():
    return {"status": "ok", "database": "supabase"}

# ==============================================================================
# AUTENTICACIÓN
# ==============================================================================

@app.post("/api/auth/login", response_model=LoginResponse)
async def login(credentials: LoginRequest):
    """
    Autentica usuario y devuelve token JWT.
    
    El frontend debe enviar:
    - username: email del usuario
    - password: contraseña en texto plano
    - app: "vanelux" (para verificar acceso)
    """
    try:
        # Buscar usuario en Supabase
        response = supabase.table("users").select("*").or_(
            f"email.eq.{credentials.username},username.eq.{credentials.username}"
        ).eq("status", "active").execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
        
        user = response.data[0]
        
        # Verificar contraseña
        if not verify_password(credentials.password, user["password_hash"]):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid username or password"
            )
        
        # Verificar acceso a la app
        allowed_apps = user.get("allowed_apps", [])
        if credentials.app not in allowed_apps:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"User does not have access to {credentials.app}"
            )
        
        # Crear token JWT
        token_data = {
            "user_id": user["id"],
            "email": user["email"],
            "username": user["username"]
        }
        access_token = create_access_token(token_data)
        
        # Preparar respuesta
        user_data = {
            "id": user["id"],
            "username": user["username"],
            "email": user["email"],
            "full_name": user.get("full_name"),
            "roles": user.get("roles", []),
            "allowed_apps": allowed_apps
        }
        
        return LoginResponse(
            access_token=access_token,
            user=user_data
        )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Login error: {str(e)}"
        )

# ==============================================================================
# RESERVAS (BOOKINGS)
# ==============================================================================

@app.post("/api/vlx/bookings")
async def create_booking(booking: BookingCreate):
    """
    Crea una nueva reserva. Permite usuarios autenticados o guests.
    NO REQUIERE AUTENTICACIÓN - Guest checkout habilitado.
    """
    try:
        # Usar user_id del payload del booking (NULL para guests)
        user_id_value = booking.user_id if (hasattr(booking, 'user_id') and booking.user_id and booking.user_id > 0) else None
        booking_data = {
            "user_id": user_id_value,
            "pickup_address": booking.pickup_address,
            "pickup_lat": booking.pickup_lat,
            "pickup_lng": booking.pickup_lng,
            "destination_address": booking.destination_address,
            "destination_lat": booking.destination_lat,
            "destination_lng": booking.destination_lng,
            "pickup_time": booking.pickup_time,
            "vehicle_name": booking.vehicle_name,
            "passengers": booking.passengers,
            "price": booking.price,
            "distance_miles": booking.distance_miles,
            "distance_text": booking.distance_text,
            "duration_text": booking.duration_text,
            "service_type": booking.service_type,
            "is_scheduled": booking.is_scheduled,
            "status": "pending",
            "customer_email": booking.customer_email,
            "customer_name": booking.customer_name
        }
        
        # Insertar en Supabase
        response = supabase.table("vlx_bookings").insert(booking_data).execute()
        
        if response.data and len(response.data) > 0:
            created_booking = response.data[0]
            
            # Obtener email del usuario
            customer_email = booking.customer_email
            customer_name = booking.customer_name or "Customer"
            
            if not customer_email and booking_data.get("user_id"):
                # Si está logueado, obtener email de la base de datos
                user_response = supabase.table("users").select("email,full_name").eq("id", booking_data["user_id"]).execute()
                if user_response.data and len(user_response.data) > 0:
                    customer_email = user_response.data[0].get("email")
                    customer_name = user_response.data[0].get("full_name") or customer_name
            
            # Enviar email de confirmación
            if customer_email:
                try:
                    email_service.send_booking_confirmation(
                        to_email=customer_email,
                        booking_id=created_booking["id"],
                        customer_name=customer_name,
                        pickup_address=booking.pickup_address,
                        destination_address=booking.destination_address,
                        pickup_time=booking.pickup_time,
                        vehicle_name=booking.vehicle_name or "Standard Vehicle",
                        price=booking.price,
                    )
                    print(f"✅ Email de confirmación enviado a {customer_email}")
                except Exception as e:
                    print(f"⚠️ Error enviando email de confirmación: {str(e)}")
            
            return {"booking": created_booking}
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error creating booking"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating booking: {str(e)}"
        )

@app.get("/api/vlx/bookings")
async def get_bookings(
    user_id: int = Depends(get_current_user),
    status: Optional[str] = None,
    page: int = 1,
    page_size: int = 50
):
    """
    Obtiene todas las reservas del usuario autenticado.
    Requiere token JWT en el header: Authorization: Bearer <token>
    """
    try:
        # Construir query
        query = supabase.table("vlx_bookings").select("*").eq("user_id", user_id)
        
        if status:
            query = query.eq("status", status)
        
        # Paginación
        start = (page - 1) * page_size
        end = start + page_size - 1
        
        # Ejecutar query
        response = query.order("created_at", desc=True).range(start, end).execute()
        
        return {"bookings": response.data}
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching bookings: {str(e)}"
        )

@app.get("/api/vlx/bookings/{booking_id}")
async def get_booking(booking_id: int, user_id: int = Depends(get_current_user)):
    """
    Obtiene una reserva específica del usuario autenticado.
    """
    try:
        response = supabase.table("vlx_bookings").select("*").eq("id", booking_id).eq("user_id", user_id).execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )
        
        return {"booking": response.data[0]}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error fetching booking: {str(e)}"
        )

@app.post("/api/v1/vlx/bookings/{booking_id}/send-confirmation")
async def send_booking_confirmation_endpoint(booking_id: int):
    """
    Envía email de confirmación para un booking existente.
    NO requiere autenticación - puede ser usado por guests.
    """
    try:
        # Obtener booking de la base de datos
        response = supabase.table("vlx_bookings").select("*").eq("id", booking_id).execute()
        
        if not response.data or len(response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking #{booking_id} not found"
            )
        
        booking = response.data[0]
        
        # Obtener email del usuario o guest
        customer_email = None
        customer_name = "Customer"
        
        # Prioridad 1: Guest email (si existe)
        if booking.get("guest_email"):
            customer_email = booking["guest_email"]
            if booking.get("guest_first_name") and booking.get("guest_last_name"):
                customer_name = f"{booking['guest_first_name']} {booking['guest_last_name']}"
            elif booking.get("guest_first_name"):
                customer_name = booking["guest_first_name"]
        
        # Prioridad 2: Usuario registrado
        elif booking.get("user_id") and booking["user_id"] > 0:
            user_response = supabase.table("users").select("email,full_name").eq("id", booking["user_id"]).execute()
            if user_response.data and len(user_response.data) > 0:
                customer_email = user_response.data[0].get("email")
                customer_name = user_response.data[0].get("full_name") or customer_name
        
        if not customer_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No email address found for this booking"
            )
        
        # Verificar si Mailgun está configurado
        if not MAILGUN_API_KEY or not MAILGUN_DOMAIN:
            return {
                "success": True,
                "message": f"Email service not configured (would send to {customer_email})",
                "booking_id": booking_id,
                "warning": "MAILGUN_API_KEY or MAILGUN_DOMAIN not set"
            }
        
        # Enviar email de confirmación
        email_sent = email_service.send_booking_confirmation(
            to_email=customer_email,
            booking_id=booking_id,
            customer_name=customer_name,
            pickup_address=booking.get("pickup_address", "N/A"),
            destination_address=booking.get("destination_address", "N/A"),
            pickup_time=booking.get("pickup_time", "N/A"),
            vehicle_name=booking.get("vehicle_name", "Standard Vehicle"),
            price=booking.get("price", 0.0)
        )
        
        if email_sent:
            return {
                "success": True,
                "message": f"Confirmation email sent to {customer_email}",
                "booking_id": booking_id
            }
        else:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to send email"
            )
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending confirmation email: {str(e)}"
        )

# ==============================================================================
# STRIPE PAYMENTS (VLX ROUTES)
# ==============================================================================

@app.get("/api/v1/vlx/payments/stripe/config")
async def get_stripe_config():
    """
    Devuelve la configuración pública de Stripe
    """
    return {
        "publishable_key": os.getenv("STRIPE_PUBLISHABLE_KEY"),
        "currency": "usd"
    }

@app.post("/api/v1/vlx/payments/stripe/create-intent")
async def create_stripe_payment_intent(payment_request: PaymentIntentRequest):
    """
    Crea un Payment Intent de Stripe
    """
    try:
        amount_cents = int(payment_request.amount * 100)
        
        intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency=payment_request.currency,
            automatic_payment_methods={"enabled": True},
            metadata={
                "booking_id": str(payment_request.booking_id) if payment_request.booking_id else "guest",
                "customer_email": payment_request.customer_email or "guest@vanelux.com"
            }
        )
        
        return {
            "client_secret": intent.client_secret,
            "payment_intent_id": intent.id
        }
    
    except stripe.error.StripeError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stripe error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating payment intent: {str(e)}"
        )

@app.post("/api/v1/vlx/payments/stripe/create-checkout-session")
async def create_checkout_session(checkout_request: CheckoutSessionRequest):
    """
    Crea una Checkout Session de Stripe para redirigir al usuario
    """
    try:
        print(f"🔵 Creating checkout session for booking {checkout_request.booking_id}")
        amount_cents = int(checkout_request.amount * 100)
        print(f"🔵 Amount: ${checkout_request.amount} = {amount_cents} cents")
        
        session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': checkout_request.currency,
                    'product_data': {
                        'name': 'VaneLux Transportation Service',
                        'description': f'Booking #{checkout_request.booking_id}',
                    },
                    'unit_amount': amount_cents,
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=checkout_request.success_url,
            cancel_url=checkout_request.cancel_url,
            customer_email=checkout_request.customer_email,
            metadata={
                'booking_id': str(checkout_request.booking_id)
            }
        )
        
        print(f"✅ Checkout session created: {session.id}")
        print(f"✅ Checkout URL: {session.url}")
        
        return {
            "session_id": session.id,
            "url": session.url
        }
    
    except stripe.error.StripeError as e:
        print(f"❌ Stripe error: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stripe error: {str(e)}"
        )
    except Exception as e:
        print(f"❌ Exception: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating checkout session: {str(e)}"
        )

@app.post("/api/v1/vlx/payments/stripe/confirm")
async def confirm_stripe_payment(confirm_request: PaymentConfirmRequest):
    """
    Confirma el pago de Stripe y envía email de confirmación
    """
    try:
        # Verificar el estado del Payment Intent
        intent = stripe.PaymentIntent.retrieve(confirm_request.payment_intent_id)
        
        if intent.status == "succeeded":
            # Actualizar booking
            supabase.table("vlx_bookings").update({
                "status": "confirmed",
                "payment_status": "paid",
                "payment_intent_id": confirm_request.payment_intent_id,
                "updated_at": datetime.utcnow().isoformat()
            }).eq("id", confirm_request.booking_id).execute()
            
            # Obtener datos del booking para el email
            booking_response = supabase.table("vlx_bookings").select("*").eq("id", confirm_request.booking_id).execute()
            
            if booking_response.data and len(booking_response.data) > 0:
                booking = booking_response.data[0]
                customer_email = None
                customer_name = "Customer"
                
                # Intentar obtener email del usuario
                if booking.get("user_id"):
                    user_response = supabase.table("users").select("email,full_name").eq("id", booking["user_id"]).execute()
                    if user_response.data and len(user_response.data) > 0:
                        customer_email = user_response.data[0].get("email")
                        customer_name = user_response.data[0].get("full_name") or customer_name
                
                # Si no hay email de usuario, usar el del metadata de Stripe
                if not customer_email:
                    customer_email = intent.metadata.get("customer_email")
                
                # Enviar email de confirmación de pago
                if customer_email and customer_email != "guest@vanelux.com":
                    try:
                        email_service.send_payment_confirmation(
                            to_email=customer_email,
                            booking_id=confirm_request.booking_id,
                            customer_name=customer_name,
                            amount=booking.get("price", 0),
                            payment_method="Credit Card"
                        )
                        print(f"✅ Email de pago confirmado enviado a {customer_email}")
                    except Exception as e:
                        print(f"⚠️ Error enviando email de pago: {str(e)}")
            
            return {
                "success": True,
                "message": "Payment confirmed successfully",
                "payment_intent_id": confirm_request.payment_intent_id
            }
        else:
            return {
                "success": False,
                "message": f"Payment status: {intent.status}"
            }
    
    except stripe.error.StripeError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stripe error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error confirming payment: {str(e)}"
        )

# ==============================================================================
# STRIPE PAYMENTS (OLD ROUTES - DEPRECATED)
# ==============================================================================

@app.post("/api/v1/create-payment-intent")
async def create_payment_intent(payment_request: PaymentIntentRequest):
    """
    Crea un Payment Intent de Stripe para procesar el pago.
    """
    try:
        # Convertir dólares a centavos (Stripe usa centavos)
        amount_cents = int(payment_request.amount * 100)
        
        # Crear Payment Intent
        intent = stripe.PaymentIntent.create(
            amount=amount_cents,
            currency=payment_request.currency,
            automatic_payment_methods={"enabled": True},
            metadata={
                "booking_id": str(payment_request.booking_id) if payment_request.booking_id else "guest",
                "customer_email": payment_request.customer_email or "guest@vanelux.com"
            }
        )
        
        return {
            "clientSecret": intent.client_secret,
            "paymentIntentId": intent.id
        }
    
    except stripe.error.StripeError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stripe error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error creating payment intent: {str(e)}"
        )

@app.post("/api/v1/confirm-payment")
async def confirm_payment(payment_intent_id: str, booking_id: Optional[int] = None):
    """
    Confirma el pago y actualiza el estado de la reserva.
    """
    try:
        # Verificar el estado del Payment Intent
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        if intent.status == "succeeded":
            # Si hay booking_id, actualizar el estado
            if booking_id:
                supabase.table("vlx_bookings").update({
                    "status": "confirmed",
                    "payment_status": "paid",
                    "payment_intent_id": payment_intent_id,
                    "updated_at": datetime.utcnow().isoformat()
                }).eq("id", booking_id).execute()
            
            return {
                "success": True,
                "message": "Payment confirmed successfully",
                "payment_intent_id": payment_intent_id
            }
        else:
            return {
                "success": False,
                "message": f"Payment status: {intent.status}"
            }
    
    except stripe.error.StripeError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Stripe error: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error confirming payment: {str(e)}"
        )

# ==============================================================================
# SEND EMAIL CONFIRMATION
# ==============================================================================

@app.post("/api/v1/vlx/bookings/{booking_id}/send-confirmation")
async def send_booking_confirmation_email(booking_id: int):
    """
    Envía email de confirmación para un booking después del pago exitoso
    """
    try:
        print(f"📧 Sending confirmation email for booking #{booking_id}")
        
        # Obtener los datos del booking
        booking_response = supabase.table("vlx_bookings").select("*").eq("id", booking_id).execute()
        
        if not booking_response.data or len(booking_response.data) == 0:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Booking #{booking_id} not found"
            )
        
        booking = booking_response.data[0]
        customer_email = booking.get("customer_email")
        
        if not customer_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Booking #{booking_id} has no customer email"
            )
        
        print(f"📧 Sending to: {customer_email}")
        
        # Enviar email usando Mailgun
        result = await send_booking_confirmation(
            to_email=customer_email,
            booking_id=booking_id,
            pickup_location=booking.get("pickup_address", "N/A"),
            destination=booking.get("destination_address", "N/A"),
            pickup_time=booking.get("pickup_datetime", "N/A"),
            vehicle_type=booking.get("vehicle_type", "N/A"),
            total_price=booking.get("total_price", 0),
            customer_name=booking.get("customer_name", "Customer")
        )
        
        print(f"✅ Email sent successfully to {customer_email}")
        
        return {
            "success": True,
            "message": f"Confirmation email sent to {customer_email}",
            "booking_id": booking_id
        }
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error sending confirmation email: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error sending confirmation email: {str(e)}"
        )

# ==============================================================================
# INICIO DEL SERVIDOR
# ==============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)
