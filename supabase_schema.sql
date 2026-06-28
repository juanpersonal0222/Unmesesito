-- ============================================================
-- SCRIPT COMPLETO: PASAPORTE DEL AMOR - EDICIÓN CUMARAL 2026
-- Ejecutar en el SQL Editor de Supabase (todo en una sola vez)
-- ============================================================

-- 1. CREACIÓN DE TABLAS
CREATE TABLE IF NOT EXISTS perfiles (
    id SERIAL PRIMARY KEY,
    nombre TEXT UNIQUE NOT NULL,
    puntos_actuales INT DEFAULT 0,
    puntos_totales_ganados INT DEFAULT 0
);

CREATE TABLE IF NOT EXISTS misiones (
    id SERIAL PRIMARY KEY,
    frecuencia TEXT NOT NULL,
    dia_numero INT,
    fecha_desbloqueo DATE NOT NULL,
    titulo TEXT NOT NULL,
    descripcion TEXT NOT NULL,
    puntos INT NOT NULL,
    completada_juan BOOLEAN DEFAULT FALSE,
    completada_majo BOOLEAN DEFAULT FALSE,
    evidencia_url TEXT DEFAULT NULL
);

CREATE TABLE IF NOT EXISTS tienda_premios (
    id SERIAL PRIMARY KEY,
    nombre_premio TEXT NOT NULL,
    costo_puntos INT NOT NULL,
    descripcion TEXT NOT NULL,
    comprado_por TEXT DEFAULT NULL
);

-- 2. DATOS INICIALES (SEMILLA)

-- 2a. Perfiles
INSERT INTO perfiles (nombre, puntos_actuales, puntos_totales_ganados) VALUES 
('Juan Andrés', 0, 0),
('María José', 0, 0)
ON CONFLICT (nombre) DO NOTHING;

-- 2b. Misiones (30 Diarias, 4 Semanales, 1 Mensual)
INSERT INTO misiones (frecuencia, dia_numero, fecha_desbloqueo, titulo, descripcion, puntos) VALUES
-- MISIONES DIARIAS (10-20 pts)
('Diaria', 1, '2026-06-28', '¡Buenos días, mi amor!', 'El primero en enviar un mensaje de buenos días con un audio de más de 15 segundos gana los puntos de hoy.', 15),
('Diaria', 2, '2026-06-29', 'Foto Random/Rara', 'Enviar una foto instantánea haciendo una mueca o en una situación divertida de su día. Sin filtros.', 10),
('Diaria', 3, '2026-06-30', 'Anécdota del Pasado', 'Enviar un audio contando un recuerdo feliz o vergonzoso de la infancia que el otro no sepa.', 15),
('Diaria', 4, '2026-07-01', 'Captura de Pantalla Sincronizada', 'Tomar una captura de pantalla de sus celulares exactamente a la misma hora (ej. 11:11 o las 4:20) compartiendo pantalla.', 10),
('Diaria', 5, '2026-07-02', 'Canción del Día', 'Dedicar una canción que describa cómo te sientes hoy respecto a la distancia y explicar por qué por mensaje.', 15),
('Diaria', 6, '2026-07-03', 'Playlist Compartida', 'Agregar 3 canciones nuevas a una playlist conjunta de Spotify ideal para escuchar mientras están lejos.', 15),
('Diaria', 7, '2026-07-04', 'Outfit Combinado', 'Mandarse una foto vistiendo una prenda del mismo color (o similar) sin haberse puesto de acuerdo antes.', 15),
('Diaria', 8, '2026-07-05', 'Almuerzo Visual', 'Mandarse mutuamente una foto estética de lo que están almorzando hoy antes de dar el primer bocado.', 10),
('Diaria', 9, '2026-07-06', 'Trivia de Pareja', 'Hacerle 3 preguntas rápidas sobre tus gustos al otro en una llamada. Si las responde bien, ambos ganan los puntos.', 20),
('Diaria', 10, '2026-07-07', 'El Mensaje Oculto', 'Escribir un mensaje lindo pero usando solo emojis. El otro tiene que adivinar la frase exacta por audio.', 15),
('Diaria', 11, '2026-07-08', 'Estudiar/Trabajar Juntos', 'Hacer una sesión de videollamada de mínimo 45 minutos enfocados en sus cosas, haciéndose compañía en silencio.', 15),
('Diaria', 12, '2026-07-09', 'Selfie con un Objeto Común', 'Tomarse una foto con algo que el otro te haya regalado o que te recuerde mucho a Cumaral.', 15),
('Diaria', 13, '2026-07-10', 'Chiste Malo', 'Enviar un audio contando el chiste más flojo o malo que se sepan. El objetivo es hacer reír por lo malo que es.', 10),
('Diaria', 14, '2026-07-11', 'Planos a Futuro', 'Escribir una lista de 3 lugares nuevos a los que les gustaría ir juntos cuando se vuelvan a ver.', 15),
('Diaria', 15, '2026-07-12', 'Cuidado Mutuo', 'Recordarle al otro que tome agua, descanse o coma a sus horas. Mandar captura del recordatorio cariñoso.', 10),
('Diaria', 16, '2026-07-13', 'Mensaje de Voz de 1 Minuto', 'Enviar un audio diciendo exactamente durante 1 minuto entero (60 segundos exactos en WhatsApp) por qué te gusta el otro.', 20),
('Diaria', 17, '2026-07-14', 'Meme Personalizado', 'Crear o buscar un meme que describa perfectamente una situación interna o un chiste que solo ustedes dos entiendan.', 15),
('Diaria', 18, '2026-07-15', 'Dato Curioso', 'Investigar un dato curioso del mundo (o de videojuegos/ciencia) y explicárselo al otro en una nota de voz.', 10),
('Diaria', 19, '2026-07-16', 'Agradecimiento', 'Decirle al otro tres cosas específicas que agradeces de tenerlo en tu vida hoy.', 15),
('Diaria', 20, '2026-07-17', 'Pregunta Profunda', 'Hacer una pregunta sobre el futuro, la vida o los sentimientos, y dedicarle al menos 10 minutos a debatirla.', 20),
('Diaria', 21, '2026-07-18', 'Captura de Minecraft', 'Si entraron a jugar, tomar una captura de pantalla de sus skins mirándose o haciendo algo chistoso.', 15),
('Diaria', 22, '2026-07-19', 'Dibujo Rápido', 'Dibujar al otro usando una app del celular o un papel en menos de 2 minutos. Mandar foto del resultado.', 15),
('Diaria', 23, '2026-07-20', 'El Clon del Almuerzo', 'Intentar comer exactamente lo mismo (o algo muy parecido, ej: hamburguesa, pasta) el mismo día.', 15),
('Diaria', 24, '2026-07-21', 'Imitación con Audio', 'Mandar un audio imitando una frase, un tic o una forma de hablar típica del otro. El otro califica.', 15),
('Diaria', 25, '2026-07-22', 'Foto de la Ventana', 'Mandar una foto del cielo o de la vista desde tu ventana en este momento para compartir el mismo cielo.', 10),
('Diaria', 26, '2026-07-23', 'Recordatorio de Reencuentro', 'Calcular los días exactos que faltan y escribir un mensaje sobre lo primero que quieres hacer al abrazarlo/a.', 15),
('Diaria', 27, '2026-07-24', 'Video de 5 Segundos', 'Grabar un minivideo saludando a la cámara mandando un beso o un saludo especial.', 15),
('Diaria', 28, '2026-07-25', 'Noche de Desvelados', 'Quedarse hablando por chat o llamada hasta pasada la medianoche compartiendo anécdotas de terror o risas.', 20),
('Diaria', 29, '2026-07-26', 'Carta Express', 'Escribir un párrafo largo e inspirador a mano, tomarle foto y enviarlo antes de dormir.', 20),
('Diaria', 30, '2026-07-27', 'La Última Espera', 'Mandar un mensaje de texto masivo detallando qué fue lo que más te gustó de jugar este pasaporte durante el mes.', 20),

