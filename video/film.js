// The whole film as a function of time: draw(t) sets every position from t alone, so frames can be rendered in any order.
import * as T from 'three'; import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
const Q = new URLSearchParams(location.search), W = +Q.get('w') || 1920, H = +Q.get('h') || 1080;
export const LENGTH = 28;
const gl = new T.WebGLRenderer({antialias: true, preserveDrawingBuffer: true}); gl.setSize(W, H); document.body.append(gl.domElement);
gl.toneMapping = T.ACESFilmicToneMapping; gl.toneMappingExposure = .78; gl.shadowMap.enabled = true; gl.shadowMap.type = T.PCFSoftShadowMap;
const scene = new T.Scene(), cam = new T.PerspectiveCamera(35, W / H, .1, 9000), V = (x, y, z) => new T.Vector3(x, y, z);
const SUN = V(-.62, .52, .58).normalize(), cl = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), S = (a, b, t) => { t = cl((t - a) / (b - a)); return t * t * (3 - 2 * t) }, L = (a, b, k) => a + (b - a) * k;
const NOISE = `float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*f*(f*(f*6.-15.)+10.);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p,int o){float a=.5,s=0.;for(int i=0;i<8;i++){if(i>=o)break;s+=a*n(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}`;
// ---- sky, with a cloud deck below in the air scenes
const skyM = new T.ShaderMaterial({side: T.BackSide, depthWrite: false, toneMapped: true, uniforms: {sun: {value: SUN}, off: {value: 0}, deck: {value: 1}},
 vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
 fragmentShader: `uniform vec3 sun;uniform float off,deck;varying vec3 d;${NOISE}
 float cover(vec2 p){float c=fbm(p,7)+.35*fbm(p*.23+7.,3);return smoothstep(.56,.86,c);}
 void main(){vec3 r=normalize(d);float s=max(dot(r,sun),0.);vec3 zen=mix(vec3(.13,.33,.66),vec3(.10,.24,.52),deck),hor=mix(vec3(.80,.83,.84),vec3(.66,.79,.92),deck);
 vec3 c=mix(hor,zen,pow(clamp(r.y,0.,1.),.52));c+=vec3(1.,.82,.58)*(pow(s,9.)*.22+pow(s,400.)*2.5);
 if(r.y>0.){vec2 p=r.xz/(r.y+.09)*.8+off*.0004;float w=smoothstep(.5,.95,fbm(p*vec2(.7,2.2)+3.,6)+.12);c=mix(c,vec3(1.03),w*.5*smoothstep(.02,.25,r.y));}
 else if(deck>.5){float k=1./max(-r.y,.006);vec2 p=r.xz*k*.95+vec2(0.,off*.016);float a=cover(p),b=cover(p+sun.xz*.16);float lit=clamp(1.02-.62*b+.32*(a-b),.3,1.15);
  vec3 sea=vec3(.055,.17,.31),cloud=mix(vec3(.50,.60,.74),vec3(1.12,1.08,1.02),lit);vec3 g=mix(sea,cloud,a);c=mix(g,hor,exp(r.y*7.5));}
 else c=hor;gl_FragColor=vec4(c,1.);
 #include <tonemapping_fragment>
 #include <colorspace_fragment>
 }`});
