import * as THREE from 'three';
import { OrbitControls } from './vendor/OrbitControls.js';

const el = id => document.getElementById(id);
const state = JSON.parse(el('world-data').textContent);
const {temples,halls,deities,enshrinements} = state.records;
const p = temples.filter(t => t.region === '屏東' && t.geo);
const nodeKey = (kind,id) => kind + ':' + id;
const registry = new Map();
for (const [kind,rows] of Object.entries(state.records)) {
  for (const row of rows) registry.set(nodeKey(kind,row.id), {kind,row});
}
const provenance = state.source_commit || 'local build (commit not provided)';
el('provenance').textContent = 'Build commit: '+provenance+' · SHA-256: '+state.records_sha256+' · snapshot, not live streaming';
for (const t of temples.filter(t => !p.includes(t))) {
  const li=document.createElement('li');
  li.textContent=t.name+' · '+t.region+' · '+(t.geo?'outside Pingtung view':'座標未知');
  el('unlocated').append(li);
}
el('reload-world').onclick=()=>location.reload();
let renderer,controls,camera,scene,group,mode='geo',nodes=[],selected=null;
const status=el('world-status');
const host=el('world-canvas');
function show(key) {
  const rec=registry.get(key);
  if (!rec) return;
  selected=key;
  el('node-select').value=key;
  el('node-name').textContent=rec.row.name || rec.row.id;
  el('node-meta').textContent=rec.kind+' · '+rec.row.status;
  el('node-json').textContent=JSON.stringify(rec.row,null,2);
  el('node-source').href='https://github.com/metaverse-digital-creative/openclaw-faith/blob/'+(state.source_commit||'main')+'/data/'+rec.kind+'.json';
  el('node-links').replaceChildren();
  const links=[...new Set([...(rec.row.sources||[]),...(rec.row.geo?.sources||[])])];
  for(const url of links) {
    if(!/^https?:\/\//i.test(url)) continue;
    const a=document.createElement('a'); a.href=url; a.textContent=url; a.target='_blank'; a.rel='noopener noreferrer';
    const para=document.createElement('p'); para.append(a); el('node-links').append(para);
  }
  for(const m of nodes) m.material.emissive.setHex(m.userData.key===selected?0x9b7035:0x000000);
  if(renderer) renderer.render(scene,camera);
}
function populate(keys) {
  const sel=el('node-select'); sel.replaceChildren();
  for(const key of keys) {
    const rec=registry.get(key), opt=document.createElement('option');
    opt.value=key;opt.textContent=rec.kind+' · '+(rec.row.name||rec.row.id);sel.append(opt);
  }
  if(keys.length) show(keys[0]);
  else {el('node-name').textContent='無資料';el('node-meta').textContent='';el('node-json').textContent='';el('node-links').replaceChildren();}
}
el('node-select').onchange=e=>show(e.target.value);
function reset(){
  if(!camera) return;
  camera.position.set(1.5,1.45,1.8).multiplyScalar(mode==='geo'?1050:220);
  controls.target.set(0,0,0);controls.update();renderer.render(scene,camera);
}
function clear(){
  for(const child of [...group.children]) {
    group.remove(child);child.geometry?.dispose();child.material?.dispose();
  }
  nodes=[];
}
function add(kind,row,x,y,z,size){
  const color=kind==='temples'?0x7cd1a6:kind==='halls'?0x84aee3:0xe9c17a;
  const mesh=new THREE.Mesh(new THREE.BoxGeometry(size,size,size),new THREE.MeshStandardMaterial({color,transparent:row.status!=='verified',opacity:row.status==='verified'?1:.78}));
  mesh.position.set(x,y,z);mesh.userData.key=nodeKey(kind,row.id);group.add(mesh);nodes.push(mesh);
  return mesh;
}
function edge(a,b){
  const geo=new THREE.BufferGeometry().setFromPoints([a.position,b.position]);
  group.add(new THREE.Line(geo,new THREE.LineBasicMaterial({color:0x8ea9a4,transparent:true,opacity:.7})));
}
function draw(){
  if(!renderer) return;
  clear();
  el('geo-mode').setAttribute('aria-pressed',String(mode==='geo'));
  el('graph-mode').setAttribute('aria-pressed',String(mode==='graph'));
  let keys=[];
  if(mode==='geo'){
    const lat=p.reduce((s,t)=>s+t.geo.latitude,0)/Math.max(p.length,1),lon=p.reduce((s,t)=>s+t.geo.longitude,0)/Math.max(p.length,1);
    const grid=new THREE.GridHelper(2400,24,0x74998a,0x36544c); group.add(grid);
    for(const t of p) {
      const x=(t.geo.longitude-lon)*111320*Math.cos(lat*Math.PI/180),z=(lat-t.geo.latitude)*111320;
      add('temples',t,x,24,z,48);
    }
    keys=p.map(t=>nodeKey('temples',t.id));
    status.textContent=p.length+' 個屏東候選或已驗證座標 · 近似公尺投影，未知位置不放置';
  }else{
    const placed=new Map();
    for(const [kind,rows,x] of [['temples',temples,-180],['halls',halls,0],['deities',deities,180]]) {
      rows.forEach((r,i)=>{
        const mesh=add(kind,r,x,((i%2)*28), (i-(rows.length-1)/2)*34,16);
        const key=nodeKey(kind,r.id); placed.set(key,mesh);keys.push(key);
      });
    }
    for(const h of halls){
      const a=placed.get(nodeKey('temples',h.temple_id)),b=placed.get(nodeKey('halls',h.id));
      if(a&&b) edge(a,b);
    }
    for(const e of enshrinements){
      const a=placed.get(nodeKey('halls',e.hall_id)),b=placed.get(nodeKey('deities',e.deity_id));
      if(a&&b) edge(a,b);
      keys.push(nodeKey('enshrinements',e.id));
    }
    status.textContent=(temples.length+halls.length+deities.length)+' 個知識節點 · '+halls.length+' 殿堂關聯 · '+enshrinements.length+' 供奉關聯（非實際地理布局）';
  }
  populate(keys);reset();
}
el('geo-mode').onclick=()=>{mode='geo';draw();};
el('graph-mode').onclick=()=>{mode='graph';draw();};
el('reset-camera').onclick=reset;
try{
  renderer=new THREE.WebGLRenderer({antialias:true});
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  host.append(renderer.domElement);
  scene=new THREE.Scene();scene.background=new THREE.Color(0x132925);
  camera=new THREE.PerspectiveCamera(45,1,1,10000);
  controls=new OrbitControls(camera,renderer.domElement);
  controls.enableDamping=false; controls.minDistance=25;controls.maxDistance=6500;
  scene.add(new THREE.HemisphereLight(0xe9fff2,0x49685e,2.2));
  const light=new THREE.DirectionalLight(0xffffff,2);light.position.set(500,1000,700);scene.add(light);
  group=new THREE.Group();scene.add(group);
  controls.addEventListener('change',()=>renderer.render(scene,camera));
  const resize=()=>{const w=Math.max(host.clientWidth,1),h=Math.max(host.clientHeight,1);renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix();renderer.render(scene,camera);};
  new ResizeObserver(resize).observe(host);resize();
  let start;
  renderer.domElement.addEventListener('pointerdown',e=>{start=[e.clientX,e.clientY];});
  renderer.domElement.addEventListener('pointerup',e=>{
    if(!start||Math.hypot(e.clientX-start[0],e.clientY-start[1])>5) return;
    const r=renderer.domElement.getBoundingClientRect(),ray=new THREE.Raycaster();
    ray.setFromCamera(new THREE.Vector2((e.clientX-r.left)/r.width*2-1,-(e.clientY-r.top)/r.height*2+1),camera);
    const hit=ray.intersectObjects(nodes)[0];if(hit)show(hit.object.userData.key);
  });
  renderer.domElement.addEventListener('webglcontextlost',e=>{e.preventDefault();status.textContent='WebGL context lost. Use raw data below or reload.';});
  draw();
}catch(err){
  renderer=null;status.textContent='3D unavailable; use raw data below.';
  populate([...registry.keys()]);
}
