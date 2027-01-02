// RLR · Isla La Encantada — Ricardo López Reyero
// Qué versión de los Términos (web/terminos) y del Aviso de privacidad (web/privacidad) está vigente. Es la fecha que dicen las dos páginas.
// Si cambia algo que a la gente le importe, se cambia aquí y en las dos páginas: a todos se les vuelve a pedir que acepten al entrar (lo vigila pruebas/privacidad.mjs).
//   ACUERDO → '2027-01-03' · aceptado() → ¿este navegador ya aceptó ésta? · acepta() → lo apunta (al entrar se guarda también en la plaza, con la hora)
const _RLR = 'Ricardo López Reyero';
export const ACUERDO = '2027-01-03';
export const queAcepto = () => { try { return localStorage.getItem('isla-acepto') || ''; } catch { return ''; } };
export const aceptado = () => queAcepto() === ACUERDO;
export const acepta = () => { try { localStorage.setItem('isla-acepto', ACUERDO); } catch { /* sin memoria: se le vuelve a preguntar */ } };
