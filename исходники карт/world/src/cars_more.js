// Многоместный транспорт: такие же записи, как в CARS, плюс seats — места пассажиров [x, y, z, поворот?]. Место водителя — seat, в seats не повторяется
const RED = "#F0503F", TEAL = "#1FB6AE", BLUE = "#0A3BFF", GOLD = "#FFC533", WHITE = "#FFF6E6", CORAL = "#FF7A59", VIO = "#7FA4FF", GREEN = "#43C463", NAVY = "#1B2C86", PINK = "#FF7AA8";
const W4 = (k, x, y, ...z) => z.flatMap((v, i) => [-x, x].map((q) => [k, q, y, v, ...(i ? [] : [1])]));
export const MORE = {
  jeep: { c: [GOLD, TEAL, CORAL, BLUE, GREEN, WHITE], len: 5.5, wid: 2.6, tall: 3.2, rad: 1.75, r: 0.56, pose: "sit", seat: [-0.6, 1.02, 0.3], seats: [[0.6, 1.02, 0.3], [-0.6, 1.02, -0.95], [0.6, 1.02, -0.95], [0, 1.75, -2.25]], w: W4("wh_big", 1.0, 0.56, 1.75, -1.75), sway: 1 },
  van: { c: [BLUE, TEAL, CORAL, GOLD, GREEN, PINK], len: 5.9, wid: 2.6, tall: 3.9, rad: 1.8, r: 0.47, pose: "sit", seat: [-0.56, 0.87, 1.3], seats: [[0.56, 0.87, 1.3], ...[0.12, -1.06, -2.24].flatMap((z) => [[-0.56, 0.87, z], [0.56, 0.87, z]])], w: W4("wh_car", 1.05, 0.47, 1.78, -1.85), sway: 0.7 },
  bus: { c: [BLUE, RED, TEAL, CORAL, GREEN, VIO], len: 6.7, wid: 3.8, tall: 4.5, rad: 2.3, r: 0.56, pose: "sit", seat: [0, 1.18, 2.24], seats: [[1.32, 1], [1.5, -0.18], [1.68, -1.36], [1.86, -2.54]].flatMap(([y, z]) => [[-1.15, y, z], [0, y, z], [1.15, y, z]]), w: W4("wh_big", 1.52, 0.56, 2.1, -1.35, -2.55), sway: 0.45 },
  limo: { c: [NAVY, WHITE, RED, GOLD, VIO, TEAL], len: 9, wid: 2.5, tall: 2.45, rad: 1.8, r: 0.47, pose: "sit", seat: [-0.58, 0.95, 1.45], seats: [[0.58, 0.95, 1.45], [-0.58, 0.95, -0.1, Math.PI], [0.58, 0.95, -0.1, Math.PI], [-0.58, 0.95, -1.6], [0.58, 0.95, -1.6], [0, 1.25, -2.85]], w: W4("wh_car", 1.0, 0.47, 3.2, -2.65, -3.62), sway: 0.4 },
  banana: { c: ["#FFD23D", CORAL, GREEN, PINK, TEAL, VIO], len: 9, wid: 2.35, tall: 2.3, rad: 1.7, r: 0.2, pose: "bike", seat: [0, 1.28, 2.75], seats: [[0, 1.22, 1.65], [0, 1.18, 0.55], [0, 1.18, -0.55], [0, 1.22, -1.65], [0, 1.28, -2.75]], w: [], prop: [0, -0.05, -4.34], sea: 1, sway: 0 },
};
// место [x, y, z, поворот] → что отдать кукле, стоящей корнем в центре машины: root.rotation.y = r (плюс поворот машины), doll.sit(pose, p)
export const seatAt = (s) => { const r = s[3] || 0, c = Math.cos(r), n = Math.sin(r); return { r, p: [s[0] * c - s[2] * n, s[1], s[0] * n + s[2] * c] }; };
