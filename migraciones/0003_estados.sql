-- RLR · Isla La Encantada · base D1 `isla` — Ricardo López Reyero
-- Cómo dejaron los visitantes las llaves, apagadores y lámparas de la isla (ver src/estados.js y web/mundo/js/nucleo/estados.js).
-- Una fila por cosa que alguien movió; caduca sola (`hasta`). No guarda quién fue.
CREATE TABLE IF NOT EXISTS estados (
  id    TEXT PRIMARY KEY,           -- clase:pieza:número, p. ej. r:ala_3:12
  v     INTEGER NOT NULL,           -- valor, según su clase
  f     INTEGER,                    -- paso de la rutina en que se movió (sólo áreas comunes)
  t     INTEGER NOT NULL,           -- cuándo (ms)
  hasta INTEGER NOT NULL            -- cuándo deja de valer (ms)
) WITHOUT ROWID;
