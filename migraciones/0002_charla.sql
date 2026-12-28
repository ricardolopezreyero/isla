-- RLR · Isla La Encantada · base D1 `isla` — Ricardo López Reyero
-- Cuántos turnos de plática se han redactado con el modelo de lenguaje cada día (ver src/charla.js):
-- una fila por día y por visitante (llave = huella de su conexión, no se guarda la IP) y una fila «todos».
CREATE TABLE IF NOT EXISTS charla_uso (
  dia   TEXT NOT NULL,              -- AAAA-MM-DD (UTC)
  llave TEXT NOT NULL,              -- 'todos' o 'v:<huella>'
  n     INTEGER NOT NULL DEFAULT 0,
  PRIMARY KEY (dia, llave)
);
