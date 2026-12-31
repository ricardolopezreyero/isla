<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# La voz de los habitantes (archivada el 30 de diciembre de 2026)

Se quitó a petición de Ricardo: gastaba crédito y hacía lento el mundo. Los habitantes ahora contestan por escrito, con su frase en una
burbuja sobre la cabeza y la boca moviéndose lo que tardarían en decirla.

- `servidor_voz.js` era `src/voz.js` (ruta `/api/voz`, ElevenLabs) · `voz.js` era `web/mundo/js/gente/voz.js` · `prueba_voz.mjs`, su prueba.
- Para volver a ponerla: regresar los tres archivos a su lugar, la ruta a `src/index.js`, `MODELO_VOZ`, `VOZ_TOPE_DIA` y `VOZ_TOPE_VISITANTE`
  a `wrangler.jsonc`, y en `gente/capa_charla.js` el `locutor` dentro de `dilo()`.
