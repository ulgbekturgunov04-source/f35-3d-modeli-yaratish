// F-35B: ventilyator qanday ishlaydi. Tashqi shakl ../blender dagi modeldan, ichki qismlar oddiy illyustrativ shakllar.
import { kameraYoli, rentgen, yondir, osish, oyna, ora, qis } from './dvigatel.js';

const SHOVQIN = `float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p,int o){float a=.5,s=0.;for(int i=0;i<8;i++){if(i>=o)break;s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}`;

export default function qur({ THREE: T, V, renderer, tepa, past }) {
  renderer.toneMappingExposure = 0.8;
  const v3 = (x, y, z) => new T.Vector3(x, y, z), rn = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s); };
  const sahna = new T.Scene(), model = new T.Group(); sahna.add(model); const QUY = v3(-0.62, 0.52, 0.58).normalize(), GY = -2.015;
  // --- osmon, pastda bulutlar
  const om = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, uniforms: { sun: { value: QUY }, off: { value: 0 }, deck: { value: 1 } },
    vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
    fragmentShader: `uniform vec3 sun;uniform float off,deck;varying vec3 d;${SHOVQIN}
    float cover(vec2 p){return smoothstep(.56,.86,fbm(p,7)+.35*fbm(p*.23+7.,3));}
    void main(){vec3 r=normalize(d);float s=max(dot(r,sun),0.);vec3 zen=mix(vec3(.13,.33,.66),vec3(.10,.24,.52),deck),hor=mix(vec3(.80,.83,.84),vec3(.66,.79,.92),deck);
    vec3 c=mix(hor,zen,pow(clamp(r.y,0.,1.),.52));c+=vec3(1.,.82,.58)*(pow(s,9.)*.22+pow(s,400.)*2.5);
    if(r.y>0.){vec2 p=r.xz/(r.y+.09)*.8;float w=smoothstep(.5,.95,fbm(p*vec2(.7,2.2)+3.,6)+.12);c=mix(c,vec3(1.03),w*.5*smoothstep(.02,.25,r.y));}
    else if(deck>.5){float k=1./max(-r.y,.006);vec2 p=r.xz*k*.95+vec2(0.,off*.016);float a=cover(p),b=cover(p+sun.xz*.16);float lit=clamp(1.02-.62*b+.32*(a-b),.3,1.15);
    c=mix(mix(vec3(.055,.17,.31),mix(vec3(.50,.60,.74),vec3(1.12,1.08,1.02),lit),a),hor,exp(r.y*7.5));}else c=hor;gl_FragColor=vec4(c,1.);
    #include <tonemapping_fragment>
    #include <colorspace_fragment>
    }` });
  const osmon = new T.Mesh(new T.SphereGeometry(100, 48, 32), om); osmon.frustumCulled = false; osmon.renderOrder = -10; sahna.add(osmon);
  const pm = new T.PMREMGenerator(renderer), muhit = [0, 1].map(k => { om.uniforms.deck.value = k; const s = new T.Scene(); s.add(new T.Mesh(osmon.geometry, om)); return pm.fromScene(s, 0, 0.1, 200).texture; });
  const quyosh = new T.DirectionalLight('#fff1da', 4.2); quyosh.castShadow = true; quyosh.shadow.mapSize.set(4096, 4096); Object.assign(quyosh.shadow.camera, { left: -13, right: 13, top: 13, bottom: -13, near: 5, far: 95 }); quyosh.shadow.bias = -0.0004; quyosh.shadow.normalBias = 0.02; quyosh.position.copy(QUY).multiplyScalar(40); sahna.add(quyosh, quyosh.target);
  sahna.onBeforeRender = (r, s, c) => { if (c.far < 5000) { c.near = 0.1; c.far = 9000; c.updateProjectionMatrix(); } };
  // --- qoʻnish maydoni
  const yer = new T.Group(); sahna.add(yer); const ym = new T.MeshStandardMaterial({ roughness: 0.92, envMapIntensity: 0.5 }), tekis = new T.Mesh(new T.PlaneGeometry(9000, 9000).rotateX(-Math.PI / 2), ym); tekis.position.y = GY; tekis.receiveShadow = true; yer.add(tekis);
  ym.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwp=(modelMatrix*vec4(position,1.)).xyz;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 wp;${SHOVQIN}\nfloat bar(float x,float a,float b,float w){return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x));}`)
      .replace('#include <color_fragment>', `vec2 q=wp.xz;float far=length(wp-cameraPosition),w=.02+far*.0022,fade=1.-smoothstep(25.,120.,far),rd=length(q);
      float g=fbm(q*.35,6),fine=mix(.5,n(q*38.)*.6+n(q*90.)*.4,fade);vec3 tar=vec3(.15,.152,.155)*(.72+.42*g+.28*fine);
      float slab=min(abs(fract(q.y/7.5)-.5)*7.5,abs(fract(q.x/7.5)-.5)*7.5);tar*=1.-.28*fade*(1.-smoothstep(.015,.04+w*.4,slab));float wear=.72+.35*fine;
      float mk=bar(rd,13.4,14.2,w)+bar(abs(q.x),-1.,.22,w)*bar(abs(q.y),9.,13.4,w)+bar(abs(q.y),-1.,.22,w)*bar(abs(q.x),9.,13.4,w);tar=mix(tar,vec3(.66,.65,.60)*wear,clamp(mk,0.,1.)*.9);
      vec3 ot=mix(vec3(.115,.145,.05),vec3(.23,.215,.10),fbm(q*.045,5)*1.25)*(.72+.5*mix(.5,n(q*vec2(9.,5.)),fade));float on=(1.-smoothstep(40.-w,40.+w,abs(q.x)))*(1.-smoothstep(40.-w,40.+w,abs(q.y)));diffuseColor.rgb=mix(ot,tar,on);`)
      .replace('#include <opaque_fragment>', 'float hz=1.-exp(-pow(length(wp.xz-cameraPosition.xz)/1300.,1.35));outgoingLight=mix(outgoingLight,vec3(.80,.83,.84),hz);\n#include <opaque_fragment>'); };
  const dar = new T.InstancedMesh(new T.IcosahedronGeometry(1, 1), new T.MeshStandardMaterial({ color: '#2f3f1f', roughness: 1, flatShading: true }), 1500), m4 = new T.Matrix4(), kv = new T.Quaternion(); dar.frustumCulled = false; yer.add(dar);
  dar.material.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'float hz=1.-exp(-pow(length(vViewPosition)/900.,1.3));outgoingLight=mix(outgoingLight,vec3(.80,.83,.84),hz);\n#include <opaque_fragment>'); };
  for (let i = 0; i < 1500; i++) { const f = rn(i) * 6.2832, R = 230 + rn(i + 2e3) * 170, r = 3 + rn(i + 1e3) ** 2 * 6; dar.setMatrixAt(i, m4.compose(v3(Math.cos(f) * R, GY + r * 0.45, Math.sin(f) * R), kv.setFromAxisAngle(v3(0, 1, 0), f * 3), v3(r * 1.1, r * (0.9 + rn(i + 6e3) * 0.7), r))); }

  // --- samolyot: ikki GLB dan oyoq va eshiklarning ikki chetki burchagi olinadi
  const xam = past; model.add(xam); xam.updateMatrixWorld(true); tepa.updateMatrixWorld(true);
  const ax = o => 2 * Math.atan2(o.quaternion.x, o.quaternion.w), yaq = (a, b) => { while (a - b > Math.PI) a -= 2 * Math.PI; while (b - a > Math.PI) a += 2 * Math.PI; return a; };
  const oyoq = [], eshik = [], ol = n => xam.getObjectByName('F35B_' + n), top = []; xam.traverse(o => { if (/^F35B_/.test(o.name) && !/(_Axis|_\d+)$/.test(o.name)) top.push(o); });
  for (const o of top) { const p = tepa.getObjectByName(o.name); if (/(NoseGear|MainGear|MainAxle)(_[LR])?$/.test(o.name)) oyoq.push([o, yaq(ax(p), ax(o))]); else if (/(Nose|Main)Door/.test(o.name)) eshik.push([o, yaq(ax(p), 0), ax(o)]); }
  xam.traverse(o => { if (!o.isMesh) return; const sh = /glass/i.test(o.material.name), bo = /^Paint/.test(o.material.name); o.material = o.material.clone(); o.castShadow = !sh; o.receiveShadow = true;
    if (sh) { o.material = new T.MeshPhysicalMaterial({ color: '#b98f4a', transparent: true, opacity: 0.34, roughness: 0.04, metalness: 0.1, envMapIntensity: 1.5, depthWrite: false }); o.renderOrder = 3; } else if (bo) { o.material.roughness = 0.5; o.material.metalness = 0.2; o.material.color.multiplyScalar(1.15); } });
  const lyuk = ol('FanDoor'), boʻlma = ol('GearBays'), soplo = ol('Nozzle'), vent0 = ol('LiftFan');
  // ventilyator oʻz markazi atrofida aylanadi
  const vb = new T.Box3().setFromObject(vent0), vm = vb.getCenter(v3()), vent = new T.Group(); vent.position.copy(vm); model.add(vent); vent.attach(vent0);
  const mat = (color, metalness = 0.75, roughness = 0.35) => new T.MeshStandardMaterial({ color, metalness, roughness }), YON = v3(0, 0, 1);
  const pr = new T.Mesh(new T.CircleGeometry(0.56, 64).rotateX(-Math.PI / 2), new T.MeshBasicMaterial({ color: '#dfe9ee', transparent: true, opacity: 0, depthWrite: false })); pr.position.set(vm.x, vb.max.y + 0.012, vm.z); model.add(pr);
  // ichki qismlar (illyustrativ): dvigatel, val, mufta
  const ich = new T.Group(); model.add(ich); const A = v3(0, -0.08, -0.7), B = v3(0, 0.36, vm.z - 0.66), yoʻn = B.clone().sub(A).normalize(), uz = A.distanceTo(B);
  const quvur = (r0, r1, h, m, n = 48) => new T.Mesh(new T.CylinderGeometry(r1, r0, h, n).rotateX(Math.PI / 2), m), dvig = new T.Group(); ich.add(dvig); dvig.position.set(0, -0.14, 0);
  const dm = mat('#8f7f6b', 0.7, 0.42); for (const [r0, r1, a, b] of [[0.58, 0.58, -0.75, -1.7], [0.50, 0.58, -1.7, -2.3], [0.50, 0.50, -2.3, -3.3], [0.56, 0.50, -3.3, -3.8], [0.58, 0.56, -3.8, -5.05]]) { const q = quvur(r0, r1, a - b, dm); q.position.z = (a + b) / 2; dvig.add(q); }
  for (const z of [-0.78, -1.7, -2.3, -2.8, -3.3, -3.8, -4.4, -5.0]) { const q = new T.Mesh(new T.TorusGeometry(z > -1.8 || z < -3.7 ? 0.59 : 0.53, 0.025, 10, 64), mat('#c9b99f', 0.8, 0.3)); q.position.z = z; dvig.add(q); }
  const parrak = new T.Group(); dvig.add(parrak); parrak.position.z = -0.72; for (let i = 0; i < 18; i++) { const q = new T.Mesh(new T.BoxGeometry(0.1, 0.44, 0.02), mat('#d6dadc', 0.8, 0.3)), f = i / 18 * 6.2832; q.position.set(Math.sin(f) * 0.32, Math.cos(f) * 0.32, 0); q.rotation.set(0, 0.5, -f, 'ZYX'); parrak.add(q); }
  const oʻq = new T.Group(); ich.add(oʻq); oʻq.position.copy(A); oʻq.quaternion.setFromUnitVectors(YON, yoʻn); const vm2 = mat('#d8dee1', 0.9, 0.22), MZ = uz - 0.42;
  const valA = new T.Group(), valB = new T.Group(); oʻq.add(valA, valB); const chiziq = (g, z, l) => { for (const f of [0, 2.094, 4.189]) { const q = new T.Mesh(new T.BoxGeometry(0.03, 0.03, l), mat('#54606a', 0.6, 0.5)); q.position.set(Math.cos(f) * 0.085, Math.sin(f) * 0.085, z); g.add(q); } };
  { const q = quvur(0.085, 0.085, MZ, vm2); q.position.z = MZ / 2; valA.add(q); chiziq(valA, MZ / 2, MZ - 0.1); const d = quvur(0.25, 0.25, 0.07, mat('#d9dde0', 0.85, 0.28), 24); d.position.z = MZ; valA.add(d); }
  const muft = quvur(0.25, 0.25, 0.07, mat('#d9dde0', 0.85, 0.28), 24); valB.add(muft); { const q = quvur(0.085, 0.085, 0.4, vm2); q.position.z = 0.22; valB.add(q); chiziq(valB, 0.22, 0.34); }
  ich.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = false; } });
  // burma soplo: toʻrt boʻgʻinli sodda tirsak (haqiqiy uch podshipnikli tuzilish emas)
  const sb = new T.Box3().setFromObject(soplo), sm = sb.getCenter(v3()), boʻg = []; let ota = new T.Group(); ota.position.set(0, sm.y, sb.max.z + 0.02); model.add(ota); const smat = mat('#4b443d', 0.75, 0.42); smat.side = T.DoubleSide;
  for (let i = 0; i < 4; i++) { const g = new T.Group(); ota.add(g); const q = quvur(0.565, 0.585, 1, smat); g.add(q); boʻg.push([g, q]); ota = g; }
  const uch = new T.Group(); ota.add(uch); model.updateMatrixWorld(true); soplo.removeFromParent(); const sg = new T.Group(); uch.add(sg); sg.add(soplo); soplo.matrixAutoUpdate = true; { const b = new T.Box3().setFromObject(soplo); void b; }
  soplo.updateMatrixWorld(true); { sg.position.set(0, 0, 0); uch.updateMatrixWorld(true); const b = new T.Box3().setFromObject(soplo), c = b.getCenter(v3()); sg.position.copy(uch.worldToLocal(v3(c.x, c.y, b.max.z))).negate(); }
  // qobiq: korpus va eshiklar birga shaffoflashadi
  const qobiq = new T.Group(); model.add(qobiq); for (const n of ['Airframe']) qobiq.attach(ol(n)); for (const e of eshik) qobiq.attach(e[0].parent); const shaffof = rentgen(qobiq, { oq: 'z', shisha: 0.05, chet: 0.6 });

  const korpus = []; qobiq.traverse(o => { if (o.isMesh && !o.userData.ruh) korpus.push(o); }); const ichki = []; xam.traverse(o => { if (o.isMesh && !/glass/i.test(o.material.name)) ichki.push(o); }); vent.traverse(o => { if (o.isMesh) ichki.push(o); });
  const lm = []; lyuk.traverse(o => { if (o.isMesh) lm.push(o); }); const xalqa = new T.Mesh(new T.TorusGeometry(0.74, 0.035, 12, 80).rotateX(Math.PI / 2), new T.MeshBasicMaterial({ color: '#ffb020', transparent: true, opacity: 0, depthWrite: false })); xalqa.position.set(vm.x, vb.max.y + 0.05, vm.z); xalqa.renderOrder = 7; model.add(xalqa);
  // --- havo oqimi: tor chiziqlar, joyi faqat t dan
  const oqim = (n, rang) => { const m = new T.InstancedMesh(new T.CylinderGeometry(0.011, 0.011, 1, 5), new T.MeshBasicMaterial({ color: rang, transparent: true, opacity: 0, depthWrite: false }), n); m.frustumCulled = false; m.renderOrder = 6; model.add(m); return m; };
  const yuq = oqim(150, '#e9f7ff'), pas = oqim(170, '#bfe6ff'), jet = oqim(150, '#ffd9a8'), P = v3(), P2 = v3(), D = v3(), UP = v3(0, 1, 0), O = v3(1, 1, 1);
  const joyla = (m, k, yoʻl, t, tez) => { m.material.opacity = k; m.visible = k > 0.01; if (!m.visible) return; for (let i = 0; i < m.count; i++) { const u = (rn(i + 7) + t * tez * (0.8 + rn(i + 60) * 0.4)) % 1; yoʻl(P, i, u); yoʻl(P2, i, Math.min(1, u + 0.02)); D.subVectors(P2, P); const l = D.length() || 1e-3; O.set(1, l * 3.2 * Math.min(1, u * 9, (1 - u) * 7), 1); m.setMatrixAt(i, m4.compose(P, kv.setFromUnitVectors(UP, D.divideScalar(l)), O)); } m.instanceMatrix.needsUpdate = true; };
  const chang = Array.from({ length: 90 }, (_, i) => { const c = document.createElement('canvas'); c.width = c.height = 64; const x = c.getContext('2d'), g = x.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,.5)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 64, 64); const s = new T.Sprite(new T.SpriteMaterial({ map: i ? null : new T.CanvasTexture(c), transparent: true, depthWrite: false, color: '#cfc8b8' })); yer.add(s); return s; }); chang.forEach(s => { s.material.map = chang[0].material.map; });

  // --- vaqtlar
  const TT = V.davomiylik, s = id => V.s(id), oc = s('ochish'), ly = s('lyuk'), qv = s('quvvat'), hv = s('havo'), nm = s('namoyish'), ku = s('kuch'), qo = s('qonish'), ya = s('yakun');
  const tU = V.soz('ochish', 'uchuvchining'), tD = V.soz('ochish', 'dvigatel'), tV = V.soz('ochish', 'uzun'), tL = V.soz('lyuk', 'lyuk'), tM = V.soz('lyuk', 'mufta'), tK = V.soz('lyuk', 'ulaydi'), tS = V.soz('havo', 'soplo'), tO = V.soz('havo', 'Orqadagi'), t29 = V.soz('quvvat', 'yigirma'), t9 = V.soz('kuch', 'toʻqqiz'), tLek = V.soz('ilgak', 'Lekin'), YERGA = qo.o - 0.45;
  const yigʻ = (t, a, b) => { const u = qis((t - a) / (b - a)); return t < a ? 0 : t < b ? (u ** 3 - u ** 4 / 2) * (b - a) : (b - a) / 2 + t - b; };
  const kam = kameraYoli([
    { t: 0, joy: [-7.5, 8.6, 17.5], nishon: [0, 0.2, 1.7], fov: 36 }, { t: tLek, joy: [-5, 11.5, 22], nishon: [0, 0.2, 1.0], fov: 37 }, { t: s('savol').b, joy: [3.5, 10, 28], nishon: [0, 0, 0.4], fov: 38 },
    { t: oc.b, joy: [11, 8, 27], nishon: [0, 0, 0.3], fov: 38 }, { t: tU, joy: [10.5, 6.6, 11.5], nishon: [0, 0.4, 2.2], fov: 36 }, { t: tD - 0.2, joy: [11.5, 6.2, 9.4], nishon: [0, 0.3, 1.6], fov: 36 }, { t: tV + 0.2, joy: [17, 7.5, 6], nishon: [0, 0, -0.6], fov: 37 }, { t: ly.b, joy: [15.5, 7, 7.4], nishon: [0, 0.1, 0.1], fov: 36 },
    { t: ly.b + 0.001, joy: [-8.6, 6.2, 11], nishon: [0, 0.7, 2.3], fov: 33, kes: true }, { t: tM - 0.25, joy: [-8.4, 5.6, 8.2], nishon: [0, 0.7, 2.1], fov: 32 }, { t: tK, joy: [-7.0, 4.0, 3.9], nishon: [0, 0.4, 1.6], fov: 30 }, { t: qv.b, joy: [-6.9, 3.8, 3.7], nishon: [0, 0.4, 1.5], fov: 30 },
    { t: qv.o, joy: [-7.6, 5.2, 7.2], nishon: [0, 0.5, 1.8], fov: 34 }, { t: hv.b + 0.9, joy: [-16.5, 4.6, 19], nishon: [0, -0.2, 0.8], fov: 40 }, { t: tO, joy: [-21, 3.4, 15], nishon: [0, -0.6, 0], fov: 41 }, { t: nm.b, joy: [-24, 2.2, 5], nishon: [0, -0.9, -1.1], fov: 42 },
    { t: nm.o, joy: [-23, 1.6, 17], nishon: [0, -0.9, -0.2], fov: 42 }, { t: ku.o, joy: [-15, 3.4, 22], nishon: [0, -0.2, 0.6], fov: 41 },
    { t: ku.o + 0.001, joy: [15, -1.5, 27], nishon: [0, -1.4, 0], fov: 42, kes: true }, { t: YERGA, joy: [10, 0.6, 28], nishon: [0, -0.5, 0.2], fov: 40 }, { t: ora(ya.b, ya.o, 0.55), joy: [-3.5, 8, 26], nishon: [0, -0.2, 0.6], fov: 38 }, { t: TT, joy: [-7.5, 8.6, 20], nishon: [0, 0.1, 1.2], fov: 37 }
  ]);

  const holat = t => {
    const havoda = t < ly.b, bal = havoda ? 60 : t < ku.o ? 13 : ora(10.5, 0, osish(t, ku.o - 0.8, YERGA)); om.uniforms.deck.value = havoda ? 1 : 0; om.uniforms.off.value = t * 11; sahna.environment = muhit[havoda ? 1 : 0]; sahna.environmentIntensity = havoda ? 0.8 : 0.7;
    yer.visible = !havoda; yer.position.y = -bal; const teb = !havoda && t < YERGA ? 1 : havoda ? 0.7 : 0; model.position.y = teb * Math.sin(t * 1.9) * 0.05; model.rotation.z = teb * Math.sin(t * 1.3) * 0.012; model.updateMatrixWorld(true);
    // rentgen: ilgakda, ichini ochishda va jarayonda ochiq
    const rk = havoda ? Math.max(1 - osish(t, tLek - 0.1, tLek + 0.9), osish(t, oc.b, oc.b + 1.1)) : osish(t, tM - 0.7, tM + 0.1) * (1 - osish(t, ku.o - 0.7, ku.o - 0.05)); shaffof(rk); for (const o of korpus) o.castShadow = true; for (const o of ichki) o.receiveShadow = rk < 0.5;
    { const q = havoda ? 1 - 0.93 * rk : 1; for (const o of lm) { o.material.transparent = q < 1; o.material.opacity = q; o.material.depthWrite = q > 0.99; o.castShadow = q > 0.5; o.renderOrder = 4; } }
    const past1 = havoda ? 0 : 1; for (const [o, a, b] of eshik) o.rotation.set(ora(a, b, past1), 0, 0); for (const [o, a] of oyoq) { o.rotation.set(past1 ? 0 : a, 0, 0); } boʻlma.visible = !!past1 && rk < 0.5; for (const n of ['NoseGear_Axis', 'MainGear_L_Axis', 'MainGear_R_Axis']) { const o = ol(n); if (o) o.visible = !!past1; }
    ich.visible = rk > 0.001; const ochiq = havoda ? 0 : osish(t, tL - 0.1, tM + 0.2) * (1 - osish(t, ya.b + 1.4, ya.o - 1)); lyuk.rotation.set(-ochiq * 68 * Math.PI / 180, 0, 0);
    // dvigatel tomoni doim aylanadi, ventilyator tomoni mufta ulangandan keyin
    const w = 1.15, bA = t * w * 6.2832, qoʻsh = havoda ? 0 : osish(t, tM, tK + 0.15), aB = yigʻ(t, tK, qv.o) - Math.max(0, yigʻ(t, ya.b + 0.6, ya.o - 0.2)); valA.rotation.z = bA; valB.position.z = MZ + ora(0.24, 0.07, qoʻsh); valB.rotation.z = aB * w * 6.2832; parrak.rotation.z = bA; vent.rotation.y = -aB * w * 0.8 * 6.2832; const ish = havoda ? 0 : osish(t, tK, qv.o) * (1 - osish(t, ya.b + 0.6, ya.o - 0.4)); pr.material.opacity = 0.2 * ish;
    // soplo
    const bur = havoda ? 0 : osish(t, tO + 0.1, tS + 0.9) * (1 - osish(t, ya.b + 0.5, ya.o - 0.9)), L = ora(0.012, 0.27, bur); boʻg.forEach(([g, q], i) => { g.position.z = i ? -L : 0; g.rotation.x = -bur * Math.PI / 8; q.scale.z = L * 1.12; q.position.z = -L / 2; }); uch.position.z = -L; uch.scale.z = ora(1, 0.62, bur);
    // havo
    const hk = havoda ? 0 : osish(t, hv.b + 0.1, hv.b + 1) * (1 - osish(t, YERGA - 0.2, YERGA + 0.5)), jk = havoda ? 0 : bur * (t < YERGA ? 1 : 1 - osish(t, YERGA - 0.2, YERGA + 0.4)), oʻtk = t > ku.o ? 0.35 : 0.75, tub = Math.min(9, bal - 0.1 + 2);
    joyla(yuq, hk * oʻtk, (p, i, u) => { const f = rn(i) * 6.2832, R = 0.12 + rn(i + 300) * 0.4, k = (1 - u) ** 2, r = R + k * (1.2 + rn(i + 500) * 2.2); p.set(vm.x + Math.cos(f) * r, vb.max.y + 0.03 + (1 - u) * (1.0 + rn(i + 900) * 2.2) * (0.35 + 0.65 * (1 - k * 0.6)), vm.z + Math.sin(f) * r * 0.9 + k * 0.7); }, t, 0.95);
    const ustun = (x0, y0, z0, R0) => (p, i, u) => { const f = rn(i) * 6.2832, r = Math.sqrt(rn(i + 300)) * R0 * (1 + u * 0.9); p.set(x0 + Math.cos(f) * r, y0 - u * tub, z0 + Math.sin(f) * r); };
    joyla(pas, hk * oʻtk, ustun(vm.x, vb.min.y, vm.z, 0.5), t, 1.1); model.updateMatrixWorld(true); const su = uch.localToWorld(v3(0, 0, -0.95)); model.worldToLocal(su); joyla(jet, jk * oʻtk, ustun(su.x, su.y, su.z, 0.42), t, 1.35);
    const ck = havoda ? 0 : (1 - osish(bal, 1.5, 9)) * (1 - osish(t, YERGA + 0.1, YERGA + 1.6)) * (t > ku.o ? 1 : 0); chang.forEach((q, i) => { const u = (rn(i + 11) + t * 0.55) % 1, f = rn(i + 77) * 6.2832, r = 2 + u * 13; q.visible = ck > 0.01; q.position.set(Math.cos(f) * r, GY + 0.35 + u * 1.5, Math.sin(f) * r + (i & 1 ? 2.7 : -5)); const z = 1.6 + u * 5; q.scale.set(z, z, 1); q.material.opacity = ck * 0.32 * Math.min(1, u * 5) * (1 - u); });
    // urgʻu
    const fl = Math.max(havoda ? rk * (t < tLek + 1 ? 0.95 : 0) : 0, oyna(t, tU, tD), oyna(t, t9 - 0.2, ku.o) * 0.8), en = oyna(t, tD, tV + 0.1), vl = Math.max(oyna(t, tV, oc.o), oyna(t, t29 - 0.1, qv.o) * 0.85), mf = oyna(t, tM, tK + 0.5); yondir(vent, fl * 0.8); xalqa.material.opacity = fl * 0.95; { const g = 1 + 0.05 * Math.sin(t * 5); xalqa.scale.set(g, 1, g); } yondir(dvig, en); yondir(valA, vl); yondir(valB, Math.max(vl, mf)); valA.children.at(-1).material.emissiveIntensity = 0.75 * Math.max(vl, mf); yondir(lyuk, oyna(t, tL - 0.1, tM - 0.1) * 0.55); for (const [, q] of boʻg) { q.material.emissive.set('#ffb020'); q.material.emissiveIntensity = 0.45 * oyna(t, tS - 0.2, nm.b + 0.4); }
    const dun = (x, y, z) => model.localToWorld(v3(x, y, z)), kuk = Math.min(1, qis((t - qv.b) / (V.soz('quvvat', 'ot') - qv.b))) , nk = qis((t - t9 + 0.3) / 1.1);
    return {
      kamera: kam(t), butun: null, eslatma: 'Illyustratsiya, ichki qismlar shartli',
      yorliqlar: [
        { matn: 'Ventilyator', izoh: 'diametri ≈ 1,3 m', nuqta: dun(0.2, vb.max.y, vm.z + 0.3), joy: [90, 330], k: oyna(t, tU, tD - 0.05) },
        { matn: 'Dvigatel', nuqta: dun(0.3, 0.38, -2.2), joy: [560, 330], k: oyna(t, tD, tV) },
        { matn: 'Val', nuqta: dun(0.08, 0.2, 0.7), joy: [90, 330], k: oyna(t, tV, oc.o) },
        { matn: 'Lyuk', nuqta: lyuk.getWorldPosition(v3()).add(v3(0, 0.55 * ochiq, 0.35)), joy: [100, 330], k: oyna(t, tL, tM - 0.05) },
        { matn: 'Mufta', izoh: 'valni ulaydi', nuqta: oʻq.localToWorld(v3(0, 0.24, MZ + 0.03)), joy: [100, 330], k: oyna(t, tM, ly.o) },
        { matn: 'Soplo', izoh: '90° ga buriladi', nuqta: uch.getWorldPosition(v3()), joy: [100, 330], k: oyna(t, tS, nm.o - 0.4) }
      ],
      sanoqlar: [
        { nom: 'VENTILYATOR', qiymat: 'ishlamayapti', olcham: 64, x: 90, y: 300, k: oyna(t, s('savol').b + 0.1, oc.b), rang: '#ffb020' },
        { nom: 'OT KUCHI', qiymat: (Math.round(29000 * kuk / 100) * 100).toLocaleString('ru-RU').replace(/\s/g, ' '), x: 90, y: 300, en: 330, k: oyna(t, qv.b + 0.1, qv.o), ulush: kuk },
        { nom: 'KOʻTARISH KUCHI', qiymat: '≈ ' + Math.round(9 * nk) + ' t', x: 90, y: 300, en: 330, k: oyna(t, t9 - 0.35, ku.o - 0.05), ulush: nk, rang: '#ffb020' },
        { nom: 'BALANDLIK', qiymat: bal.toFixed(1).replace('.', ',') + ' m', x: 90, y: 300, en: 250, k: oyna(t, qo.b + 0.15, qo.o) }
      ]
    };
  };
  return { sahna, model, kadr(t) { const F = 0.4, c = TT - F; return t > c ? { ...holat(0), aralash: { t: c, k: osish(t, c, TT) } } : holat(t); } };
}
