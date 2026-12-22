import * as T from 'three';
import {GLTFLoader} from 'three/examples/jsm/loaders/GLTFLoader.js';
import {MeshoptDecoder} from 'three/examples/jsm/libs/meshopt_decoder.module.js';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';
import {Exploder} from './exploder.js';
window.shot=async(o)=>{
  const c=document.querySelector('canvas');
  const r=window.R??=new T.WebGLRenderer({canvas:c,antialias:true,preserveDrawingBuffer:true});
  r.setPixelRatio(1);r.setSize(o.w,o.h,false);r.toneMapping=T.ACESFilmicToneMapping;r.toneMappingExposure=o.exp??0.95;
  r.shadowMap.enabled=true;r.shadowMap.type=T.PCFSoftShadowMap;
  const s=new T.Scene();s.background=new T.Color(o.bg??'#b9bcbd');
  s.environment=window.ENV??=new T.PMREMGenerator(r).fromScene(new RoomEnvironment(),0.03).texture;s.environmentIntensity=o.env??0.5;
  const k=new T.DirectionalLight('#fff4e4',1.7);k.position.set(-1.6,2.6,1.9);k.castShadow=true;k.shadow.mapSize.set(4096,4096);
  Object.assign(k.shadow.camera,{left:-1,right:1,top:1,bottom:-1,near:1,far:7});k.shadow.radius=5;k.shadow.bias=-0.0004;k.shadow.normalBias=0.0006;s.add(k);
  const f=new T.Mesh(new T.PlaneGeometry(200,200),new T.MeshStandardMaterial({color:o.desk??'#8d8f90',roughness:.75}));f.rotation.x=-Math.PI/2;f.position.y=-0.0002;f.receiveShadow=true;s.add(f);
  const L=new GLTFLoader();L.setMeshoptDecoder(MeshoptDecoder);
  let info={};
  for(const m of o.models){const g=(await L.loadAsync(m.url)).scene;
    if(m.targetW||m.targetH){const b=new T.Box3().setFromObject(g),z=b.getSize(new T.Vector3());if(m.yaw)g.rotation.y=m.yaw;const k=m.targetW?m.targetW/z.x:m.targetH/z.y;g.scale.multiplyScalar(k);const b2=new T.Box3().setFromObject(g),c2=b2.getCenter(new T.Vector3());g.position.set(-c2.x+m.at[0],-b2.min.y+m.at[1],-c2.z+m.at[2]);}
    for(const h of m.hide||[]){const q=g.getObjectByName(h);if(q)q.visible=false;}
    g.traverse(x=>{if(x.isMesh){x.castShadow=x.receiveShadow=true;for(const t of [x.material.map,x.material.normalMap,x.material.roughnessMap])if(t)t.anisotropy=8;}
    });
    if(m.screen){const t=await new T.TextureLoader().loadAsync(m.screen);t.colorSpace=T.SRGBColorSpace;t.flipY=false;
      const a=g.getObjectByName('screen');if(a){t.flipY=false;a.material=new T.MeshPhysicalMaterial({color:a.material.color,roughness:a.material.roughness,emissive:'#fff',emissiveMap:t,emissiveIntensity:o.glow??0.85});}}
    if(m.plane){const t=await new T.TextureLoader().loadAsync(m.plane.tex);t.colorSpace=T.SRGBColorSpace;const p=new T.Mesh(new T.PlaneGeometry(...m.plane.size),new T.MeshStandardMaterial({color:'#222',emissive:'#fff',emissiveMap:t,emissiveIntensity:.85,roughness:.3}));p.position.set(...m.plane.at);s.add(p);}
    s.add(g);if(m.t!=null){const e=new Exploder(g);e.set(m.t);if(m.only)g.traverse(o=>{if(!o.isMesh)return;let y=o;while(y&&!y.userData.part)y=y.parent;if(y&&!m.only.includes(y.name))o.layers.disableAll()})}}
  const cam=new T.PerspectiveCamera(o.fov??28,o.w/o.h,.02,60);cam.position.set(...o.cam);cam.lookAt(...o.at);
  r.render(s,cam);info=r.info.render;const res={calls:info.calls,tris:info.triangles};return res;};
window.ready=1;
