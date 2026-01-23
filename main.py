"""
BACKEND VANELUX - FASTAPI + SUPABASE
=====================================
Arquitectura: Igual a ConexaShip
- Backend: FastAPI en Railway
- Base de datos: Supabase (PostgreSQL)
- Frontend: Flutter Web en Netlify
- Dominio: GoDaddy → Netlify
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

# ==============================================================================
# CONFIGURACIÓN
# ==============================================================================

load_dotenv()
SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")
SECRET_KEY = os.getenv("SECRET_KEY", "vanelux_secret_key_2025")
ALGORITHM = "HS256"
STRIPE_SECRET_KEY = os.getenv("STRIPE_SECRET_KEY")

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
async def create_booking(booking: BookingCreate, user_id: int = Depends(get_current_user)):
    """
    Crea una nueva reserva para el usuario autenticado.
    Requiere token JWT en el header: Authorization: Bearer <token>
    """
    try:
        booking_data = {
            "user_id": user_id,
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
            "status": "pending"
        }
        
        # Insertar en Supabase
        response = supabase.table("vlx_bookings").insert(booking_data).execute()
        
        if response.data and len(response.data) > 0:
            return {"booking": response.data[0]}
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

# ==============================================================================
# STRIPE PAYMENTS
# ==============================================================================

class PaymentIntentRequest(BaseModel):
    amount: float  # Monto en dólares
    currency: str = "usd"
    booking_id: Optional[int] = None
    customer_email: Optional[str] = None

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
# INICIO DEL SERVIDOR
# ==============================================================================

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=3000)
