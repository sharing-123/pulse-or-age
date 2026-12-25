// Every scene is a pure function of u in [0, 1), so each loop can be recorded frame by frame.
import * as THREE from 'three';

const TAU = Math.PI * 2, FLOOR = -3, V = (x, y, z = 0) => new THREE.Vector3(x, y, z), mix = THREE.MathUtils.lerp;
const clamp = x => Math.min(1, Math.max(0, x)), hash = (i, k = 0) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x); };
export const ease = (u, a, b) => { const x = clamp((u - a) / (b - a)); return x * x * x * (x * (6 * x - 15) + 10); };
const PULSE = new THREE.Color(0xe01238), ICE = new THREE.Color(0x4fb4ff), PEARL = new THREE.Color(0xf1ece6), GOLD = new THREE.Color(0xd9a071);
const gold = o => new THREE.MeshPhysicalMaterial({ color: 0xd59a6c, metalness: 1, roughness: 0.2, clearcoat: 0.7, clearcoatRoughness: 0.15, ...o });
const ruby = o => new THREE.MeshPhysicalMaterial({ color: 0xc00a2e, roughness: 0.16, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0x8a0420, emissiveIntensity: 0.55, ...o });
const ice = o => new THREE.MeshPhysicalMaterial({ color: 0x3f9cf0, roughness: 0.14, clearcoat: 1, clearcoatRoughness: 0.05, emissive: 0x0b4c9c, emissiveIntensity: 0.6, ...o });
const pearl = o => new THREE.MeshPhysicalMaterial({ color: 0xf1ece6, roughness: 0.28, clearcoat: 1, clearcoatRoughness: 0.08, sheen: 0.5, iridescence: 0.6, iridescenceIOR: 1.4, ...o });
const glass = o => new THREE.MeshPhysicalMaterial({ color: 0xffffff, transmission: 1, roughness: 0.03, ior: 1.45, thickness: 0.4, dispersion: 4, attenuationColor: 0xd8e6ff, attenuationDistance: 8, ...o });
const onyx = o => new THREE.MeshPhysicalMaterial({ color: 0x0c0e1a, roughness: 0.18, metalness: 0.4, clearcoat: 1, clearcoatRoughness: 0.04, ...o });
function mesh(g, m, at, shadow = true) { const x = new THREE.Mesh(g, m); if (at) x.position.copy(at); x.castShadow = x.receiveShadow = shadow; return x; }
const ring = (r, w, m = gold()) => mesh(new THREE.TorusGeometry(r, w, 18, 240), m);
const flat = (r, w, y, m) => { const x = ring(r, w, m); x.rotation.x = Math.PI / 2; x.position.y = y; return x; };
const ball = (r, m, at) => mesh(new THREE.SphereGeometry(r, 48, 32), m, at);
const rod = (a, b, r, m) => { const d = b.clone().sub(a), x = mesh(new THREE.CylinderGeometry(r, r, d.length(), 24), m, a.clone().add(b).multiplyScalar(0.5)); x.quaternion.setFromUnitVectors(V(0, 1), d.normalize()); return x; };
const plinth = (r, y = FLOOR) => { const g = new THREE.Group(); g.add(mesh(new THREE.CylinderGeometry(r, r * 1.04, 0.24, 120), onyx(), V(0, y + 0.12)), flat(r * 0.99, 0.028, y + 0.25), flat(r * 1.04, 0.02, y + 0.02)); return g; };
function ticks(r, count, long, every, m = gold(), from = 0, span = TAU) {
  const x = new THREE.InstancedMesh(new THREE.BoxGeometry(0.018, 1, 0.018), m, count), o = new THREE.Object3D();
  for (let i = 0; i < count; i++) { const a = from + span * i / (span === TAU ? count : count - 1), h = i % every ? long * 0.45 : long; o.position.set(Math.sin(a) * (r - h / 2), Math.cos(a) * (r - h / 2), 0); o.rotation.z = -a; o.scale.set(i % every ? 1 : 1.8, h, 1); o.updateMatrix(); x.setMatrixAt(i, o.matrix); }
  return x;
}

