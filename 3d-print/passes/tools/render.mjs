// Headless three.js renderer. usage: node render.mjs scene.json
// scene: {out, w, h, bg, views:[{out, eye:[x,y,z], up:[..], target?, ortho?:bool}],
//         parts:[{stl, color, offset?:[x,y,z], opacity?}]}
import { createRequire } from 'module'; const { chromium } = createRequire(import.meta.url)('playwright');
import http from 'http'; import fs from 'fs'; import path from 'path';
const THREE_DIR = process.env.THREE_DIR || '/tmp/three/node_modules/three';
const scene = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const srv = http.createServer((req, res) => {
  const u = decodeURIComponent(req.url.split('?')[0]);
  let f = u.startsWith('/three/') ? path.join(THREE_DIR, u.slice(7)) : u.startsWith('/fs/') ? u.slice(3) : null;
  if (u === '/') { res.setHeader('content-type', 'text/html'); return res.end(PAGE); }
  if (!f || !fs.existsSync(f)) { res.statusCode = 404; return res.end(); }
  if (f.endsWith('.js')) res.setHeader('content-type', 'text/javascript');
  fs.createReadStream(f).pipe(res);
}).listen(0);
const PAGE = `<!doctype html><body style="margin:0"><canvas id=c></canvas>
<script type="importmap">{"imports":{"three":"/three/build/three.module.js","three/addons/":"/three/examples/jsm/"}}</script>
<script type=module>
import * as THREE from 'three';
import {STLLoader} from 'three/addons/loaders/STLLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
window.go = async (sc) => {
  const W=sc.w||1400,H=sc.h||1000;
  const r=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:true,preserveDrawingBuffer:true,alpha:true});
  r.setSize(W,H); r.setPixelRatio(1); r.shadowMap.enabled=true; r.shadowMap.type=THREE.PCFSoftShadowMap;
  r.toneMapping=THREE.ACESFilmicToneMapping; r.toneMappingExposure=sc.exposure||1.25;
  const s=new THREE.Scene(); if(sc.bg) s.background=new THREE.Color(sc.bg);
  const pm=new THREE.PMREMGenerator(r); s.environment=pm.fromScene(new RoomEnvironment(),0.04).texture; s.environmentIntensity=sc.env||0.9;
  const L=new STLLoader(); const grp=new THREE.Group(); s.add(grp);
  for(const p of sc.parts){ const g=await L.loadAsync('/fs'+p.stl); g.computeVertexNormals();
    const m=new THREE.MeshStandardMaterial({color:p.color,roughness:p.rough??(p.metal?0.35:0.62),metalness:p.metal?0.9:0.0,transparent:!!p.opacity,opacity:p.opacity||1,side:THREE.DoubleSide});
    const me=new THREE.Mesh(g,m); me.castShadow=true; me.receiveShadow=true; if(p.offset){ me.position.set(...p.offset); me.userData.ex=true; } grp.add(me);}
  if(sc.rot) grp.rotation.set(...sc.rot);
  grp.updateMatrixWorld(true);
  if(sc.ground){ const b0=new THREE.Box3(); grp.children.forEach(ch=>{ if(!ch.userData.ex) b0.expandByObject(ch); });
    const pl=new THREE.Mesh(new THREE.PlaneGeometry(4000,4000),new THREE.ShadowMaterial({opacity:0.22})); pl.rotation.x=-Math.PI/2; pl.position.y=b0.min.y-0.05; pl.receiveShadow=true; s.add(pl); }
  const box=new THREE.Box3().setFromObject(grp); const c=box.getCenter(new THREE.Vector3()); const size=box.getSize(new THREE.Vector3()).length();
  const outs=[];
  for(const v of sc.views){
    const up=new THREE.Vector3(...(v.up||[0,1,0])); const tgt=v.target?new THREE.Vector3(...v.target):c.clone();
    const dir=new THREE.Vector3(...v.eye).normalize();
    const cam=new THREE.OrthographicCamera(-1,1,1,-1,0.1,size*10);
    const zoom=(v.span||size*0.62); cam.left=-zoom*W/H/1; cam.right=zoom*W/H; cam.top=zoom; cam.bottom=-zoom;
    cam.left/=1; cam.updateProjectionMatrix();
    cam.position.copy(tgt).addScaledVector(dir,size*3); cam.up.copy(up); cam.lookAt(tgt);
    const key=new THREE.DirectionalLight(0xffffff,sc.key||2.2); 
    const kd=dir.clone().multiplyScalar(2).add(up.clone().multiplyScalar(1.6)).add(new THREE.Vector3().crossVectors(up,dir).multiplyScalar(-1.3));
    key.position.copy(tgt).addScaledVector(kd.normalize(),size*2); key.target.position.copy(tgt); key.castShadow=true;
    key.shadow.mapSize.set(4096,4096); const sc2=key.shadow.camera; sc2.left=-size;sc2.right=size;sc2.top=size;sc2.bottom=-size;sc2.near=0.1;sc2.far=size*6; key.shadow.bias=-0.0005; key.shadow.radius=4;
    s.add(key); s.add(key.target);
    r.render(s,cam); outs.push(r.domElement.toDataURL('image/png')); s.remove(key); s.remove(key.target);
  }
  return outs;
};
window.ready=true;
</script>`;
const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
const pg = await b.newPage(); pg.on('console', m => { if (m.type() === 'error') console.error(m.text()); });
await pg.goto(`http://127.0.0.1:${srv.address().port}/`); await pg.waitForFunction('window.ready');
const outs = await pg.evaluate(sc => window.go(sc), scene);
outs.forEach((d, i) => fs.writeFileSync(scene.views[i].out, Buffer.from(d.split(',')[1], 'base64')));
await b.close(); srv.close();
