import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { Reflector } from 'three/addons/objects/Reflector.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as build from './scenes.js';

const evidence = await fetch('evidence.json').then(r => r.json());
const { ease } = build, $ = s => document.querySelector(s), n = x => x.toLocaleString('en');
const minus = x => String(x).replace('-', '\u2212'), ci = (v, k = 3) => `${minus(v[0].toFixed(k))}, with a 95% interval from ${minus(v[1].toFixed(k))} to ${minus(v[2].toFixed(k))}`;
const pair = (a, la, b, lb) => `<div class="pair"><div><b class="pulse">${a}</b><span>${la}</span></div><div><b class="ice">${b}</b><span>${lb}</span></div></div>`;
const E = evidence, P = E.period, who = { age: 60, male: 0, hr: 72, ecg: 60 };
// The locked model with both markers, in a few lines.
function risk(years = 5, p = who) {
  const m = E.models.both, x = { age: p.age, sex: p.male, hr: p.hr, gap: Math.min(30, Math.max(-30, p.ecg - p.age)) }  /* the network was seldom further off than 30 years */, q = u => Math.max(u, 0) ** 3, t = [];
  for (const [v, k] of m.spec) { t.push(x[v]); if (k) for (const j of [0, 1]) t.push((q(x[v] - k[j]) - q(x[v] - k[2]) * (k[3] - k[j]) / (k[3] - k[2]) + q(x[v] - k[3]) * (k[2] - k[j]) / (k[3] - k[2])) / (k[3] - k[0]) ** 2); }
  return 1 - Math.exp(-m.H0[years] * Math.exp(t.reduce((s, y, i) => s + (y - m.m[i]) / m.sd[i] * m.b[i], 0)));
}
const slide = (id, label, lo, hi, unit, cls) => `<label class="${cls}"><span>${label}</span><input type="range" id="${id}" min="${lo}" max="${hi}" value="${who[id]}"><output>${who[id]} ${unit}</output></label>`;

const CHAPTERS = [
  { id: 'heart', seconds: 7, html: `<h1>Pulse <em>or</em> Age</h1><p>One electrocardiogram gives you two numbers. A clock can count the first. The second takes a neural network. We asked ${n(E.n.test[0])} patients which one knew more about who would die.</p>` },
  { id: 'leads', seconds: 7, html: `<h2>Ten seconds, <em>twelve</em> views</h2><p>Each lead watches the same heartbeat from another angle. Everything in this study was read from recordings like this one, which we drew for the page.</p>` },
  { id: 'numbers', seconds: 7, html: `<h2>Count the beats, or <em>guess</em> the birthday</h2><p>The left dial is heart rate. The right one shows the age a network believes it sees, beside the age on the identity card. A wide gap between those two hands has been called a sign of ageing.</p>` },
  { id: 'terrain', seconds: 8, html: `<h2>Two slopes on <em>one</em> hill</h2><p>Height is the relative hazard of death. It climbs with a faster pulse and with an ECG that looks older, and the two hardly know of each other. Their correlation was ${E.rho.toFixed(2)}.</p>` },
  { id: 'contest', seconds: 8, html: `<h2>A win too <em>small</em> to matter</h2><p>Heart rate finished ${E.delta.test[0].toFixed(4)} ahead of ECG age in C-index. Before opening the data we had asked for 0.010, the bright ring. The scale starts at 0.78, so the columns exaggerate.</p>` },
  { id: 'fading', seconds: 8, html: `<h2>A pulse <em>fades</em>. The gap stays.</h2><p>Hazard ratio for one standard deviation, by time since the ECG. A fast heart warns of the coming year. The age gap says much the same thing five years on.</p>` },
  { id: 'files', seconds: 8, html: `<h2>Then the files <em>disagreed</em></h2><p>The data came in three parts, and nearly all of the lead sat in the last one. Leave it out and the difference is ${minus(E.without4[0].toFixed(4))}. We put that in the abstract.</p>` },
  { id: 'chagas', seconds: 8, html: `<h2>In Chagas disease the scale <em>leaned</em> back</h2><p>Among ${n(E.n.samitrop[0])} patients of the SaMi-Trop cohort the difference was ${ci(E.delta.samitrop)}. With ${E.n.samitrop[1]} deaths, nobody can call that.</p>` },
  { id: 'thousand', seconds: 8, html: `<h2>A <em>thousand</em> people like this one</h2><div class="lab">${slide('age', 'Age', 20, 90, 'years', '')}${slide('hr', 'Heart rate', 45, 130, 'beats/min', 'pulse')}${slide('ecg', 'ECG age', 20, 95, 'years', 'ice')}<div class="sex"><button data-s="0" class="on">Woman</button><button data-s="1">Man</button></div></div><p class="sum"></p><p class="fine">The locked study model, for illustration only. It is not medical advice and has not been approved for any clinical use. The heart on the first screen comes from the <a href="https://humanatlas.io/3d-reference-library">HuBMAP Human Reference Atlas</a>, CC BY 4.0, recoloured.</p>` },
];
function tally() { const k = Math.round(risk() * 1000), s = $('.sum'); if (s) s.innerHTML = `<b class="pulse">${k}</b> of them would be expected to die within five years.`; }
const capture = location.search.includes('capture');