// One heartbeat, drawn. Phase runs from 0 to 1.
const WAVE = [[0.20, 0.028, 0.13], [0.332, 0.011, -0.1], [0.36, 0.012, 1], [0.39, 0.012, -0.24], [0.60, 0.05, 0.27]];
const beat = (p, w = WAVE) => { const x = p - Math.floor(p); let y = 0; for (const [c, s, h] of w) y += h * Math.exp(-((x - c) ** 2) / (2 * s * s)); return y; };
// A tube of light. The bright head runs along it and leaves an afterglow.
function light(points, color, { r = 0.03, closed = false, tail = 0.45, dim = 0.24, seg = points.length * 1.5 | 0 } = {}) {
  const m = new THREE.ShaderMaterial({ uniforms: { head: { value: 0 }, c: { value: new THREE.Color(color) }, tail: { value: tail }, dim: { value: dim }, o: { value: 1 } }, transparent: true,
    vertexShader: 'varying float x; varying vec3 n, e; void main(){ x = uv.x; vec4 p = modelViewMatrix * vec4(position, 1.0); n = normalMatrix * normal; e = -p.xyz; gl_Position = projectionMatrix * p; }',
    fragmentShader: `varying float x; varying vec3 n, e; uniform float head, tail, dim, o; uniform vec3 c;
      void main(){ float d = fract(head - x), f = exp(-d * 5.0 / tail), hot = exp(-d * 90.0) + exp(-(1.0 - d) * 420.0), k = 0.55 + 0.45 * pow(abs(dot(normalize(n), normalize(e))), 1.5);
      gl_FragColor = vec4((c * (dim + 1.9 * f) + vec3(1.0, 0.93, 0.88) * hot * 2.6) * k, o); }` });
  return mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(points, closed, 'catmullrom', 0.5), seg, r, 10, closed), m, null, false);
}
const trace = (width, beats, height, y = 0, z = 0, w) => Array.from({ length: beats * 90 + 1 }, (_, i) => V((i / (beats * 90) - 0.5) * width, y + beat(i / 90, w) * height, z));

export function heart({ model }) {
  const g = new THREE.Group(), core = new THREE.Group(), h = model.clone(true);
  const skin = [[/ventricle|chamber/i, ruby({ color: 0x7d0518, roughness: 0.34, clearcoat: 0.85, clearcoatRoughness: 0.12, emissive: 0x5a0012 })], [/atrium/i, new THREE.MeshPhysicalMaterial({ color: 0x4d0a1c, roughness: 0.36, clearcoat: 0.9, emissive: 0x24020a, emissiveIntensity: 0.5 })], [/valve/i, gold()], [/./, pearl({ color: 0xe8b8a8 })]];
  h.traverse(o => { if (o.isMesh) { const n = o.name + ' ' + (o.parent?.name || ''); o.material = skin.find(([k]) => k.test(n))[1]; o.castShadow = o.receiveShadow = true; } });
  const box = new THREE.Box3().setFromObject(h), size = box.getSize(V(0, 0)), mid = box.getCenter(V(0, 0)), s = 4.1 / size.y; h.position.sub(mid); core.add(h); core.scale.setScalar(s); core.position.y = 0.55; g.add(core);
  const R = 3.25, loop = light(Array.from({ length: 720 }, (_, i) => { const a = i / 720 * TAU, y = beat(i / 90) * 0.95; return V(Math.sin(a) * R, y, Math.cos(a) * R); }), 0xff2348, { r: 0.028, closed: true, tail: 0.5, dim: 0.3 }); loop.position.y = 0.35; loop.rotation.z = 0.1; g.add(loop);
  const halo = new THREE.Group(); halo.add(ring(3.72, 0.022), ticks(3.66, 180, 0.2, 5), ring(3.95, 0.01)); halo.position.set(0, 0.5, -1.6); g.add(halo, plinth(2.3));
  return { group: g, z: 13.2, small: 1.12, tags: [], update(u) {
    const p = (u * 8) % 1, squeeze = Math.exp(-(((p - 0.40) / 0.075) ** 2)) , fill = Math.exp(-(((p - 0.24) / 0.05) ** 2));
    core.scale.set(s * (1 - 0.062 * squeeze + 0.014 * fill), s * (1 - 0.038 * squeeze + 0.01 * fill), s * (1 - 0.062 * squeeze + 0.014 * fill)); core.rotation.y = -0.35 + Math.sin(u * TAU) * 0.42; core.rotation.z = squeeze * 0.025;
    skin[0][1].emissiveIntensity = 0.12 + 0.6 * squeeze; loop.material.uniforms.head.value = u; loop.rotation.y = -u * TAU + 0.6; halo.rotation.z = u * TAU / 36;
  } };
}

