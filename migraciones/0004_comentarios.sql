-- RLR · Isla La Encantada · base D1 `isla` — Ricardo López Reyero
-- Lo que la gente escribe en Ajustes → Sugerencias y comentarios (ver src/comentarios.js). Sin nombre, sin cuenta y sin correo de nadie.
CREATE TABLE IF NOT EXISTS comentarios (
  cid     TEXT PRIMARY KEY,                  -- lo pone la página: si se cae la red y lo repite, es el mismo
  folio   TEXT NOT NULL UNIQUE,              -- el que sale en el asunto del correo
  gusta TEXT NOT NULL DEFAULT '', no_gusta TEXT NOT NULL DEFAULT '', pondria TEXT NOT NULL DEFAULT '', cambiaria TEXT NOT NULL DEFAULT '', piropo TEXT NOT NULL DEFAULT '',
  t       INTEGER NOT NULL,                  -- cuándo (ms)
  estado  TEXT NOT NULL DEFAULT 'espera',    -- espera | saliendo | enviado
  toca    INTEGER NOT NULL DEFAULT 0         -- último intento de mandarlo al correo (ms)
) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS comentarios_estado ON comentarios (estado, toca);
CREATE INDEX IF NOT EXISTS comentarios_t ON comentarios (t);
-- El resumen del mes: cuántas partes lleva mandadas y si ya quedó
CREATE TABLE IF NOT EXISTS comentarios_resumen (mes TEXT PRIMARY KEY, partes INTEGER NOT NULL DEFAULT 0, listo INTEGER NOT NULL DEFAULT 0, toca INTEGER NOT NULL DEFAULT 0) WITHOUT ROWID;