let renderer;
try { renderer = new THREE.WebGLRenderer({ canvas: $('#gl'), antialias: false, preserveDrawingBuffer: capture, powerPreference: 'high-performance' }); } catch { document.body.className = 'plain'; $('#panel').innerHTML = CHAPTERS.map(c => `<section>${c.html}</section>`).join(''); throw new Error('WebGL is unavailable, so the page shows its text only'); }
await Promise.all(['300 40px Fraunces', 'italic 300 40px Fraunces', '500 20px Manrope'].map(f => document.fonts.load(f)));
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.02;
renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFSoftShadowMap;
const INK = 0x06070f, scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(31, 1, 0.1, 200);
scene.fog = new THREE.Fog(0x080a16, 17, 60);
const sky = new THREE.Mesh(new THREE.SphereGeometry(90, 48, 32), new THREE.ShaderMaterial({
  side: THREE.BackSide, depthWrite: false, fog: false,
  vertexShader: 'varying vec3 p; void main(){ p = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }',
  fragmentShader: `varying vec3 p; float n(vec2 q){ return fract(sin(dot(q, vec2(12.9898, 78.233))) * 43758.5453); }
    void main(){ float h = p.y + 0.02, a = p.x; vec3 c = vec3(0.0022, 0.0026, 0.0075) + vec3(0.030, 0.022, 0.075) * exp(-h * h * 26.0) * (0.55 + 0.45 * exp(-a * a * 7.0)) + vec3(0.075, 0.016, 0.026) * exp(-h * h * 160.0) * exp(-a * a * 10.0);
      gl_FragColor = vec4(c + (n(gl_FragCoord.xy) - 0.5) * 0.004, 1.0); }` })); scene.add(sky);
scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.03).texture; scene.environmentIntensity = 0.55;

const key = new THREE.SpotLight(0xffe9d6, 640, 40, 0.62, 0.8), rim = new THREE.SpotLight(0x4d8dff, 420, 40, 0.9, 1), fill = new THREE.PointLight(0xa8c4ff, 26, 30), rig = new THREE.Group();
key.position.set(5.5, 9.5, 7.5); rim.position.set(-8, 4, -7); fill.position.set(-6, 2, 7);
key.castShadow = true; key.shadow.mapSize.set(2048, 2048); key.shadow.radius = 9; key.shadow.bias = -0.0004; key.shadow.normalBias = 0.02; key.shadow.camera.near = 4; key.shadow.camera.far = 24;
rig.add(key, rim, fill, key.target, rim.target); scene.add(rig);

// A polished floor. The mirror is dimmed with distance, and a second sheet carries the soft shadows.
const mirror = new Reflector(new THREE.PlaneGeometry(400, 90), { textureWidth: 1280, textureHeight: 640, clipBias: 0.002, multisample: 4 });
mirror.material.fragmentShader = `uniform vec3 color; uniform sampler2D tDiffuse; varying vec4 vUv; varying vec3 at;
  void main(){ vec2 q = vUv.xy / vUv.w; vec3 c = vec3(0.0); float w = 0.0; for (int i = -3; i <= 3; i++) for (int j = -1; j <= 1; j++) { float k = exp(-float(i * i) * 0.18); c += texture2D(tDiffuse, q + vec2(float(j) * 0.0012, float(i) * 0.0028)).rgb * k; w += k; }
  float far = length(vUv.w); gl_FragColor = vec4(c / w * 0.34 + vec3(0.0030, 0.0034, 0.0085), 1.0 - smoothstep(13.0, 40.0, far)); }`;