export function leads() {
  const g = new THREE.Group(), names = ['I', 'II', 'III', 'aVR', 'aVL', 'aVF', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6'], R = [0.7, 1.1, 0.45, -0.9, 0.35, 0.78, 0.25, 0.5, 0.85, 1.25, 1.1, 0.9], S = [0.12, 0.18, 0.1, -0.12, 0.06, 0.14, 0.85, 1, 0.75, 0.42, 0.2, 0.08], T = [0.22, 0.3, 0.1, -0.26, 0.1, 0.2, -0.08, 0.38, 0.42, 0.4, 0.32, 0.25];
  const lines = names.map((n, i) => { const f = i / 11, l = light(trace(7.6, 5, 0.86, -2.35 + f * 4.7, 2.6 - f * 5.2, [[0.2, 0.028, 0.12 * Math.sign(R[i])], [0.36, 0.012, R[i]], [0.392, 0.013, -S[i]], [0.6, 0.05, T[i]]]), PULSE.clone().lerp(ICE, f), { r: 0.026, tail: 0.6, dim: 0.34 }); g.add(l); return l; });
  for (const x of [-4.05, 4.05]) g.add(rod(V(x, -2.75, 2.85), V(x, 2.85, -2.85), 0.035, gold()), ball(0.1, gold(), V(x, 2.85, -2.85)), ball(0.1, gold(), V(x, -2.75, 2.85)));
  const cursor = mesh(new THREE.PlaneGeometry(0.02, 7.6), new THREE.MeshBasicMaterial({ color: 0xffd9c0, transparent: true, opacity: 0.35, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, depthWrite: false }), null, false); cursor.rotation.x = -Math.PI / 4; cursor.position.y = 0.2; g.add(cursor);
  return { group: g, z: 13.4, small: 1.15, tags: [0, 5, 11].map(i => ({ text: names[i], at: V(-4.5, -2.35 + i / 11 * 4.7, 2.6 - i / 11 * 5.2), show: () => 0.9, cls: 'big' })), update(u) { lines.forEach(l => { l.material.uniforms.head.value = u; }); cursor.position.x = (u - 0.5) * 7.6; g.rotation.y = Math.sin(u * TAU) * 0.14 - 0.12; } };
}

export function numbers() {
  const g = new THREE.Group();
  const dial = (x, m, count, every) => { const d = new THREE.Group(); d.add(mesh(new THREE.CylinderGeometry(1.72, 1.72, 0.16, 120).rotateX(Math.PI / 2), onyx(), V(0, 0, -0.12)), ring(1.78, 0.07), ring(1.5, 0.012), ticks(1.66, count, 0.24, every, gold(), -2.3, 4.6), ball(0.13, gold(), V(0, 0, 0.12))); d.position.set(x, -0.75, 0); g.add(d); return d; };
  const hand = (d, l, m, z = 0.08) => { const h = new THREE.Group(); const c = mesh(new THREE.ConeGeometry(0.07, l, 24), m, V(0, l / 2, z)); h.add(c); d.add(h); return h; };
  const A = dial(-2.05, null, 51, 5), B = dial(2.05, null, 51, 5), needle = hand(A, 1.4, ruby({ emissiveIntensity: 1.4 })), born = hand(B, 1.1, pearl()), read = hand(B, 1.42, ice({ emissiveIntensity: 1.6 }), 0.13);
  const line = light(trace(7.4, 6, 0.95, 2.05), 0xffc9a8, { r: 0.03, tail: 0.5, dim: 0.35 }); g.add(line);
  const N = 260, dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.03, 10, 8), new THREE.MeshBasicMaterial({ toneMapped: false }), N), o = new THREE.Object3D(); for (let i = 0; i < N; i++) dots.setColorAt(i, (i % 2 ? ICE : PULSE).clone().multiplyScalar(2)); g.add(dots);
  g.add(rod(V(-2.05, -2.55), V(-2.05, FLOOR), 0.09, gold()), rod(V(2.05, -2.55), V(2.05, FLOOR), 0.09, gold())); for (const x of [-2.05, 2.05]) { const p = plinth(0.8); p.position.x = x; g.add(p); }
  const turn = (v, lo, hi) => 2.3 - 4.6 * (v - lo) / (hi - lo);
  return { group: g, z: 13, small: 1.15, tags: [{ text: '88 beats/min', cls: 'big pulse', at: V(-2.05, -1.62, 0.3), show: u => ease(u, 0.3, 0.45) * (1 - ease(u, 0.93, 1)) }, { text: 'ECG age 63', cls: 'big ice', at: V(2.05, -1.62, 0.3), show: u => ease(u, 0.38, 0.52) * (1 - ease(u, 0.93, 1)) }, { text: 'true age 51', at: V(2.05, -2.05, 0.3), show: u => ease(u, 0.45, 0.58) * (1 - ease(u, 0.93, 1)) }], update(u) {
    const k = ease(u, 0.12, 0.42) * (1 - ease(u, 0.92, 1)), q = Math.sin(u * TAU * 8) * 0.012 * k; line.material.uniforms.head.value = u;
    needle.rotation.z = turn(mix(40, 88, k), 40, 140) + q; read.rotation.z = turn(mix(20, 63, k), 20, 90) - q; born.rotation.z = turn(mix(20, 51, ease(u, 0.06, 0.3) * (1 - ease(u, 0.92, 1))), 20, 90);
    for (let i = 0; i < N; i++) { const t = (u * 3 + hash(i)) % 1, side = i % 2 ? 1 : -1, x0 = (hash(i, 1) - 0.5) * 6.4, f = t * t; o.position.set(mix(x0, side * 2.05 + (hash(i, 2) - 0.5) * 0.5, ease(t, 0, 1)), mix(2.1, 0.7, f), (hash(i, 3) - 0.5) * 0.5); o.scale.setScalar(Math.sin(t * Math.PI) * (0.5 + hash(i, 4))); o.updateMatrix(); dots.setMatrixAt(i, o.matrix); } dots.instanceMatrix.needsUpdate = true;
  } };
}

