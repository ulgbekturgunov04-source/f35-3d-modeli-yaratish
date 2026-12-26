/* One continuous zoom, from a real-size aircraft to a quark.
   Every stage is a group drawn around the same point. `w` is its own width in metres when it fills the view,
   so at view width W it is drawn at scale w / W, and it fades between the scales in `seen`. */
{
const $ = id => document.getElementById(id), T = THREE;
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
const START = Math.log10(21), END = Math.log10(1.5e-18), VIEW = 10;          // VIEW: world units across the picture
const rnd = (s => () => (s = Math.imul(s ^ s >>> 15, 1 | s), s ^= s + Math.imul(s ^ s >>> 7, 61 | s), ((s ^ s >>> 14) >>> 0) / 4294967296))(7);
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);

const STAGES = [
 {id:'samolyot', name:'Samolyot', fig:'Uzunligi 15,6 m', short:'15,6 m', at:START, bg:'#78add8',
  text:"F-35B maketi haqiqiy o'lchamda. Qanotdagi bitta nuqtani tanlab, faqat unga yaqinlashamiz.", note:"Torting — aylanadi. G'ildirak yoki ikki barmoq — yaqinlashadi."},
 {id:'qoplama', name:'Qoplama', fig:'Qalinligi bir necha millimetr', short:'mm', at:Math.log10(.034), bg:'#d3d0c6',
  text:"Qanot terisi yaxlit metall emas. Bo'yoq va himoya qatlami ostida uglerod tolali yupqa varaqlar har xil yo'nalishda taxlanib, smola bilan yopishtirilgan.", note:"Haqiqiy qoplamaning tuzilishi ochiq emas, shuning uchun qatlamlar soni va qalinligi shartli."},
 {id:'tola', name:'Uglerod tolalari', fig:'Bitta tola 5–7 mkm', short:'7 mkm', at:Math.log10(8e-5), bg:'#dba545',
  text:"Har bir varaq ichida minglab ingichka tola yonma-yon yotadi. Bitta tola soch tolasidan taxminan o'n barobar ingichka. Tolalar orasini smola to'ldiradi.", note:"Yukni tolalar ko'taradi, smola esa ularni birga ushlab turadi."},
 {id:'lenta', name:'Tola ichi', fig:'Lentalar qalinligi bir necha nm', short:'10 nm', at:Math.log10(1.1e-7), bg:'#43484a',
  text:"Tola g'ijimlangan uglerod lentalaridan iborat. Lentalar tola bo'ylab cho'zilgan, shuning uchun u yengil va cho'zilishga juda chidamli.", note:"Lentalarning joylashuvi soddalashtirilgan."},
 {id:'panjara', name:'Uglerod panjarasi', fig:'Atomlar orasi 0,142 nm', short:'0,14 nm', at:Math.log10(1.9e-9), bg:'#efebe0',
  text:"Lentalar olti burchakli to'rlardan taxlangan. Har bir atom uchta qo'shnisi bilan mahkam bog'langan, qatlamlar orasi esa taxminan 0,34 nm.", note:"Atomlar aniq ko'rinishi uchun kichraytirib chizilgan."},
 {id:'atom', name:'Uglerod atomi', fig:'Eni taxminan 0,15 nm', short:'0,15 nm', at:Math.log10(3.1e-10), bg:'#174744',
  text:"Oltita elektron yadro atrofida bulut hosil qiladi. Nuqta qayerda zich bo'lsa, elektron o'sha yerda ko'proq uchraydi. Sarg'ish nuqtalar yadroga yaqin ikki elektron, oq va yashillari esa qo'shnilar bilan bog'lanadigan to'rttasi.", note:"Elektronning aniq yo'li yo'q, faqat topilish ehtimoli bor."},
 {id:'boshliq', name:"Bo'shliq", fig:'Yadro 30 000 marta kichik', short:'1 pm', at:-12, bg:'#0f2b2c',
  text:"Atomning deyarli hammasi bo'sh. Atom stadion kattaligida bo'lsa, yadro markazdagi bitta no'xatdek bo'lardi.", note:"Markazdagi nuqta yadroning o'rnini ko'rsatadi, aslida bu masshtabda u ko'rinmaydi."},
 {id:'yadro', name:'Yadro', fig:'Eni taxminan 5 fm', short:'5 fm', at:Math.log10(1e-14), bg:'#1d1c1b',
  text:"Olti proton va olti neytron zich to'plangan. Atom massasining 99,9 foizidan ko'prog'i shu yerda. Biz bitta protonga kiramiz.", note:"1 fm (femtometr) — metrning milliarddan birining milliondan biri."},
 {id:'proton', name:'Proton', fig:'Radiusi 0,84 fm', short:'1,7 fm', at:Math.log10(2.7e-15), bg:'#4a1518',
  text:"Ikkita u-kvark va bitta d-kvarkni glyuonlar bog'lab turadi. Uchala kvarkning massasi proton massasining atigi 1 foizi. Qolgani ularning harakat va bog'lanish energiyasidir.", note:"Mayda juftliklar qisqa vaqtga paydo bo'lib yo'qoladigan kvark va antikvarklardir."},
 {id:'kvark', name:'Kvark', fig:'Radiusi 4,3 × 10⁻¹⁹ m dan kichik', short:'nuqta', at:END, bg:'#0c0b0b',
  text:"Qancha yaqinlashsak ham, kvark nuqtaligicha qoladi. Halqa tajribalar yetib borgan chegara: kvark undan katta bo'lganida sezilgan bo'lardi. O'lchami bormi, hali hech kim bilmaydi.", note:"Zoom shu yerda tugaydi. Bundan narisini hozircha hech qaysi asbob ko'ra olmaydi."}];