mirror.material.vertexShader = `uniform mat4 textureMatrix; varying vec4 vUv; varying vec3 at; void main(){ vUv = textureMatrix * vec4(position, 1.0); at = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`;
mirror.material.transparent = true; mirror.rotation.x = -Math.PI / 2; mirror.position.y = -3.01; scene.add(mirror);
// Reflector assumes a centred picture. Ours is shifted beside the text, and a mirror image has to shift the other way.
const reflect = mirror.onBeforeRender;
mirror.onBeforeRender = (r, s, c) => { c.projectionMatrix.elements[8] *= -1; reflect(r, s, c); c.projectionMatrix.elements[8] *= -1; };
const shade = new THREE.Mesh(new THREE.PlaneGeometry(400, 90), new THREE.ShadowMaterial({ opacity: 0.55 })); shade.rotation.x = -Math.PI / 2; shade.position.y = -3.0; shade.receiveShadow = true; scene.add(shade);
// Soft lamps far behind the instruments, out of focus.
const glow = (() => { const c = Object.assign(document.createElement('canvas'), { width: 128, height: 128 }), x = c.getContext('2d'), r = x.createRadialGradient(64, 64, 0, 64, 64, 64); r.addColorStop(0, '#ffffffc0'); r.addColorStop(0.75, '#ffffff66'); r.addColorStop(1, '#ffffff00'); x.fillStyle = r; x.fillRect(0, 0, 128, 128); return new THREE.CanvasTexture(c); })();
const GAP = 27, random = i => { const x = Math.sin(i * 91.7) * 43758.5; return x - Math.floor(x); };
for (let i = 0; i < 190; i++) { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: glow, color: [0xc98a5c, 0x8c1230, 0x2a4f94][i % 3], transparent: true, opacity: 0.07 + 0.13 * random(i + 9), depthWrite: false, fog: false, blending: THREE.AdditiveBlending })); s.position.set(-22 + random(i) * (GAP * CHAPTERS.length + 30), -1.5 + random(i + 3) * 11, -15 - random(i + 5) * 9); s.scale.setScalar(0.5 + random(i + 7) * 1.7); scene.add(s); }

const composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples: 4 }));
composer.addPass(new RenderPass(scene, camera)); composer.addPass(new UnrealBloomPass(new THREE.Vector2(1, 1), 0.28, 0.6, 0.92)); composer.addPass(new OutputPass());
const small = () => innerWidth <= 820;
function size() { const r = Math.min(devicePixelRatio, 2); renderer.setPixelRatio(r); composer.setPixelRatio(r); renderer.setSize(innerWidth, innerHeight, false); composer.setSize(innerWidth, innerHeight); }
addEventListener('resize', size); size();

// All instruments stand in one hall, so the camera can walk from the first to the last without a cut.
const model = (await new GLTFLoader().loadAsync('heart.glb')).scene;
const stands = CHAPTERS.map((c, i) => { const s = build[c.id]({ evidence, model, risk }); s.group.position.set(i * GAP, 0, i % 2 ? -1.5 : 0); scene.add(s.group); return s; });
const box = $('#tags'), v = new THREE.Vector3(), eye = new THREE.Vector3(), goal = new THREE.Vector3(), pointer = { x: 0, y: 0 };
stands.forEach(s => { s.nodes = s.tags.map(t => { const d = document.createElement('div'); d.textContent = t.text; d.className = 't ' + (t.cls || ''); return box.appendChild(d); }); });
const pose = i => { const s = stands[i], p = s.group.position, far = small() ? 1.8 : Math.max(1, 1.95 / (innerWidth / innerHeight)); return { eye: v.set(p.x, (s.lift || 0) + 0.5, p.z + s.z * 1.16 * far * (small() ? s.small || 1 : 1)).clone(), goal: new THREE.Vector3(p.x, s.mid || 0, p.z), side: i % 2 ? -0.215 : 0.215 }; };