export function terrain({ evidence }) {
  const g = new THREE.Group(), { hr, gap, ratio } = evidence.surface, nx = hr.length, nz = gap.length, W = 7.6, D = 5.4, N = nx * nz, o = new THREE.Object3D(), c = new THREE.Color();
  const bars = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.5, 0.5, 1, 6), new THREE.MeshPhysicalMaterial({ roughness: 0.22, clearcoat: 1, clearcoatRoughness: 0.08, metalness: 0.15 }), N); bars.castShadow = bars.receiveShadow = true;
  const H = ratio.flat().map(r => 0.28 + (Math.log2(r) + 1.1) * 0.86), top = Math.max(...H), low = Math.min(...H);
  for (let i = 0; i < N; i++) { const t = (H[i] - low) / (top - low); t < 0.36 ? c.copy(ICE).multiplyScalar(0.55).lerp(PEARL, t / 0.36) : c.copy(PEARL).lerp(GOLD, clamp((t - 0.36) / 0.2)).lerp(PULSE, clamp((t - 0.5) / 0.35)); bars.setColorAt(i, c); }
  const slab = mesh(new THREE.BoxGeometry(W + 0.8, 0.22, D + 0.8), onyx(), V(0, FLOOR + 0.3)); g.add(bars, slab);
  for (const z of [-1, 1]) g.add(rod(V(-W / 2 - 0.4, FLOOR + 0.42, z * (D / 2 + 0.4)), V(W / 2 + 0.4, FLOOR + 0.42, z * (D / 2 + 0.4)), 0.025, gold())); for (const x of [-1, 1]) g.add(rod(V(x * (W / 2 + 0.4), FLOOR + 0.42, -D / 2 - 0.4), V(x * (W / 2 + 0.4), FLOOR + 0.42, D / 2 + 0.4), 0.025, gold()));
  return { group: g, z: 14.6, lift: 4.2, mid: -0.9, small: 1.15, tags: [{ text: 'faster heart', cls: 'pulse', at: V(2.3, FLOOR + 0.3, D / 2 + 1), show: () => 1 }, { text: 'older ECG', cls: 'ice', at: V(-W / 2 - 1, FLOOR + 0.5, -0.8), show: () => 1 }], update(u) {
    g.rotation.y = 0.5 + Math.sin(u * TAU) * 0.22;
    for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) { const k = j * nx + i, d = Math.hypot(i / nx - 0.32, j / nz - 0.45), wave = 1 + 0.05 * Math.sin(u * TAU * 3 - d * 13), h = H[k] * wave; o.position.set((i / (nx - 1) - 0.5) * W, FLOOR + 0.42 + h / 2, (0.5 - j / (nz - 1)) * D); o.scale.set(0.33, h, 0.33); o.updateMatrix(); bars.setMatrixAt(k, o.matrix); } bars.instanceMatrix.needsUpdate = true;
  } };
}

