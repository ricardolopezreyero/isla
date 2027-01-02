<!-- RLR · Isla La Encantada — Ricardo López Reyero -->
# Isla La Encantada · cómo se trabaja aquí

Mundo 3D caminable en el navegador (three.js, WebGL, sin compilar), publicado en isla.capitaltorreon.com/mundo.
**Antes de tocar algo, busca tu caso en [docs/18-guia-del-proyecto.md](docs/18-guia-del-proyecto.md):** dice qué archivo, qué orden y qué prueba.

## Reglas que no se rompen
1. **Un cambio, un lugar.** Dónde está cada cosa: `data/mundo.json`. Cómo se ve: `materiales/materiales.js`. Cuánto pesa: `nucleo/ajustes.js`. Si para un cambio hay que tocar dos sitios, primero se arregla eso.
2. **Un cambio sólo mueve lo que tiene junto.** Todo lo que se sortea pasa por `nucleo/sorteo.js`, con `r.en(lugar)` antes de cada cosa. Lo vigila `pruebas/vecindad.cjs`.
3. **Nada entra a la escena en frío.** Con el mundo ya abierto, lo nuevo pasa por `mundo.estrena(objeto)`; lo que se baja, por `nucleo/carga.js` (y toda la red, por `nucleo/red.js`). Si no, se congela la imagen.
4. **Ningún objeto nuevo por cuadro.** En `actualiza()` no hay `new`, ni listas, ni funciones que se creen cada vez. Movimiento siempre multiplicado por `dt`.
5. **Lo repetido se dibuja una vez** (`nucleo/lotes.js` o `InstancedMesh`). Una sola luz con sombra: el sol.
6. **Se mide, no se estima.** Antes y después, con `herramientas/pruebas/`. Un celular emulado no es un celular: decirlo.
7. **No se borra lo viejo:** se archiva en `archivo/`.
8. **Aquí no hay tallas.** Toda la ropa se acopla sola y perfecta al cuerpo de quien la trae —más busto, más alto, más chaparro—: nunca chica, nunca grande, y una prenda nunca atraviesa a otra. Lo hace `gente/medida.js` y lo vigila `pruebas/ajuste.cjs`; las faldas, al caminar y sentadas, `gente/falda.js` y `pruebas/faldas.cjs`; la entrepierna, los cuellos y las solapas, `gente/costura.js` y `pruebas/costuras.cjs`.
9. **Cuando se diseña o se viste a un avatar, mira a los ojos** de quien lo está viendo: nunca de lado (`cara.fija`).
10. Si lo bonito y lo rápido chocan, se le dice a Ricardo con una propuesta; no se decide en silencio.

## Estilo
- Español en nombres, comentarios y textos. Cada archivo empieza con `RLR · Isla La Encantada — Ricardo López Reyero` y dice para qué sirve y cómo se corre. En Python además `_RLR = "Ricardo López Reyero"`.
- 1 unidad = 1 metro. Mapa (e, n, h) → escena (x = e, y = h, z = −n). `mira` en grados: 0 norte, 90 este.
- Con Ricardo: español sencillo, sin tecnicismos, primero el resultado.

## Límites
- El repositorio es público: ni llaves, ni `.env`, ni correos nuevos, ni `herramientas/avatares/`, ni `web/avatares/`.
- En páginas, bitácora y textos públicos sólo se nombra lo que ya aparece en el mapa del mundo. Ante la duda, preguntar.
- Nada de gente real, ni desnudos. Todo lo que se baje: licencia verificada y anotada en su `CREDITOS.md`.
- Si algo cuesta dinero, primero se dice cuánto.
- En cuanto algo queda probado y junto en `main`, se publica de una vez, sin volver a preguntar (pedido de Ricardo, 29 de diciembre de 2026). Sin probar no se publica (guía, sección 6).
- Al terminar cada trabajo, lo probado se junta en `main` y se sube: el repositorio siempre va al día (pedido de Ricardo). Lo de `herramientas/avatares/` y `web/avatares/` se queda fuera.