// `s` is the place along the hall. Whole numbers face an instrument, anything between is on the way.
function draw(s, us, label = 1, side) {
  const i = Math.min(stands.length - 1, Math.floor(s)), k = Math.min(stands.length - 1, i + 1), f = ease(s - i, 0, 1), a = pose(i), b = pose(k), w = innerWidth, h = innerHeight;
  eye.lerpVectors(a.eye, b.eye, f); eye.z += Math.sin(f * Math.PI) * 2.6; eye.y += Math.sin(f * Math.PI) * 0.9; goal.lerpVectors(a.goal, b.goal, f);
  const u = us[f > 0.5 ? k : i]; eye.x += Math.sin(u * 6.2832) * 0.35 + pointer.x * 0.9; eye.y += pointer.y * 0.45;
  const shift = small() ? 0 : side ?? THREE.MathUtils.lerp(a.side, b.side, f);
  camera.aspect = w / h; camera.position.copy(eye); camera.lookAt(goal); camera.setViewOffset(w, h, -shift * w, small() ? h * 0.2 : 0, w, h); camera.updateProjectionMatrix(); camera.updateMatrixWorld();
  rig.position.set(goal.x, 0, goal.z); sky.position.set(eye.x, 0, eye.z);
  stands.forEach((stand, j) => {
    stand.group.visible = Math.abs(j - s) < 1.6; if (stand.group.visible) stand.update(us[j]);
    const near = label * (1 - ease(Math.abs(j - s), 0.04, 0.2)); stand.group.updateWorldMatrix(true, false);
    stand.tags.forEach((t, m) => { const o = near * t.show(us[j]); stand.nodes[m].style.opacity = o; if (o > 0) { v.copy(t.at).applyMatrix4(stand.group.matrixWorld).project(camera); const half = stand.nodes[m].offsetWidth / 2 + 14, x = Math.min(w - half, Math.max(half, (v.x + 1) / 2 * w)); stand.nodes[m].style.transform = `translate(${x.toFixed(1)}px, ${Math.min(h - 30, Math.max(small() && x - half < 125 ? 72 : small() ? 50 : 30, (1 - v.y) / 2 * h)).toFixed(1)}px) translate(-50%, -50%)`; } });
  });
  composer.render();
}
const panel = $('#panel');
let shown = '';
function write(html, cls, opacity = 1) { if (html !== shown) { panel.innerHTML = html; shown = html; tally(); } panel.className = cls; panel.style.opacity = opacity; }
function travel(s, us) { const i = Math.round(s); draw(s, us); write(CHAPTERS[i].html, i % 2 ? 'right' : 'left', 1 - ease(Math.abs(s - i), 0.05, 0.3)); }
// Linger at each instrument, then walk on.
const pace = t => { const x = t * (CHAPTERS.length - 1), i = Math.floor(x); return i + ease(x - i, 0.32, 1); };

window.shot = {
  chapters: CHAPTERS.map(({ id, seconds }) => ({ id, seconds })),
  clip(id, u) { travel(CHAPTERS.findIndex(c => c.id === id), CHAPTERS.map(() => u)); },
  journey(t) { const x = t * (CHAPTERS.length - 1) * 1.045; travel(pace(Math.min(1, t * 1.045)), CHAPTERS.map((_, i) => Math.min(0.93, Math.max(0, 0.72 + (x - i) * 0.42)))); },
  banner(u) { document.body.className = 'banner'; stands.forEach((x, i) => { x.group.visible = false; if (i) x.group.position.x = -400; }); stands[0].mid = 0; draw(0, CHAPTERS.map(() => u), 0, 0.2); write('<h1>Pulse <em>or</em> Age</h1><p>Two numbers from one electrocardiogram, <br>and what each knows about death</p>', ''); },
  person(p) { Object.assign(who, p); for (const k of ['age', 'hr', 'ecg']) { const e = $('#' + k); if (e) { e.value = who[k]; e.nextElementSibling.textContent = `${who[k]} ${k === 'hr' ? 'beats/min' : 'years'}`; } } tally(); },
};
panel.addEventListener('input', e => { const k = e.target.id; if (k in who) { who[k] = +e.target.value; e.target.nextElementSibling.textContent = `${who[k]} ${k === 'hr' ? 'beats/min' : 'years'}`; tally(); } });
panel.addEventListener('click', e => { if (e.target.dataset.s) { who.male = +e.target.dataset.s; panel.querySelectorAll('.sex button').forEach(b => b.classList.toggle('on', b === e.target)); tally(); } });
if (!capture) {
  $('#scroll').style.height = CHAPTERS.length * 170 + 'vh';
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches, want = { x: 0, y: 0 };
  if (!still) addEventListener('pointermove', e => { want.x = e.clientX / innerWidth * 2 - 1; want.y = 1 - e.clientY / innerHeight * 2; });
  let at = 0;
  const tick = now => {
    const to = pace(scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight));
    at += (to - at) * (still ? 1 : 0.09); pointer.x += (want.x - pointer.x) * 0.05; pointer.y += (want.y - pointer.y) * 0.05;
    travel(still ? Math.round(at) : at, CHAPTERS.map(c => still ? 0.8 : now / 1000 / c.seconds % 1)); requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
window.ready = true;