// ---------------------------------------------------------------- scene
const cv = $('c'), gl = new T.WebGLRenderer({canvas: cv, antialias: true, alpha: true});
gl.setPixelRatio(Math.min(devicePixelRatio || 1, 2)); gl.toneMapping = T.NoToneMapping;
const scene = new T.Scene(), cam = new T.PerspectiveCamera(30, 1, .05, 400), turn = new T.Group(); scene.add(turn);
scene.add(new T.HemisphereLight('#ffffff', '#8a857c', 1.7)); const sun = new T.DirectionalLight('#fff6e6', 2.6); sun.position.set(-6, 10, 7); scene.add(sun);
const back = new T.DirectionalLight('#cfe4ff', .8); back.position.set(7, 2, -6); scene.add(back);
const levels = [];
const std = (color, o = {}) => new T.MeshStandardMaterial({color, roughness: .6, metalness: 0, alphaHash: true, ...o});
function level(w, seen, size, make) {                                          // size: how many metres make one unit in the group
  const g = new T.Group(), mats = new Set(); g.visible = false; turn.add(g); const tick = make(g) || null;
  g.traverse(o => o.material && [].concat(o.material).forEach(m => { m.userData.o = m.opacity; mats.add(m) }));
  const L = {w, seen, size, g, mats, tick, k: 0, tags: g.userData.tags || []}; levels.push(L); return L;
}
const m4 = new T.Matrix4(), q4 = new T.Quaternion(), UP = V(0, 1, 0);
function many(geo, mat, list, colors) {                                        // list: [position, quaternion, scale]
  const m = new T.InstancedMesh(geo, mat, list.length); list.forEach((a, i) => { m.setMatrixAt(i, m4.compose(a[0], a[1] || q4.identity(), a[2] || V(1, 1, 1))); if (colors) m.setColorAt(i, new T.Color(colors[i])) });
  m.frustumCulled = false; return m;
}
const between = (a, b, r) => { const d = b.clone().sub(a), l = d.length(); return [a.clone().add(b).multiplyScalar(.5), new T.Quaternion().setFromUnitVectors(UP, d.divideScalar(l)), V(r, l, r)] };
function paint(w, h, f) { const c = document.createElement('canvas'); c.width = w; c.height = h; f(c.getContext('2d'), w, h); const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 8; return t }

