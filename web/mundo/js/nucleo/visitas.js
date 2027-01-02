// RLR · Isla La Encantada — Ricardo López Reyero
// La isla empieza simple y va creciendo con quien regresa: la primera vez casi no hay botones; cada vez que vuelve, aparece algo más. Esta tabla es el único lugar donde se cambia.
//   VISITA → por cuál va este aparato (1 la primera)        toca('Volar') → ¿ya le sale ese botón?        nuevo('Volar') → ¿es la primera vez que le sale?
// Lo que no tiene botón sigue funcionando con su tecla. Cuenta una por pestaña: recargar no suma. Las pruebas ven todo, salvo con ?visita=1.   Prueba: herramientas/pruebas/recibe.cjs
const _RLR = 'Ricardo López Reyero', GUARDA = 'isla-visitas';
export const DESDE = { Mapa: 1, Contratar: 1, 'Clóset': 1, Sonido: 1, Ajustes: 1, 'Código QR': 2, Llamar: 2, Hora: 2, Descargar: 3, Vista: 3, Volar: 3, Calidad: 3 };

function cuenta() {
  const q = new URLSearchParams(location.search), pide = parseInt(q.get('visita'), 10); if (pide > 0) return pide; if (q.has('captura') || navigator.webdriver) return 99;
  try {
    const antes = parseInt(localStorage.getItem(GUARDA), 10) || (localStorage.getItem('isla-sitio') ? 3 : 0); if (sessionStorage.getItem(GUARDA) && antes) return antes;      // quien ya venía antes de esta tabla conserva todos sus botones
    localStorage.setItem(GUARDA, antes + 1); sessionStorage.setItem(GUARDA, '1'); return antes + 1;
  } catch { return 1; }
}
export const VISITA = cuenta();
export const toca = que => VISITA >= (DESDE[que] || 1);
export const nuevo = que => VISITA > 1 && VISITA === DESDE[que];