-- MISIONES SEMANALES (45-60 pts)
('Semanal', 1, '2026-06-28', 'Construcción en Minecraft: El Refugio', 'Entrar juntos a Minecraft y construir una casa, base o refugio que tenga espacio designado para ambos.', 50),
('Semanal', 2, '2026-07-05', 'Noche de Película Sincronizada', 'Elegir una película o serie, transmitirla en simultáneo (por Discord, Rave o llamada) comiendo crispetas.', 45),
('Semanal', 3, '2026-07-12', 'Chef a la Distancia', 'Elegir una receta fácil (ej. panqueques, pasta) y cocinarla al mismo tiempo estando en videollamada.', 50),
('Semanal', 4, '2026-07-19', 'Aventura Extrema en Minecraft', 'Ir juntos a explorar una mina profunda, conseguir diamantes o derrotar a un jefe del juego sin que ninguno muera.', 60),

-- MISIÓN MENSUAL (120 pts)
('Mensual', 1, '2026-06-28', 'Álbum del Mes Separados', 'Tomar al menos una foto/captura por cada misión hecha y armar un collage o carpeta compartida que recopile todo el mes antes del reencuentro.', 120);

-- 2c. Premios de la Tienda
INSERT INTO tienda_premios (nombre_premio, costo_puntos, descripcion) VALUES
('Vale por un Mega Abrazo Premium', 30, 'Un abrazo eterno e ininterrumpido en el momento exacto del reencuentro en julio.'),
('Vale por 10 Besos Acumulables', 50, 'Canjeables en cualquier momento del reencuentro sin derecho a reclamo del otorgante.'),
('Control Remoto de Película', 80, 'Tú eliges por completo la película o serie de la siguiente cita virtual o presencial, sin protestas.'),
('Cena de Rey/Reina (Paga el otro)', 220, 'Eliges el restaurante y lo que quieras comer en una cita presencial. El perdedor de puntos paga la cuenta completa.'),
('Regalo Sorpresa en el Reencuentro', 400, 'Un detalle físico sorpresa comprado/preparado en secreto por el otro jugador listo para el día del reencuentro.'),
('Día de Spa/Masajes en Pareja Casero', 500, 'El otro jugador se compromete a realizar una sesión completa de masajes y mimos relajantes durante una tarde entera.');
