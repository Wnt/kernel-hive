// shared player: reads the `hq` extras of <machine>.open.glb (docs/lab/HQ-MODELS.md)
import * as T from 'three';
const ease=x=>x*x*(3-2*x),clamp=x=>Math.min(1,Math.max(0,x));
export class Exploder{
  constructor(gltfScene){this.scene=gltfScene;this.parts=[];this.t=0;
    gltfScene.traverse(o=>{if(!o.userData.hq)return;const d=typeof o.userData.hq==='string'?JSON.parse(o.userData.hq):o.userData.hq;
      if(d.steps){this.root=o;this.info=d;o.userData.part={rest:o.position.clone(),scale:.001,m:d.motions,d}}
      else{this.parts.push(o);o.userData.part={rest:o.position.clone(),scale:1,m:d.motions,d}}});
    this.steps=this.info.steps;this.wires=(this.info.cables||[]).map(c=>this.cable(c))}
  find(id){return this.parts.find(p=>p.name===id)}
  set(t){this.t=t;const q=new T.Quaternion(),v=new T.Vector3(),a=new T.Vector3(),ax=new T.Vector3();
    for(const o of [this.root,...this.parts]){const p=o.userData.part;const pos=v.set(0,0,0),rot=new Map();
      for(const m of p.m){const k=ease(clamp((clamp(t-m.step+1)-m.span[0])/(m.span[1]-m.span[0])));
        if(m.move)pos.add(a.fromArray(m.move).multiplyScalar(k*p.scale));
        else{const id=JSON.stringify([m.at,m.axis]);const r=rot.get(id)||{m,deg:0};r.deg+=m.deg*k;rot.set(id,r)}}
      o.quaternion.identity();o.position.copy(p.rest).add(pos);
      for(const{m,deg}of rot.values())if(Math.abs(deg)>1e-4){q.setFromAxisAngle(ax.fromArray(m.axis).normalize(),deg*Math.PI/180);
        o.quaternion.premultiply(q);a.fromArray(m.at).multiplyScalar(p.scale);const b=a.clone().applyQuaternion(q);o.position.add(a).sub(b)}}
    this.scene.updateMatrixWorld(true);for(const w of this.wires)w.update()}
  cable(c){const S=20,R=5,n=c.wires.length,g=new T.BufferGeometry(),P=new Float32Array(n*(S+1)*R*3),N=new Float32Array(P.length),C=new Float32Array(P.length),I=[],col=new T.Color();
    c.wires.forEach((w,i)=>{col.set(w);for(let s=0;s<=S;s++)for(let r=0;r<R;r++){const k=(i*(S+1)+s)*R+r;col.toArray(C,k*3);if(s<S){const a=k,b=(i*(S+1)+s)*R+(r+1)%R;I.push(a,b+R,b,a,a+R,b+R)}}});
    g.setIndex(I);g.setAttribute('position',new T.BufferAttribute(P,3));g.setAttribute('normal',new T.BufferAttribute(N,3));g.setAttribute('color',new T.BufferAttribute(C,3));
    const mesh=new T.Mesh(g,new T.MeshStandardMaterial({vertexColors:true,roughness:.45,side:T.DoubleSide}));mesh.frustumCulled=false;mesh.castShadow=true;this.root.add(mesh);
    const A=this.find(c.a.node),B=this.find(c.b.node),inv=new T.Matrix4(),mx=new T.Matrix4();
    const at=(o,e)=>{mx.multiplyMatrices(inv,o.matrixWorld);return[new T.Vector3(...e.at).applyMatrix4(mx),new T.Vector3(...e.dir).transformDirection(mx),new T.Vector3(...e.spread).applyMatrix3(new T.Matrix3().setFromMatrix4(mx))]};
    const p=new T.Vector3(),d=new T.Vector3(),u=new T.Vector3(),w=new T.Vector3(),z=new T.Vector3(.3,.5,.81);
    const update=()=>{inv.copy(this.root.matrixWorld).invert();const[a,da,sa]=at(A,c.a),[b,db,sb]=at(B,c.b),h=Math.min(130,Math.max(18,a.distanceTo(b)*.55));
      for(let i=0;i<n;i++){const o=i-(n-1)/2,p0=a.clone().addScaledVector(sa,o),p3=b.clone().addScaledVector(sb,o),jit=c.flat?1:1+.12*Math.sin(i*2.4),[ha,hb]=c.reach||[h,h],p1=p0.clone().addScaledVector(da,ha*jit),p2=p3.clone().addScaledVector(db,hb*jit);
        for(let s=0;s<=S;s++){const t=s/S,q=1-t;p.set(0,0,0).addScaledVector(p0,q*q*q).addScaledVector(p1,3*q*q*t).addScaledVector(p2,3*q*t*t).addScaledVector(p3,t*t*t);
          d.set(0,0,0).addScaledVector(p1.clone().sub(p0),q*q).addScaledVector(p2.clone().sub(p1),2*q*t).addScaledVector(p3.clone().sub(p2),t*t).normalize();let wide=c.r;
          if(c.flat){u.copy(sa).lerp(sb,t);wide=u.length()*.56;u.addScaledVector(d,-u.dot(d)).normalize()}else u.crossVectors(d,z).normalize();w.crossVectors(u,d);
          for(let r=0;r<R;r++){const an=2*Math.PI*r/R,k=((i*(S+1)+s)*R+r)*3,x=Math.cos(an),y=Math.sin(an);for(let e=0;e<3;e++){const U=u.getComponent(e),W=w.getComponent(e);N[k+e]=(U*x*c.r+W*y*wide)/Math.hypot(x*c.r,y*wide);P[k+e]=p.getComponent(e)+U*x*wide+W*y*c.r}}}}
      g.attributes.position.needsUpdate=g.attributes.normal.needsUpdate=true};
    return{mesh,update}}
}