const sky = new T.Mesh(new T.SphereGeometry(100, 48, 32), skyM); sky.frustumCulled = false; sky.renderOrder = -10; scene.add(sky);
const sun = new T.DirectionalLight('#fff1da', 4.2); sun.castShadow = true; sun.shadow.mapSize.set(4096, 4096); Object.assign(sun.shadow.camera, {left: -11, right: 11, top: 11, bottom: -11, near: 5, far: 70}); sun.shadow.bias = -.0004; sun.shadow.normalBias = .02; scene.add(sun, sun.target);
const pm = new T.PMREMGenerator(gl), envs = [0, 1].map(k => { skyM.uniforms.deck.value = k; const s = new T.Scene(), m = sky.clone(); m.material = skyM; s.add(m); return pm.fromScene(s, 0, .1, 200).texture });
// ---- runway
const GY = -2.015, ground = new T.Group(); scene.add(ground);
const land = new T.Mesh(new T.PlaneGeometry(9000, 9000).rotateX(-Math.PI / 2), new T.MeshStandardMaterial({roughness: .92, envMapIntensity: .5})); land.position.y = GY; land.receiveShadow = true; ground.add(land); const run = {value: 0};
land.material.onBeforeCompile = s => { s.uniforms.run = run; s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 wp;').replace('#include <begin_vertex>', '#include <begin_vertex>\nwp=(modelMatrix*vec4(position,1.)).xyz;');
 s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 wp;uniform float run;${NOISE}\nfloat bar(float x,float a,float b,float w){return smoothstep(a-w,a+w,x)*(1.-smoothstep(b-w,b+w,x));}`)
 .replace('#include <color_fragment>', `vec2 q=vec2(wp.x,wp.z+run);float far=length(wp.xz-cameraPosition.xz),w=.02+far*.0022,fade=1.-smoothstep(25.,120.,far),ax=abs(q.x);
 float g=fbm(q*vec2(1.,.6)*.35,6),fine=mix(.5,n(q*38.)*.6+n(q*90.)*.4,fade);vec3 tar=vec3(.115,.118,.122)*(.72+.42*g+.28*fine);float tyre=(bar(ax,1.2,3.4,1.1)*.55+bar(ax,0.,.8,.5)*.3)*fbm(vec2(q.x*5.,q.y*.03),4);tar*=1.-.75*tyre;
 float slab=min(abs(fract(q.y/7.5)-.5)*7.5,abs(fract(q.x/7.5)-.5)*7.5);tar*=1.-.25*fade*(1.-smoothstep(.015,.04+w*.4,abs(slab-0.)));
 float wear=.72+.35*fine-.25*tyre;float centre=bar(ax,-1.,.45,w)*bar(fract(q.y/50.)*50.,3.,33.,w*2.),edge=bar(ax,20.6,21.5,w);tar=mix(tar,vec3(.62,.62,.60)*wear,clamp(centre+edge,0.,1.)*.9);
 vec3 grass=mix(vec3(.115,.145,.05),vec3(.23,.215,.10),fbm(q*.045,5)*1.25)*(.72+.5*mix(.5,n(q*vec2(9.,5.)),fade));float on=1.-smoothstep(23.-w,23.+w,ax);
 vec3 col=mix(grass,tar,on);diffuseColor.rgb=mix(col,col,1.);`)
 .replace('#include <opaque_fragment>', `float hz=1.-exp(-pow(length(wp.xz-cameraPosition.xz)/1500.,1.35));outgoingLight=mix(outgoingLight,vec3(.80,.83,.84),hz);\n#include <opaque_fragment>`) };
const lampG = new T.CylinderGeometry(.09, .13, .32, 10), lamps = new T.InstancedMesh(lampG, new T.MeshStandardMaterial({color: '#f4e6b8', emissive: '#ffdf9a', emissiveIntensity: 2.2}), 160), m4 = new T.Matrix4(); lamps.frustumCulled = false; ground.add(lamps);
const treeG = new T.IcosahedronGeometry(1, 1), trees = new T.InstancedMesh(treeG, new T.MeshStandardMaterial({color: '#2f3f1f', roughness: 1, flatShading: true}), 2600); trees.frustumCulled = false; ground.add(trees); const rn = i => { const s = Math.sin(i * 127.1 + 311.7) * 43758.5453; return s - Math.floor(s) };
const haze = new T.Color(.80, .83, .84); trees.material.onBeforeCompile = s => { s.fragmentShader = s.fragmentShader.replace('#include <opaque_fragment>', 'float hz=1.-exp(-pow(length(vViewPosition)/900.,1.3));outgoingLight=mix(outgoingLight,vec3(.80,.83,.84),hz);\n#include <opaque_fragment>') };
// ---- smoke from the tyres
const puffT = (() => { const c = document.createElement('canvas'); c.width = c.height = 128; const x = c.getContext('2d'); for (let i = 0; i < 26; i++) { const a = rn(i) * 6.3, r = rn(i + 50) * 30, X = 64 + Math.cos(a) * r, Y = 64 + Math.sin(a) * r, R = 14 + rn(i + 90) * 20, g = x.createRadialGradient(X, Y, 0, X, Y, R); g.addColorStop(0, 'rgba(255,255,255,.16)'); g.addColorStop(1, 'rgba(255,255,255,0)'); x.fillStyle = g; x.fillRect(0, 0, 128, 128) } return new T.CanvasTexture(c) })();
const puffs = Array.from({length: 70}, () => { const s = new T.Sprite(new T.SpriteMaterial({map: puffT, transparent: true, depthWrite: false, color: '#dfe2e4'})); scene.add(s); return s });
// ---- aircraft
const plane = new T.Group(), tilt = new T.Group(), hull = new T.Group(); scene.add(plane); plane.add(tilt); tilt.add(hull); const PIV = V(0, GY, -2.045); tilt.position.copy(PIV); hull.position.copy(PIV).negate();
const load = f => new GLTFLoader().loadAsync('/blender/' + f), [up, down] = await Promise.all([load('f35b.glb'), load('f35b_gear_down.glb')]); hull.add(down.scene); const legs = [], doors = [], wheels = []; let fanDoor, fan;
const ax = o => 2 * Math.atan2(o.quaternion.x, o.quaternion.w), near = (a, b) => { while (a - b > Math.PI) a -= 2 * Math.PI; while (b - a > Math.PI) a += 2 * Math.PI; return a };
down.scene.updateMatrixWorld(true); const found = []; down.scene.traverse(o => { if (/^F35B_/.test(o.name) && !/(_Axis|_\d+)$/.test(o.name)) found.push(o) });
for (const o of found) { const p = up.scene.getObjectByName(o.name), n = o.name; if (/Wheel/.test(n)) wheels.push([o, /Nose/.test(n) ? .2736 : .4224]); else if (/(Gear|Axle)(_[LR])?$/.test(n) && !/Bays/.test(n)) legs.push([o, ax(o), near(ax(p), ax(o))]); else if (/(Nose|Main)Door/.test(n)) doors.push([o, near(ax(p), 0), near(ax(o), near(ax(p), 0))]); else if (/FanDoor/.test(n)) fanDoor = o; else if (/LiftFan/.test(n)) fan = o }
hull.traverse(o => { if (!o.isMesh) return; const g = /glass/i.test(o.material.name); o.castShadow = !g; o.receiveShadow = true; let m = o.material;
 if (g) { m = o.material = new T.MeshPhysicalMaterial({color: '#b98f4a', transparent: true, opacity: .34, roughness: .04, metalness: .1, envMapIntensity: 1.5, depthWrite: false}); o.renderOrder = 3 }
 else if (/^Paint/.test(m.name) && !m.userData.done) { m.userData.done = 1; m.roughness = .5; m.metalness = .22; m.color.multiplyScalar(1.2); m.onBeforeCompile = s => { s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 op;').replace('#include <begin_vertex>', '#include <begin_vertex>\nop=position;'); s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec3 op;' + NOISE).replace('#include <color_fragment>', '#include <color_fragment>\nfloat wv=fbm(op.xz*vec2(3.4,.55)+op.y,5)*.6+fbm(op.xz*1.4+op.y*2.,4)*.5;diffuseColor.rgb*=.78+.42*wv;').replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor+=(.5-wv)*.22;') } } });
// the fan turns about its own middle
if (fan) { const b = new T.Box3().setFromObject(fan), c = b.getCenter(V(0, 0, 0)), piv = new T.Group(); fan.parent.worldToLocal(c); piv.position.copy(c); fan.parent.add(piv); piv.attach(fan); fan = piv }

// ---------------------------------------------------------------- the story
const CUT = [5.6, 11.2, 15.2, 17.6], TOUCH = 13.1, NOSE_DOWN = 15.4, STOP = 20.2, V0 = 62;
const dist = t => { const a = V0 / (STOP - TOUCH); if (t <= TOUCH) return V0 * (t - TOUCH); const u = Math.min(t, STOP) - TOUCH; return V0 * u - a * u * u / 2 };
const wob = (t, s) => Math.sin(t * 1.31 + s) * .6 + Math.sin(t * 2.17 + s * 2.3) * .4, look = (p, a, f) => { cam.position.copy(p); cam.fov = f; cam.up.set(0, 1, 0); cam.lookAt(a); cam.updateProjectionMatrix() };
function draw(t) {
  const air = t < CUT[1], shot = CUT.findIndex(c => t < c), k = shot < 0 ? 4 : shot;
  skyM.uniforms.deck.value = air ? 1 : 0; skyM.uniforms.off.value = air ? t * 11 : 0; scene.environment = envs[air ? 1 : 0]; scene.environmentIntensity = air ? .8 : .62; ground.visible = !air; sun.intensity = air ? 4.4 : 4;
  const g = air ? S(6.3, 10.3, t) * .999 + (t > 10.3 ? .001 : 0) : 1, open = Math.min(1, g / .35), stow = 1 - cl((g - .3) / .7), lid = S(20.9, 23.2, t);
  for (const [o, a, b] of doors) o.rotation.set(L(a, b, open), 0, 0); for (const [o, a, b] of legs) o.rotation.set(L(a, b, stow), 0, 0);
  if (fanDoor) fanDoor.rotation.set(-lid * 68 * Math.PI / 180, 0, 0); if (fan) fan.rotation.y = lid > 0 ? Math.max(0, t - 22) ** 2 * 1.7 : 0;
  const d = air ? 0 : dist(t); run.value = d; for (const [o, r] of wheels) o.rotation.set(d > 0 ? d / r : 0, 0, 0);
  plane.position.set(0, 0, 0); plane.rotation.set(0, 0, 0); tilt.rotation.set(0, 0, 0);
  if (air) { const roll = k == 0 ? L(-.42, .1, S(.2, 5, t)) : wob(t, 1) * .018; plane.rotation.set(-.035 + wob(t, 3) * .008, 0, roll); plane.position.y = wob(t * .8, 5) * .12 }
  else { const h = t < TOUCH ? (TOUCH - t) * 2.1 * (1 - .32 * S(11.6, TOUCH, t)) : 0, settle = t >= TOUCH ? Math.exp(-(t - TOUCH) * 5) * Math.sin((t - TOUCH) * 13) * .035 : 0; plane.position.y = h + settle; tilt.rotation.x = -.135 * (1 - S(TOUCH + .7, NOSE_DOWN, t)) + (t > STOP - .5 ? Math.exp(-Math.max(0, t - STOP) * 4) * Math.sin(Math.max(0, t - STOP) * 9) * .006 : 0); plane.rotation.z = t < TOUCH ? wob(t, 2) * .012 * S(TOUCH, TOUCH - .8, t) : 0 }
  if (k == 0) { const e = t / CUT[0], a = L(.55, -.72, S(-.15, 1.1, e)), R = L(15, 21, e); look(V(Math.sin(a) * R, L(1.2, 6.4, e), Math.cos(a) * R), V(0, .1, L(1.4, -.4, e)), L(30, 38, e)) }
  else if (k == 1) { const e = (t - CUT[0]) / (CUT[1] - CUT[0]); look(V(L(-8.6, -5.2, e), L(-3.4, -4.4, e), L(9.6, 4.6, S(0, 1, e))), V(0, -1.1, L(1.2, .5, e)), L(42, 47, e)) }
  else if (k == 2) { const e = (t - CUT[1]) / (CUT[2] - CUT[1]); look(V(L(-15.5, -12, e), GY + L(1.1, 1.5, e), L(14, 6, S(0, 1, e))), V(0, L(plane.position.y * .75, -.35, S(.3, .7, e)), L(1, -.6, e)), L(40, 44, e)) }
  else if (k == 3) { const e = (t - CUT[2]) / (CUT[3] - CUT[2]), j = .012 * (1 - e); look(V(-4.7 + wob(t * 17, 1) * j, GY + .62 + wob(t * 19, 4) * j, L(2.6, 1.2, e)), V(-1.4, GY + .95, L(-1.6, -2.4, e)), 46) }
  else { const e = S(17.6, 28, t), a = L(.62, -.98, S(17.6, 27.6, t)), R = L(15, 13.5, S(17.6, 22.5, t)) + 6.5 * S(24.8, 28, t), y = L(.35, 5.6, S(19.4, 23, t)) - 1.4 * S(25, 28, t); look(V(Math.sin(a) * R, y, Math.cos(a) * R), V(0, L(-.35, .25, S(20, 23, t)), L(.4, 1.5, S(20, 23, t)) - 1.4 * S(25, 28, t)), 40 - 6 * S(20.4, 23, t) + 4 * S(25, 28, t)) }
  sky.position.copy(cam.position); sun.target.position.set(0, -.6, 0); sun.position.copy(SUN).multiplyScalar(35); sun.target.updateMatrixWorld();
  if (!air) { for (let i = 0; i < 160; i++) { const z = (i >> 1) * 30 - ((d + 6000) % 30) - 600; lamps.setMatrixAt(i, m4.makeTranslation(i & 1 ? 22.6 : -22.6, GY + .16, z)) } lamps.instanceMatrix.needsUpdate = true;
    const q = new T.Quaternion(), p = V(0, 0, 0), s = V(0, 0, 0); for (let i = 0; i < 2600; i++) { const side = i & 1 ? 1 : -1, z = ((rn(i) * 3000 - d) % 3000 + 3000) % 3000 - 1500, r = 3 + rn(i + 1e3) ** 2 * 6; p.set(side * (240 + rn(i + 2e3) * 150), GY + r * .45, z); s.set(r * (.8 + rn(i + 5e3) * .6), r * (.9 + rn(i + 6e3) * .7), r); trees.setMatrixAt(i, m4.compose(p, q.setFromAxisAngle(V(0, 1, 0), rn(i) * 6), s)) } trees.instanceMatrix.needsUpdate = true }
  puffs.forEach((s, i) => { const born = TOUCH + (i >> 1) * .012, a = t - born; s.visible = !air && a > 0 && a < 2.4; if (!s.visible) return; const e = a / 2.4, back = dist(t) - dist(born), sd = i & 1 ? 1 : -1; s.position.set(sd * (2.17 + (rn(i) - .3) * 1.1 * Math.sqrt(a)), GY + .25 + Math.sqrt(a) * (.35 + rn(i + 9) * .9), -2.1 - back * (.86 + rn(i + 20) * .14)); const z = .5 + Math.sqrt(a) * (2 + rn(i + 30) * 1.6); s.scale.set(z, z, 1); s.material.rotation = rn(i + 40) * 6 + a * .5; s.material.opacity = .85 * (1 - e) ** 1.6 });
  gl.render(scene, cam);
}
window.info = {legs: legs.map(l => [l[0].name, l[1].toFixed(2), l[2].toFixed(2)]), doors: doors.map(l => [l[0].name, l[1].toFixed(2), l[2].toFixed(2)]), wheels: wheels.length, fanDoor: !!fanDoor, fan: !!fan};
window.LENGTH = LENGTH; const mix = document.createElement('canvas'); mix.width = W; mix.height = H; const mx = mix.getContext('2d');
window.frame = (t, q = .95, subs = 1) => { for (let i = 0; i < subs; i++) { let u = t + (i / subs - .5) * .5 / 30; const c = CUT.find(c => Math.abs(c - t) < .02); if (c) u = t; draw(Math.max(0, u)); mx.globalAlpha = 1 / (i + 1); mx.drawImage(gl.domElement, 0, 0) } return mix.toDataURL('image/jpeg', q) }; window.ready = 1;
if (Q.has('play')) { const s = performance.now(); (function f() { draw((performance.now() - s) / 1000 % LENGTH); requestAnimationFrame(f) })() }