export function contest({ evidence }) {
  const g = new THREE.Group(), c = evidence.c.test, keys = ['M0', 'M_HR', 'M_AI', 'M_both'], names = ['age and sex', 'with heart rate', 'with ECG age', 'with both'], mats = [pearl({ color: 0x9a99a6 }), ruby(), ice(), gold()], y = v => (v - 0.78) / 0.035 * 4.6, X = i => (i - 1.5) * 1.95;
  const bars = keys.map((k, i) => { const b = mesh(new THREE.CylinderGeometry(0.4, 0.4, 1, 64), mats[i]); const cap = ball(0.4, mats[i]); cap.scale.y = 0.35; g.add(b, cap, mesh(new THREE.CylinderGeometry(0.56, 0.56, 5.1, 72, 1, true), glass({ side: THREE.DoubleSide }), V(X(i), FLOOR + 2.8), false), flat(0.56, 0.03, 0), flat(0.6, 0.05, 0)); g.children.at(-2).position.set(X(i), FLOOR + 5.35, 0); g.children.at(-1).position.set(X(i), FLOOR + 0.27, 0); return [b, cap, y(c[k][0])]; });
  const need = flat(0.72, 0.035, 0, new THREE.MeshBasicMaterial({ color: new THREE.Color(0xffd3a0).multiplyScalar(1.7), toneMapped: false })); need.position.set(X(1), FLOOR + 0.27 + y(c.M_AI[0] + 0.01), 0); g.add(need); const base = mesh(new THREE.BoxGeometry(8.6, 0.24, 1.9), onyx(), V(0, FLOOR + 0.12)); g.add(base, rod(V(-4.3, FLOOR + 0.25, 0.95), V(4.3, FLOOR + 0.25, 0.95), 0.022, gold()));
  const on = u => ease(u, 0.4, 0.5) * (1 - ease(u, 0.94, 1));
  return { group: g, z: 13.6, small: 1.25, tags: [...keys.map((k, i) => ({ text: c[k][0].toFixed(3), cls: 'big ' + ['', 'pulse', 'ice', 'gold'][i], at: V(X(i), FLOOR + 5.85), show: on })), ...names.map((t, i) => ({ text: t, at: V(X(i), FLOOR - 0.32, 1), show: () => innerWidth > 820 ? 1 : 0 }))], update(u) {
    bars.forEach(([b, cap, h], i) => { const v = Math.max(0.02, h * ease(u, 0.04 + i * 0.05, 0.36 + i * 0.05) * (1 - ease(u, 0.94, 1))); b.scale.y = v; b.position.set(X(i), FLOOR + 0.27 + v / 2, 0); cap.position.set(X(i), FLOOR + 0.27 + v, 0); }); need.scale.setScalar(1 + 0.04 * Math.sin(u * TAU * 6)); g.rotation.y = Math.sin(u * TAU) * 0.1;
  } };
}

