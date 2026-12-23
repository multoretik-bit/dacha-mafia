// Реестр наборов для настольных игр и общие мелочи для них. Договор — в S/PLAY.md, раздел «Договор кода»
export const SETS = {};
// ближайшая точка из списка [{x,z,…}] к месту касания, не дальше max
export const near = (p, L, max = 1e9) => { let b = null, bd = max; for (const q of L) { const d = Math.hypot(q.x - p.x, q.z - p.z); if (d < bd) { bd = d; b = q; } } return b; };
