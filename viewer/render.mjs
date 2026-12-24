import {createRequire} from 'module'; const require=createRequire(import.meta.url);
import fs from 'fs'; import http from 'http'; import path from 'path';
const {chromium}=require('playwright'); const [,,json,out,...views]=process.argv; const W=1000,H=640;
const html=`<canvas id=c></canvas><script type=importmap>{"imports":{"three":"/m/build/three.module.js","three/addons/":"/m/examples/jsm/"}}</script><script type=module>
import * as T from 'three'; import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js'; import * as B from 'three/addons/utils/BufferGeometryUtils.js';
const d=await (await fetch('/d')).json(); const dec=(b,A)=>new A(Uint8Array.from(atob(b),c=>c.charCodeAt(0)).buffer);
const r=new T.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true}); r.setSize(${W},${H}); r.setClearColor('#dfe6ec'); r.toneMapping=T.ACESFilmicToneMapping; r.toneMappingExposure=1.15;
const S=new T.Scene(); const pm=new T.PMREMGenerator(r); S.environment=pm.fromScene(new RoomEnvironment(),0.04).texture; S.environmentIntensity=.75;
S.environmentRotation.set(Math.PI/2,0,0);
const L=new T.DirectionalLight('#fff',2.2); L.position.set(-250,-300,500); S.add(L); const L2=new T.DirectionalLight('#cfe0ff',.5); L2.position.set(300,200,-200); S.add(L2);
for(const b of d){const g0=new T.BufferGeometry(); g0.setAttribute('position',new T.BufferAttribute(dec(b.v,Float32Array),3)); g0.setIndex(new T.BufferAttribute(dec(b.t,Uint32Array),1));
 const g=b.n?g0:B.toCreasedNormals(g0,.45); if(b.n)g.setAttribute("normal",new T.BufferAttribute(dec(b.n,Float32Array),3)); S.add(new T.Mesh(g,new T.MeshStandardMaterial({color:b.color,roughness:.5,metalness:.15,transparent:b.op<1,opacity:b.op})));}
window.shot=(px,py,pz,tx,ty,tz,f)=>{const C=new T.PerspectiveCamera(f,${W}/${H},1,5000); C.up.set(...(pz>800?[-1,0,0]:[0,0,1])); C.position.set(px,py,pz); C.lookAt(tx,ty,tz); r.render(S,C)}; window.ok=1;
</script>`;
const srv=http.createServer((q,s)=>{if(q.url=='/d')s.end(fs.readFileSync(json));else if(q.url.startsWith('/m/')){s.setHeader('content-type','text/javascript');s.end(fs.readFileSync('node_modules/three/'+q.url.slice(3)))}else{s.setHeader('content-type','text/html');s.end(html)}}).listen(0);
const b=await chromium.launch({args:['--use-gl=swiftshader','--enable-webgl','--ignore-gpu-blocklist']}); const p=await b.newPage({viewport:{width:W,height:H}}); p.on('pageerror',e=>console.log(e.message));
await p.goto('http://localhost:'+srv.address().port); await p.waitForFunction('window.ok',null,{timeout:60000}); const bufs=[];
for(const v of views){const u=await p.evaluate(a=>{shot(...a);return c.toDataURL('image/png')},v.split(',').map(Number)); bufs.push(u)}
const n=bufs.length,cols=n>1?2:1; await p.setViewportSize({width:W*cols,height:H*Math.ceil(n/cols)}); await p.setContent('<body style="margin:0;display:flex;flex-wrap:wrap">'+bufs.map(u=>'<img width=${W} height=${H} src="'+u+'">').join('')+'</body>'); await p.screenshot({path:out}); await b.close(); srv.close();