export function fading({ evidence }) {
  const g = new THREE.Group(), P = evidence.period, y = v => FLOOR + 0.9 + (Math.log(v) - Math.log(0.86)) / Math.log(1.86 / 0.86) * 4.6, X = i => (i - 1.5) * 2.05, items = [];
  g.add(mesh(new THREE.BoxGeometry(8.6, 0.24, 2.6), onyx(), V(0, FLOOR + 0.12)), rod(V(-4.3, FLOOR + 0.25, 1.3), V(4.3, FLOOR + 0.25, 1.3), 0.022, gold()));
  const sheet = mesh(new THREE.BoxGeometry(8.6, 0.035, 2.2), new THREE.MeshBasicMaterial({ color: 0xe6b48a, transparent: true, opacity: 0.1, depthWrite: false }), V(0, y(1)), false); g.add(sheet, rod(V(-4.3, y(1), 1.1), V(4.3, y(1), 1.1), 0.018, gold()));
  const paths = [['hr', ruby, PULSE, 0.5], ['gap', ice, ICE, -0.5]].map(([k, m, col, z]) => { const pts = P.map((p, i) => V(X(i), y(p[k][0]), z)); pts.forEach((q, i) => { const lo = V(q.x, y(Math.max(0.87, P[i][k][1])), z), hi = V(q.x, y(P[i][k][2]), z), b = ball(0.27, m(), q); g.add(b, rod(lo, hi, 0.035, m({ transparent: true, opacity: 0.75 }))); items.push([b, i, k]); }); const l = light(new THREE.CatmullRomCurve3(pts).getPoints(120), col, { r: 0.045, tail: 0.7, dim: 0.5 }); g.add(l); return l; });
  const say = i => u => ease(u, 0.08 + i * 0.12, 0.16 + i * 0.12) * (1 - ease(u, 0.95, 1));
  return { group: g, z: 13.8, lift: 1.4, small: 1.25, tags: [...['year 1', 'year 2', 'years 3 to 5', 'after year 5'].map((t, i) => ({ text: t, at: V(X(i), FLOOR - 0.3, 1.4), show: () => 1 })), { text: '1.00 means no effect', at: V(-2.6, y(1) - 0.32, 1.15), show: () => 0.85 }, { text: P[0].hr[0].toFixed(2), cls: 'big pulse', at: V(X(0) - 0.75, y(P[0].hr[0]) + 0.2, 0.5), show: say(0) }, { text: P[3].hr[0].toFixed(2), cls: 'big pulse', at: V(X(3) + 0.8, y(P[3].hr[0]), 0.5), show: say(3) }, { text: P[3].gap[0].toFixed(2), cls: 'big ice', at: V(X(3) + 0.8, y(P[3].gap[0]) + 0.35, -0.5), show: say(3) }], update(u) { paths.forEach(l => { l.material.uniforms.head.value = u; }); items.forEach(([b, i]) => { const t = (u - i / 3.02 + 1) % 1; b.scale.setScalar(1 + 0.28 * Math.exp(-((Math.min(t, 1 - t) / 0.035) ** 2))); }); g.rotation.y = -0.16 + Math.sin(u * TAU) * 0.12; } };
}

export function files({ evidence }) {
  const g = new THREE.Group(), F = evidence.files, L = 4.1, topY = 2.75, X = i => (i - 1) * 2.6, arms = [];
  g.add(rod(V(-4.75, topY), V(4.75, topY), 0.07, gold()), ...[-4.75, 4.75].flatMap(x => [ball(0.15, gold(), V(x, topY)), rod(V(x, topY), V(x, FLOOR), 0.05, gold())]));
  F.forEach((f, i) => { const a = new THREE.Group(); a.position.set(X(i), topY, 0); const m = i === 2 ? ruby() : pearl(); a.add(rod(V(0, 0), V(0, -L), 0.018, gold()), ball(0.44, m, V(0, -L)), flat(0.3, 0.03, -L + 0.36)); g.add(a, rod(V(X(i), topY, -0.35), V(X(i), FLOOR + 0.3, -0.35), 0.02, glass())); const arc = mesh(new THREE.TorusGeometry(L + 0.62, 0.016, 10, 80, 0.62), gold(), V(X(i), topY, -0.1)); arc.rotation.z = -Math.PI / 2 - 0.31; g.add(arc); arms.push([a, f[0] * 16]); });
  const on = u => ease(u, 0.5, 0.6) * (1 - ease(u, 0.95, 1)), fm = v => (v < 0 ? '−' : '+') + Math.abs(v).toFixed(3);
  return { group: g, z: 14.4, small: 1.25, tags: F.map((f, i) => ({ text: fm(f[0]), cls: 'big ' + (i === 2 ? 'pulse' : ''), at: V(X(i) + Math.sin(f[0] * 16) * L, topY - L * Math.cos(f[0] * 16) - 0.95), show: on })), update(u) { arms.forEach(([a, t], i) => { const s = Math.exp(-u * 7) - Math.exp(-7) * u; a.rotation.z = t * (1 - Math.exp(-u * 9)) * (1 - ease(u, 0.95, 1)) + 0.34 * s * Math.sin(u * TAU * (6 + i * 0.35)); }); } };
}