// 1. aircraft, filled in when its file has arrived. FOCUS is a spot on the wing, in metres.
const FOCUS = V(-3.05, .33, -2.3), craft = level(21, [0, 0, 24, 90], 1, () => {});
// 2. a corner of the wing skin, cut open. One unit is a millimetre.
level(.034, [.035, .12, 12, 45], 1e-3, g => {
  const ends = paint(512, 64, (c, w, h) => { c.fillStyle = '#54524c'; c.fillRect(0, 0, w, h); for (let i = 0; i < 2600; i++) { c.fillStyle = rnd() < .8 ? '#1f2122' : '#77736a'; c.beginPath(); c.arc(rnd() * w, rnd() * h, 1.9, 0, 7); c.fill() } });
  const run = a => paint(512, 512, (c, w, h) => { c.fillStyle = '#2a2c2d'; c.fillRect(0, 0, w, h); c.translate(w / 2, h / 2); c.rotate(a); for (let i = -380; i < 380; i += 1.6) { const v = 28 + rnd() * 44 | 0; c.fillStyle = `rgb(${v},${v + 1},${v})`; c.fillRect(-380, i, 760, 1.6) } });
  const side = paint(512, 64, (c, w, h) => { c.fillStyle = '#303233'; c.fillRect(0, 0, w, h); for (let y = 0; y < h; y += 2) { const v = 30 + rnd() * 50 | 0; c.fillStyle = `rgb(${v},${v},${v})`; c.fillRect(0, y, w, 1.4) } });
  const tops = [0, Math.PI / 4, Math.PI / 2, -Math.PI / 4].map(run), n = 14, t = .42, W = 21, D = 15; let y = -t / 2;
  const box = (h, w0, w1, d0, mats) => { const b = new T.Mesh(new T.BoxGeometry(w1 - w0, h, D - d0), mats); b.position.set((w0 + w1) / 2, y + h / 2, -(D - d0) / 2 - d0); g.add(b); y += h };
  y -= t * (n - 5);
  for (let i = 0; i < n; i++) {                                                // plies: the one at the focus shows its fibres end on
    const k = (i + (4 - (n - 5) % 4)) % 4, e = std('#fff', {map: ends, roughness: .75}), s = std('#fff', {map: side, roughness: .5}), up = std('#fff', {map: tops[k], roughness: .42});
    box(t * .97, -W / 2, W / 2 - Math.max(0, i - n + 5) * 1.5, 0, [k == 0 ? s : e, k == 0 ? s : e, up, up, k == 0 ? e : s, k == 0 ? e : s]); y += t * .03;
  }
  box(.24, -W / 2, 2.6, 0, std('#b9a27a')); box(.5, -W / 2, .2, 0, std('#3b3f41', {roughness: .8})); box(.2, -W / 2, -2.4, 0, std('#8d9599', {roughness: .5}));
  g.userData.tags = [["Bo'yoq", V(-6.5, y + .1, -2)], ['Himoya qatlami', V(-1.2, y - .15, -6)], ['Uglerod tolali varaqlar', V(7.6, .8, 0)]];
});
// 3. fibres in resin. One unit is a micrometre.
level(8e-5, [.03, .11, 10, 40], 1e-6, g => {
  const L = [], ends = [], cyl = new T.CylinderGeometry(1, 1, 1, 40, 1), lie = new T.Quaternion().setFromUnitVectors(UP, V(0, 0, 1));
  for (let i = -7; i <= 7; i++) for (let j = -6; j <= 6; j++) {
    const o = !i && !j, r = o ? 3.4 : 2.9 + rnd() * .6, x = (i + (j & 1) / 2) * 7.7 + (o ? 0 : (rnd() - .5) * .9), y = j * 6.7 + (o ? 0 : (rnd() - .5) * .9), z = o ? 0 : -rnd() * 4.5;
    if (Math.hypot(x / 54, y / 40) > 1) continue; L.push([V(x, y, z - 45), lie, V(r, 90, r)]);
  }
  g.add(many(cyl, [std('#26292b', {roughness: .38, metalness: .25}), std('#4d5254', {roughness: .7}), std('#4d5254')], L));
  const resin = new T.Mesh(new T.CylinderGeometry(1, 1, 78, 72, 1, true).rotateX(Math.PI / 2), std('#f0c265', {opacity: .4, side: T.DoubleSide, roughness: .2})); resin.scale.set(54, 40, 1); resin.position.z = -44.6; g.add(resin);
  const face = new T.Mesh(new T.CircleGeometry(1, 72), std('#c98a22', {roughness: .35})); face.scale.set(54, 40, 1); face.position.z = -5.6; g.add(face);
  g.userData.tags = [['Uglerod tolasi', V(8, 7.4, -3)], ['Smola', V(-40, -24, -5)]];
});
// 4. crumpled ribbons inside a fibre. One unit is a nanometre.
level(1.1e-7, [.03, .11, 9, 30], 1e-9, g => {
  const mats = ['#121415', '#1d2021', '#2b2f31', '#8b9296'].map(c => std(c, {side: T.DoubleSide, roughness: .42, metalness: .35})), bump = (a, b, c) => Math.sin(a * .11 + c) * 2.4 + Math.sin(a * .27 + b * .02 + c * 2.1) * .9 + Math.sin(b * .045 + c * 1.7) * 2.6;
  for (let s = 0; s < 34; s++) {
    const o = s == 0, x0 = o ? 0 : (rnd() - .5) * 100, y0 = o ? 0 : (rnd() - .5) * 74, w = 24 + rnd() * 22, p = rnd() * 9, tilt = o ? .1 : (rnd() - .5) * 1.7, z0 = o ? 0 : -rnd() * 16 - 1, n = 4 + (rnd() * 3 | 0);
    if (!o && Math.hypot(x0, y0) < 13) continue;
    for (let k = 0; k < n; k++) {
      const q = new T.PlaneGeometry(w, 120, 30, 18).rotateX(-Math.PI / 2), a = q.attributes.position;
      for (let i = 0; i < a.count; i++) { const x = a.getX(i), z = a.getZ(i) - 60 + z0, y = bump(x, z, p) - (o ? bump(0, 0, p) : 0) + (n - 1 - k) * -1.05; a.setXYZ(i, x0 + x * Math.cos(tilt) - y * Math.sin(tilt), y0 + x * Math.sin(tilt) + y * Math.cos(tilt), z) }
      q.computeVertexNormals(); g.add(new T.Mesh(q, mats[k == 0 ? 3 : k % 3]));
    }
  }
  g.userData.tags = [['Uglerod lentalari', V(9, 6, 0)]];
});
// 5. graphite sheets. One unit is a nanometre. The focus is an atom of the top sheet.
const CC = .142, HEX = [V(0, 0, -CC), V(CC * Math.sqrt(3) / 2, 0, CC / 2), V(-CC * Math.sqrt(3) / 2, 0, CC / 2)];
level(1.9e-9, [.03, .12, 2, 4.6], 1e-9, g => {
  const A = [], B = [], a = CC * Math.sqrt(3), wave = (x, z) => .045 * (Math.sin(x * 2.1) + Math.sin(z * 2.6 + .4) - Math.sin(.4));
  for (let s = 0; s < 5; s++) for (let i = -9; i <= 9; i++) for (let j = -9; j <= 9; j++) {
    const x = (i + j / 2) * a + (s % 2) * .06, z = j * CC * 1.5 + (s % 2) * CC, y = -s * .34, at = (x, z) => V(x, y + wave(x, z), z), p = at(x, z), r = at(x, z - CC);
    if (Math.hypot(x, z) > 1.24) continue; A.push([p, , V(1, 1, 1)], [r, , V(1, 1, 1)]);
    B.push(between(p, r, .011)); for (const h of HEX.slice(1)) B.push(between(p, at(x + h.x, z + h.z), .011));
  }
  g.add(many(new T.SphereGeometry(.036, 20, 14), std('#1b1d1e', {roughness: .3}), A), many(new T.CylinderGeometry(1, 1, 1, 8), std('#c8371b', {roughness: .5}), B));
  g.userData.tags = [['Uglerod atomi', V(0, .07, 0)], ['0,34 nm', V(1.2, -.17, .3)]];
});
// 6. the electron cloud of one atom, drawn from its hydrogen-like densities. One unit is a picometre.
level(3.1e-10, [.2, .6, 5, 40], 1e-12, g => {
  const n = 26000, p = new Float32Array(n * 3), c = new Float32Array(n * 3), a0 = 52.9, pick = (f, max, R) => { for (;;) { const r = rnd() * R; if (rnd() * max < f(r)) return r } };
  const f1 = r => r * r * Math.exp(-2 * 5.67 * r / a0), f2 = r => r ** 4 * Math.exp(-3.14 * r / a0), m1 = f1(a0 / 5.67), m2 = f2(4 * a0 / 3.14), C1 = new T.Color('#ffd9a0'), C2 = new T.Color('#8fe0cf'), C3 = new T.Color('#f2f0df'), d = V();
  for (let i = 0; i < n; i++) {
    const kind = i % 6; let r, col;
    if (kind < 2) { r = pick(f1, m1, 60); d.set(rnd() - .5, rnd() - .5, rnd() - .5).normalize(); col = C1 }
    else { r = pick(f2, m2, 330) * .8; const ax = kind == 5 ? UP : HEX[kind - 2].clone().normalize(); for (;;) { d.set(rnd() * 2 - 1, rnd() * 2 - 1, rnd() * 2 - 1); if (d.lengthSq() > 1) continue; d.normalize(); const q = d.dot(ax), a = kind == 5 ? q * q : ((.577 + 1.414 * q) ** 2) / 3.97; if (rnd() < a) break } col = kind == 5 ? C2 : C3 }
    p.set([d.x * r, d.y * r, d.z * r], i * 3); c.set([col.r, col.g, col.b], i * 3);
  }
  const q = new T.BufferGeometry(); q.setAttribute('position', new T.BufferAttribute(p, 3)); q.setAttribute('color', new T.BufferAttribute(c, 3));
  const o = new T.Points(q, new T.PointsMaterial({vertexColors: true, size: 2.4 * gl.getPixelRatio(), sizeAttenuation: false, transparent: true, opacity: .85, depthWrite: false})); o.frustumCulled = false; g.add(o);
  g.userData.tags = [['Elektron buluti', V(70, 78, 0)]];
});
// 8. nucleus. One unit is a femtometre. The focus is the front proton.
level(1e-14, [.03, .12, 1.4, 3], 1e-15, g => {
  const P = Array.from({length: 12}, () => V(rnd() - .5, rnd() - .5, rnd() - .5).multiplyScalar(4)), d = V();
  for (let s = 0; s < 900; s++) for (let i = 0; i < 12; i++) { P[i].multiplyScalar(.992); for (let j = 0; j < 12; j++) if (i != j) { d.subVectors(P[i], P[j]); const l = d.length(); if (l < 1.62) P[i].addScaledVector(d, (1.62 - l) / l * .25) } }
  P.sort((a, b) => b.z + b.y * .3 - a.z - a.y * .3); const o = P[0].clone(), nn = [], pr = []; P.forEach((v, i) => (i % 2 ? nn : pr).push([v.sub(o)]));
  const ball = new T.SphereGeometry(.84, 48, 32); g.add(many(ball, std('#d9452a', {roughness: .35}), pr), many(ball, std('#c9c5ba', {roughness: .35}), nn));
  g.userData.tags = [['Proton', V(0, .5, .6)], ['Neytron', nn.map(a => a[0]).sort((a, b) => b.x + b.z * .5 - a.x - a.z * .5)[0].clone().add(V(.3, .2, .6))]];
});
// 9. proton. One unit is a femtometre. The focus is one of the two u quarks, which keeps still.
const QC = ['#ff5a3c', '#57c785', '#5aa2ff'];
level(2.7e-15, [.28, .75, 3.2, 14], 1e-15, g => {
  const mid = V(.36, -.22, -.12), home = [V(), V(.76, .1, -.2), V(.32, -.68, -.1)], now = home.map(v => v.clone());
  const shell = new T.Mesh(new T.SphereGeometry(.84, 64, 48), new T.ShaderMaterial({transparent: true, depthWrite: false, uniforms: {o: {value: 1}}, vertexShader: 'varying vec3 n,v;void main(){vec4 p=modelViewMatrix*vec4(position,1.);n=normalize(normalMatrix*normal);v=normalize(-p.xyz);gl_Position=projectionMatrix*p;}', fragmentShader: 'uniform float o;varying vec3 n,v;void main(){float f=pow(1.-abs(dot(n,v)),2.2);gl_FragColor=vec4(1.,.62,.5,(.06+.62*f)*o);}'})); shell.position.copy(mid); g.add(shell);
  const N = 70, beads = many(new T.SphereGeometry(.0125, 10, 8), std('#ffd7a8', {roughness: .4, emissive: '#a8622c', emissiveIntensity: .6}), Array.from({length: N * 3}, () => [V()])); g.add(beads);
  const balls = home.map((h, i) => { const b = new T.Mesh(new T.SphereGeometry(.052, 32, 20), std(QC[i], {emissive: QC[i], emissiveIntensity: .45, roughness: .3})); b.position.copy(h); if (i) g.add(b); return b });
  const sea = Array.from({length: 9}, () => { const p = new T.Group(), a = new T.SphereGeometry(.02, 12, 8); [QC[rnd() * 3 | 0], '#e9e2d6'].forEach((c, k) => { const m = new T.Mesh(a, std(c)); m.position.x = k ? .035 : -.035; p.add(m) }); p.userData = {t: rnd() * 5}; g.add(p); return p });
  const j = V(), a = V(), u = V(), s = V(), x = V();
  g.userData.tags = [['u-kvark', now[0]], ['u-kvark', now[1]], ['d-kvark', now[2]], ['Glyuonlar', j]];
  return t => {
    for (let i = 1; i < 3; i++) balls[i].position.copy(now[i].copy(home[i]).add(x.set(Math.sin(t * 1.3 + i * 2) * .07, Math.cos(t * 1.7 + i) * .07, Math.sin(t * 1.1 + i * 4) * .08)));
    j.copy(now[0]).add(now[1]).add(now[2]).multiplyScalar(1 / 3);
    for (let i = 0, k = 0; i < 3; i++) { a.subVectors(j, now[i]); u.crossVectors(a, x.set(.2, .3, 1)).normalize(); s.crossVectors(a, u).normalize(); for (let n = 0; n < N; n++, k++) { const f = n / (N - 1), h = f * 44 - t * 5, r = .034 * Math.min(1, f * 7, (1 - f) * 7); beads.setMatrixAt(k, m4.makeTranslation(now[i].x + a.x * f + (u.x * Math.cos(h) + s.x * Math.sin(h)) * r, now[i].y + a.y * f + (u.y * Math.cos(h) + s.y * Math.sin(h)) * r, now[i].z + a.z * f + (u.z * Math.cos(h) + s.z * Math.sin(h)) * r)) } } beads.instanceMatrix.needsUpdate = true;
    for (const p of sea) { const c = (t * .45 + p.userData.t) % 1.6, n = Math.floor((t * .45 + p.userData.t) / 1.6); if (n != p.userData.n) { p.userData.n = n; x.set(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize().multiplyScalar(.2 + Math.random() * .5); p.position.copy(mid).add(x); p.rotation.set(Math.random() * 6, Math.random() * 6, 0) } p.scale.setScalar(Math.max(1e-4, Math.sin(Math.min(1, c) * Math.PI))) }
  };
});
// the nucleus and the quark as points: they keep their size on the screen
const dot = (inner, outer) => { const s = new T.Sprite(new T.SpriteMaterial({transparent: true, depthTest: false, depthWrite: false, map: paint(128, 128, c => { const g = c.createRadialGradient(64, 64, 0, 64, 64, 64); g.addColorStop(0, inner); g.addColorStop(.16, inner); g.addColorStop(.2, outer + 'aa'); g.addColorStop(1, outer + '00'); c.fillStyle = g; c.fillRect(0, 0, 128, 128) })})); scene.add(s); return s };
const seed = dot('#ffffff', '#ffb27a'), quark = dot('#fff4ee', '#ff5a3c');

// ---------------------------------------------------------------- state
let z = START, goal = START, yaw = -.62, pitch = .42, yawTo = yaw, pitchTo = pitch, playing = false, held = 0, stage = -1, px = 1, W = 1, H = 1, cx = 0, cy = 0, last = 0, time = 0;
const clamp = (v, a, b) => Math.min(b, Math.max(a, v)), smooth = (a, b, v) => { v = clamp((v - a) / (b - a), 0, 1); return v * v * (3 - 2 * v) };
const steps = $('steps'); steps.innerHTML = STAGES.map((s, i) => `<li><button type="button" id="b-${s.id}" data-i="${i}"><span>${s.name}</span><span>${s.short}</span></button></li>`).join('');
const colors = STAGES.map(s => new T.Color(s.bg)), mixed = new T.Color(), stop = () => { playing = false };
const go = v => { goal = clamp(v, END, START) };
const num = v => { const s = v >= 100 ? Math.round(v / 10) * 10 : v >= 10 ? Math.round(v) : Math.round(v * 10) / 10; return String(s).replace('.', ',') };
const UNITS = [[1, 'm'], [1e-2, 'sm'], [1e-3, 'mm'], [1e-6, 'mkm'], [1e-9, 'nm'], [1e-12, 'pm'], [1e-15, 'fm'], [1e-18, 'am']], sup = n => String(n).replace(/./g, c => '⁰¹²³⁴⁵⁶⁷⁸⁹⁻'['0123456789-'.indexOf(c)]);
const metres = v => { const u = UNITS.find(u => v >= u[0] * .9995) || UNITS[7]; return num(v / u[0]) + ' ' + u[1] };
const times = v => { if (v < 1e4) return num(v) + ' marta'; const W = [[1e18, 'kvintillion'], [1e15, 'kvadrillion'], [1e12, 'trillion'], [1e9, 'milliard'], [1e6, 'million'], [1e3, 'ming']].find(w => v >= w[0]); return num(v / W[0]) + ' ' + W[1] + ' marta' };

function size() {
  const r = $('stage').getBoundingClientRect(); W = r.width; H = r.height; gl.setSize(W, H, false); const nav = 74; cx = W / 2; cy = (H - nav) / 2 + 4;
  px = Math.min(W, (H - nav) * 1.25) / VIEW; cam.aspect = W / H; const dist = H / px / 2 / Math.tan(cam.fov * Math.PI / 360); cam.position.set(0, 0, dist); cam.setViewOffset(W, H, 0, H / 2 - cy, W, H); cam.updateProjectionMatrix();
}
const sv = $('frames'), box = Array.from({length: 5}, () => { const g = document.createElementNS('http://www.w3.org/2000/svg', 'g'); g.innerHTML = '<rect fill="none" stroke="var(--fink)" stroke-width="1.5"/><text/>'; sv.append(g); return g });
sv.insertAdjacentHTML('beforeend', '<g id="ring"><circle fill="none" stroke="#ff8a66" stroke-width="2" stroke-dasharray="7 7"/><text>4,3 × 10⁻¹⁹ m chegara</text></g>'); const ring = $('ring');
function frames(view) {                                                        // squares of 1 m, 10 cm, 1 cm ... that run outwards as in "Powers of ten"
  const e0 = Math.floor(Math.log10(view)); box.forEach((g, i) => {
    const e = e0 + 1 - i, s = 10 ** e / view * px * VIEW, o = smooth(26, 90, s) * (1 - smooth(Math.min(W, H) * .8, Math.min(W, H) * 1.5, s)) * .5; g.style.display = o < .02 ? 'none' : ''; if (o < .02) return;
    const r = g.firstChild, t = g.lastChild; r.setAttribute('x', cx - s / 2); r.setAttribute('y', cy - s / 2); r.setAttribute('width', s); r.setAttribute('height', s); t.setAttribute('x', cx - s / 2 + 7); t.setAttribute('y', cy + s / 2 - 8); t.textContent = s > 110 ? (e < -3 ? '10' + sup(e) + ' m' : metres(10 ** e)) : ''; g.style.opacity = o });
  const R = 4.3e-19 / view * px * VIEW, o = smooth(14, 50, R); ring.style.display = o < .02 ? 'none' : ''; ring.style.opacity = o; if (o >= .02) { const c = ring.firstChild, t = ring.lastChild; c.setAttribute('cx', cx); c.setAttribute('cy', cy); c.setAttribute('r', R); t.setAttribute('x', cx); t.setAttribute('y', cy - R - 10); t.setAttribute('text-anchor', 'middle'); t.style.fill = '#ffb59c'; t.style.display = R > 80 ? '' : 'none' }
}
const tagEls = Array.from({length: 8}, () => $('tags').appendChild(document.createElement('b'))), pv = V();
function tags() {
  let n = 0; const used = []; for (const L of levels) if (L.k > .75 && L.w / 10 ** z > .34) for (const [text, at] of L.tags) {
    if (n > 7) break; pv.copy(at); L.g.localToWorld(pv).project(cam); const el = tagEls[n]; if (el.textContent != text) el.textContent = text; el.style.display = ''; const w = el.offsetWidth, x = (pv.x + 1) / 2 * W + 12; let y = (1 - pv.y) / 2 * H - 34;
    if (x < 6 || x + w > W - 6 || y < 74 || y > H - 112) { el.style.display = 'none'; continue } for (const u of used) if (Math.abs(u[1] - y) < 27 && x < u[0] + u[2] && u[0] < x + w) y = u[1] + 28;
    used.push([x, y, w]); el.style.transform = `translate(${x}px,${y}px)`; n++ }
  for (; n < 8; n++) tagEls[n].style.display = 'none';
}
function words(i) {
  if (i == stage) return; stage = i; const s = STAGES[i]; $('name').textContent = s.name; $('size').textContent = s.fig; $('text').textContent = s.text; $('note').textContent = s.note;
  steps.querySelectorAll('button').forEach((b, k) => { if (k == i) { b.setAttribute('aria-current', 'step'); if (steps.scrollWidth > steps.clientWidth) steps.scrollTo({left: b.offsetLeft - steps.clientWidth / 2 + b.offsetWidth / 2, behavior: calm ? 'auto' : 'smooth'}) } else b.removeAttribute('aria-current') });
  try { history.replaceState(null, '', '#' + s.id) } catch {}
}
function draw(ms) {
  requestAnimationFrame(draw); const dt = Math.min(.05, (ms - last) / 1000 || 0); last = ms; if (!calm) time += dt;
  if (playing) { const i = STAGES.reduce((b, s, k) => Math.abs(s.at - goal) < Math.abs(STAGES[b].at - goal) ? k : b, 0), near = Math.abs(STAGES[i].at - goal), v = .28 + .95 * smooth(.08, .75, near); go(goal - v * dt); if (goal <= END) stop() }
  z += (goal - z) * (calm ? 1 : 1 - Math.exp(-dt * 7)); if (Math.abs(goal - z) < 1e-4) z = goal; yaw += (yawTo - yaw) * (1 - Math.exp(-dt * 10)); pitch += (pitchTo - pitch) * (1 - Math.exp(-dt * 10));
  const view = 10 ** z; turn.rotation.set(pitch, yaw + (calm || held ? 0 : Math.sin(time * .25) * .05), 0);
  for (const L of levels) {
    const s = L.w / view, [a, b, c, d] = L.seen; L.k = (b ? smooth(Math.log(a), Math.log(b), Math.log(s)) : 1) * (1 - smooth(Math.log(c), Math.log(d), Math.log(s))); L.g.visible = L.k > .004; if (!L.g.visible) continue;
    L.g.scale.setScalar(L.size / view * VIEW); for (const m of L.mats) { if (m.uniforms) m.uniforms.o.value = L.k; else m.opacity = m.userData.o * L.k } if (L.tick) L.tick(time);
  }
  { const f = 1 - smooth(Math.log10(1.6), Math.log10(17), z), s = VIEW / view, home = V(0, -.1, .4); if (hull) hull.position.set(-(home.x + (FOCUS.x - home.x) * f), -(home.y + (FOCUS.y - home.y) * f), -(home.z + (FOCUS.z - home.z) * f)) }
  const spot = (o, k, p) => { o.visible = k > .01; o.material.opacity = k; o.scale.setScalar(p / px) };
  spot(seed, smooth(-9.75, -10.7, z) * (1 - smooth(-12.9, -13.5, z)), 34); spot(quark, smooth(-13.95, -14.5, z), 58);
  let i = 0; while (i < STAGES.length - 2 && z < STAGES[i + 1].at) i++; const A = STAGES[i], B = STAGES[i + 1], f = smooth(.22, .78, (A.at - z) / (A.at - B.at));
  mixed.copy(colors[i]).lerp(colors[i + 1], f); const hex = '#' + mixed.getHexString(), st = $('stage').style; if (st.getPropertyValue('--field') != hex) { st.setProperty('--field', hex); const c = mixed.getHex(T.SRGBColorSpace), lum = .3 * (c >> 16 & 255) + .59 * (c >> 8 & 255) + .11 * (c & 255); st.setProperty('--fink', lum > 118 ? '#111414' : '#f7f3ea') }
  words((A.at - z) / (A.at - B.at) > .5 ? i + 1 : i); const label = metres(view); if ($('w').textContent != label) { $('w').textContent = label; $('mag').textContent = times(10 ** (START - z)) }
  const say = playing ? "To'xtatish" : goal <= END + .1 ? 'Boshidan uch' : 'Kvarkkacha uch'; if ($('play').textContent != say) $('play').textContent = say;
  const R = $('zoom'); if (document.activeElement != R || playing || !held) R.value = (START - goal) / (START - END) * 1000; R.setAttribute('aria-valuetext', STAGES[stage].name + ', ' + label);
  frames(view); gl.render(scene, cam); tags();
}

// ---------------------------------------------------------------- controls
const pts = new Map(); let gap = 0;
$('stage').addEventListener('wheel', e => { e.preventDefault(); stop(); go(goal - clamp(-e.deltaY * (e.deltaMode ? 30 : 1), -160, 160) * (e.ctrlKey ? .009 : .0022)) }, {passive: false});
cv.addEventListener('pointerdown', e => { cv.setPointerCapture(e.pointerId); pts.set(e.pointerId, [e.clientX, e.clientY]); held = pts.size; gap = 0 });
cv.addEventListener('pointermove', e => {
  const p = pts.get(e.pointerId); if (!p) return; const dx = e.clientX - p[0], dy = e.clientY - p[1]; pts.set(e.pointerId, [e.clientX, e.clientY]);
  if (pts.size == 1) { yawTo += dx * .007; pitchTo = clamp(pitchTo + dy * .007, -1.3, 1.5) } else { const [a, b] = [...pts.values()], g = Math.hypot(a[0] - b[0], a[1] - b[1]); if (gap) { stop(); go(goal - Math.log10(g / gap) * 1.5) } gap = g }
});
for (const n of ['pointerup', 'pointercancel']) cv.addEventListener(n, e => { pts.delete(e.pointerId); held = pts.size; gap = 0 });
cv.addEventListener('dblclick', () => { stop(); go(goal - 1) });
$('zoom').addEventListener('input', e => { stop(); go(START - e.target.value / 1000 * (START - END)) });
$('in').onclick = () => { stop(); go(goal - .5) }; $('out').onclick = () => { stop(); go(goal + .5) };
$('play').onclick = () => { if (playing) return stop(); if (goal <= END + .1) { z = goal = START } playing = true };
steps.onclick = e => { const b = e.target.closest('button'); if (b) { stop(); go(STAGES[b.dataset.i].at) } };
addEventListener('keydown', e => { if (e.target != cv && e.target != document.body) return; const k = {ArrowUp: -.25, '+': -.25, '=': -.25, ArrowDown: .25, '-': .25, PageDown: -1, PageUp: 1}[e.key]; if (k) { e.preventDefault(); stop(); go(goal + k) } else if (e.key == 'ArrowLeft') yawTo -= .15; else if (e.key == 'ArrowRight') yawTo += .15; else if (e.key == 'Home') { stop(); go(START) } else if (e.key == 'End') { stop(); go(END) } else if (e.key == ' ') { e.preventDefault(); $('play').click() } });
const named = () => STAGES.find(s => '#' + s.id == location.hash);
addEventListener('hashchange', () => { const s = named(); if (s && s != STAGES[stage]) { stop(); go(s.at) } });
const sized = new ResizeObserver(size); sized.observe($('stage')); size();

// ---------------------------------------------------------------- the aircraft
let hull = null;
async function load() {
  try {
    const r = await fetch('f35b.json'); if (!r.ok) throw 0; const total = 2427861, rd = r.body.getReader(), bits = []; let got = 0;
    for (;;) { const {done, value} = await rd.read(); if (done) break; bits.push(value); got += value.length; $('wait').textContent = `Model yuklanmoqda: ${Math.min(99, got / total * 100 | 0)}%` }
    const parts = JSON.parse(await new Blob(bits).text()), raw = (s, A) => new A(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer); hull = new T.Group();
    for (const p of parts) {
      const g = new T.BufferGeometry(); g.setAttribute('position', new T.BufferAttribute(Float32Array.from(raw(p.p, Int16Array), v => v / 4000), 3)); g.setAttribute('normal', new T.BufferAttribute(raw(p.n, Int8Array), 3, true)); g.setIndex(new T.BufferAttribute(raw(p.i, Uint32Array), 1));
      const m = std(p.glass ? '#c9a468' : new T.Color(p.color).multiplyScalar(1.45), {roughness: p.glass ? .12 : .58, metalness: p.glass ? 0 : .12, opacity: p.glass ? .38 : 1, ...(p.glass ? {alphaHash: false, transparent: true, depthWrite: false} : {})}); m.userData.o = m.opacity; craft.mats.add(m); const o = new T.Mesh(g, m); o.renderOrder = p.glass ? 2 : 0; hull.add(o);
    }
    craft.g.add(hull); $('wait').remove();
  } catch { $('wait').textContent = "Samolyot modeli yuklanmadi. Sahifani yangilang, qolgan bosqichlar ishlaydi." }
}
const boot = s => { const n = named(); if (s && Number.isFinite(s.z)) { z = goal = clamp(s.z, END, START); yaw = yawTo = s.yaw ?? yaw; pitch = pitchTo = s.pitch ?? pitch } else if (n) z = goal = n.at; load(); requestAnimationFrame(draw) };
const hot = window.claude?.hot; hot?.snapshot?.(() => ({z: goal, yaw: yawTo, pitch: pitchTo})); hot?.ready ? hot.ready(boot) : boot(hot?.data);
}
