-- Hacer que user_id sea nullable en vlx_bookings para permitir guest bookings
ALTER TABLE vlx_bookings 
ALTER COLUMN user_id DROP NOT NULL;

-- Verificar el cambio
SELECT column_name, is_nullable, data_type 
FROM information_schema.columns 
WHERE table_name = 'vlx_bookings' AND column_name = 'user_id';