export function chagas({ evidence }) {
  const g = new THREE.Group(), beam = new THREE.Group(), [d, lo, hi] = evidence.delta.samitrop, top = 2.1;
  g.add(rod(V(0, FLOOR + 0.2), V(0, top), 0.1, gold()), plinth(1.35), ball(0.24, gold(), V(0, top + 0.1)), ring(0.62, 0.03)); g.children.at(-1).position.y = top + 0.1;
  beam.position.y = top; beam.add(rod(V(-3.1, 0), V(3.1, 0), 0.06, gold()), ball(0.12, gold(), V(-3.1, 0)), ball(0.12, gold(), V(3.1, 0))); g.add(beam);
  const pan = (x, m) => { const p = new THREE.Group(); for (let i = 0; i < 3; i++) { const a = i / 3 * TAU + 0.4; p.add(rod(V(0, 0), V(Math.sin(a) * 0.95, -2.4, Math.cos(a) * 0.95), 0.012, gold())); } p.add(flat(0.98, 0.035, -2.4), mesh(new THREE.SphereGeometry(1, 64, 24, 0, TAU, Math.PI * 0.62, Math.PI * 0.38), glass({ side: THREE.DoubleSide }), V(0, -2.05), false), ball(0.62, m, V(0, -2.15))); p.position.x = x; g.add(p); return p; };
  const A = pan(-3.1, ruby()), B = pan(3.1, ice()), on = u => 1;
  return { group: g, z: 14, small: 1.25, tags: [{ text: 'heart rate', cls: 'pulse', at: V(-3.1, top + 1.05), show: on }, { text: 'ECG age', cls: 'ice', at: V(3.1, top + 1.05), show: on }], update(u) { const t = d * 5.2 + (hi - lo) / 2 * 2.6 * (0.7 * Math.sin(u * TAU) + 0.3 * Math.sin(u * TAU * 3)); beam.rotation.z = t; A.position.set(-3.1 * Math.cos(t), top - 3.1 * Math.sin(t)); B.position.set(3.1 * Math.cos(t), top + 3.1 * Math.sin(t)); A.rotation.z = Math.sin(u * TAU * 2) * 0.02; B.rotation.z = -A.rotation.z; } };
}

export function thousand({ risk }) {
  const g = new THREE.Group(), N = 1000, o = new THREE.Object3D(), a = pearl({ iridescence: 1 }), dots = new THREE.InstancedMesh(new THREE.SphereGeometry(0.088, 24, 16), a, N), c = new THREE.Color(); g.add(dots);
  const spot = Array.from({ length: N }, (_, i) => { const r = 3.15 * Math.sqrt((i + 0.5) / N), t = i * 2.39996; return [r, t]; }), order = Array.from({ length: N }, (_, i) => i).sort((p, q) => hash(p, 7) - hash(q, 7)), rank = []; order.forEach((i, k) => { rank[i] = k; });
  const halo = new THREE.Group(); halo.add(ring(3.42, 0.03), ticks(3.72, 200, 0.18, 10), ring(3.78, 0.012)); g.add(halo); g.position.y = 0.3; let shown = -1;
  return { group: g, z: 13, small: 1.45, mid: innerWidth > 820 ? 0 : -1.3, tags: [], update(u) {
    const n = Math.round(risk() * N); shown = shown < 0 ? n : shown + (n - shown) * 0.12; if (Math.abs(n - shown) < 0.5) shown = n;
    for (let i = 0; i < N; i++) { const [r, t] = spot[i], hit = rank[i] < shown, z = 0.32 * Math.sin(r * 2.1 - u * TAU * 2) + (hit ? 0.25 : 0); o.position.set(Math.cos(t) * r, Math.sin(t) * r, z); o.scale.setScalar(hit ? 1.28 : 0.86); o.updateMatrix(); dots.setMatrixAt(i, o.matrix); dots.setColorAt(i, hit ? c.set(0xff1238).multiplyScalar(1.5) : c.set(0xaab4d0)); }
    dots.instanceMatrix.needsUpdate = dots.instanceColor.needsUpdate = true; halo.rotation.z = -u * TAU / 20; g.rotation.y = Math.sin(u * TAU) * 0.16;
  } };
}
