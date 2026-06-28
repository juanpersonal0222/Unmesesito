-- ============================================================
-- MIGRACIÓN V2: Misiones Permanentes + Galería
-- Ejecutar en el SQL Editor de Supabase DESPUÉS del schema base
-- ============================================================

-- 1. MISIONES PERMANENTES (se repiten cada día, acumulables)
CREATE TABLE IF NOT EXISTS misiones_permanentes (
    id SERIAL PRIMARY KEY,
    titulo TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    puntos_por_vez INT NOT NULL DEFAULT 10,
    bonus_fin_mes INT NOT NULL DEFAULT 50
);

CREATE TABLE IF NOT EXISTS registro_permanentes (
    id SERIAL PRIMARY KEY,
    mision_id INT REFERENCES misiones_permanentes(id) ON DELETE CASCADE,
    jugador_nombre TEXT NOT NULL,
    fecha DATE NOT NULL,
    UNIQUE(mision_id, jugador_nombre, fecha)
);

-- 2. GALERÍA DE FOTOS
CREATE TABLE IF NOT EXISTS galeria (
    id SERIAL PRIMARY KEY,
    subido_por TEXT NOT NULL,
    descripcion TEXT DEFAULT '',
    storage_path TEXT NOT NULL,
    public_url TEXT NOT NULL,
    fecha_subida TIMESTAMP DEFAULT NOW()
);

-- 3. MISIONES PERMANENTES INICIALES
INSERT INTO misiones_permanentes (titulo, descripcion, puntos_por_vez, bonus_fin_mes) VALUES
('Primero en dar los Buenos Días',
 'El primero en enviar un mensaje de buenos días antes de las 10:00 AM. Cada día que lo hagas primero sumas puntos. Quien más veces lo haga en el mes gana un bonus enorme.',
 10, 100),
('Primero en dar las Buenas Noches',
 'El primero en decir buenas noches con un mensaje cariñoso antes de dormir. Cada día que seas el primero acumulas.',
 10, 80),
('Llamada del Día',
 'Hacer al menos una llamada o videollamada de mínimo 5 minutos. Se registra una vez por día.',
 15, 120);

-- 4. TABLA DE CANJES (para canjear el mismo premio varias veces)
CREATE TABLE IF NOT EXISTS canjes (
    id SERIAL PRIMARY KEY,
    premio_id INT REFERENCES tienda_premios(id) ON DELETE CASCADE,
    jugador_nombre TEXT NOT NULL,
    fecha TIMESTAMP DEFAULT NOW()
);
