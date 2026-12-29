import * as THREE from 'three';
import { NOISE, paint } from './assets.js';
import { rngOf } from '../sim/sim.js';

export const SUN = new THREE.Vector3(-.62, .62, .48).normalize();
const FOG = new THREE.Color('#c3c6bf');

const SKY = /* glsl */`
vec3 skyCol(vec3 d){
  float h=max(d.y,0.);
  vec3 c=mix(vec3(.80,.78,.70),vec3(.40,.53,.66),smoothstep(0.,.55,h));
  float s=max(dot(d,uSun),0.);
  c+=vec3(1.,.78,.5)*(pow(s,6.)*.18+pow(s,60.)*.35);
  vec2 q=d.xz/(d.y+.18)*1.5+uT*.004;
  float n=fb2(q)+.35*fb2(q*2.7+3.); float cl=smoothstep(.55,1.0,n);
  vec3 cc=mix(vec3(.60,.62,.64),vec3(1.,.96,.88),smoothstep(.5,1.05,fb2(q+uSun.xz*.25)+.25));
  c=mix(c,cc,cl*.8*smoothstep(.02,.22,h));
  return mix(vec3(.55,.565,.53),c,smoothstep(-.02,.10,d.y));
}`;

export class World {
  constructor(scene, renderer, { models, tex, map }, q) {
    this.scene = scene; this.map = map;
    this.uT = { value: 0 };
    scene.fog = new THREE.Fog(FOG, 150, 430);
    this.sky(scene, renderer); this.lights(scene, q); this.terrain(tex, map); this.sea(map); this.props(models, map, q);
  }

  sky(scene, renderer) {
    const mat = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false, uniforms: { uSun: { value: SUN }, uT: this.uT },
      vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
      fragmentShader: `varying vec3 d;uniform vec3 uSun;uniform float uT;${NOISE}${SKY}void main(){gl_FragColor=vec4(skyCol(normalize(d)),1.);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
      }` });
    const dome = new THREE.Mesh(new THREE.SphereGeometry(10, 48, 24), mat); dome.frustumCulled = false; dome.renderOrder = -10;
    this.dome = dome; this.ambient(renderer);
    scene.environmentIntensity = .62;
  }

  /** Luz do ambiente tirada do céu. Refeita se a placa de vídeo reiniciar. */
  ambient(renderer) {
    const s2 = new THREE.Scene(); s2.add(this.dome);
    const pm = new THREE.PMREMGenerator(renderer), tm = renderer.toneMapping; renderer.toneMapping = THREE.NoToneMapping;
    this.scene.environment = pm.fromScene(s2, .03).texture; renderer.toneMapping = tm; pm.dispose(); this.scene.add(this.dome);
  }

  lights(scene, q) {
    const s = this.sun = new THREE.DirectionalLight('#ffe6bd', 3.4);
    s.castShadow = q.shadow > 0; if (q.shadow) s.shadow.mapSize.set(q.shadow, q.shadow);
    s.shadow.camera.near = 10; s.shadow.camera.far = 420; s.shadow.bias = -.0006; s.shadow.normalBias = .06; s.shadow.radius = 2.5;
    scene.add(s, s.target, new THREE.HemisphereLight('#cfdcea', '#8c7a55', .55));
  }

  /** A caixa de sombra segue o que a câmera olha. */
  focus(t, dist) {
    const r = Math.min(120, 26 + dist * .72), c = this.sun.shadow.camera, st = r * 2 / (this.sun.shadow.mapSize.x || 1) * 8;
    const x = Math.round(t.x / st) * st, z = Math.round(t.z / st) * st;
    this.sun.target.position.set(x, 6, z); this.sun.position.copy(SUN).multiplyScalar(200).add(this.sun.target.position);
    if (Math.abs(c.right - r) > 1.5) { c.left = c.bottom = -r; c.right = c.top = r; c.updateProjectionMatrix(); }
  }

  terrain(tex, map) {
    const { nx, nz, step, x0, z0, h } = map, pos = new Float32Array(nx * nz * 3), uv = new Float32Array(nx * nz * 2), idx = new Uint32Array((nx - 1) * (nz - 1) * 6);
    for (let j = 0, k = 0; j < nz; j++) for (let i = 0; i < nx; i++, k++) {
      pos[k * 3] = x0 + i * step; pos[k * 3 + 1] = h[k]; pos[k * 3 + 2] = z0 + j * step; uv[k * 2] = i / (nx - 1); uv[k * 2 + 1] = 1 - j / (nz - 1);
    }
    let o = 0;
    for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) { const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1; idx.set([a, c, b, b, c, d], o); o += 6; }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('uv', new THREE.BufferAttribute(uv, 2)); g.setIndex(new THREE.BufferAttribute(idx, 1)); g.computeVertexNormals();
    const m = new THREE.MeshStandardMaterial({ map: tex, roughness: .96, envMapIntensity: .8 });
    m.onBeforeCompile = (s) => {
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vW;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvW=position;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vW;${NOISE}`)
        .replace('#include <map_fragment>', `#include <map_fragment>
          float dn=vn2(vW.xz*3.1)*.5+vn2(vW.xz*9.7)*.32+vn2(vW.xz*27.)*.18;
          float fade=1.-smoothstep(60.,170.,length(vViewPosition));
          diffuseColor.rgb*=mix(1.,.72+dn*.56,fade*.85);
          float wet=smoothstep(.75,.05,vW.y+(dn-.5)*.3); diffuseColor.rgb*=1.-wet*.28;`)
        .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=mix(roughness,.34,wet*.8);');
    };
    const mesh = new THREE.Mesh(g, m); mesh.receiveShadow = true; mesh.castShadow = false; this.scene.add(mesh); this.ground = mesh;
    // morros ao longe, para a borda do mapa não aparecer
    const far = new THREE.Mesh(new THREE.PlaneGeometry(1400, 420, 60, 18).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#7b8455', roughness: 1 }));
    const fp = far.geometry.attributes.position, R = rngOf(7), ph = [R() * 6, R() * 6, R() * 6];
    for (let i = 0; i < fp.count; i++) { const x = fp.getX(i), z = fp.getZ(i) - 340, e = Math.max(0, (-z - 145) / 80); fp.setXYZ(i, x, 8 + Math.min(e, 3) * (7 + 6 * Math.sin(x * .017 + ph[0]) + 4 * Math.sin(x * .041 + z * .02 + ph[1])), z); }
    far.geometry.computeVertexNormals(); this.scene.add(far);
    for (const s of [-1, 1]) {
      const w = new THREE.Mesh(new THREE.PlaneGeometry(420, 190, 30, 20).rotateX(-Math.PI / 2), far.material), p = w.geometry.attributes.position;
      for (let i = 0; i < p.count; i++) { const x = p.getX(i) + s * 358, z = p.getZ(i) - 60, c = Math.min(1, Math.max(0, (6 - z) / 22)); p.setXYZ(i, x, -2 + c * c * (3 - 2 * c) * (13 + 5 * Math.sin(x * .03) + 3 * Math.sin(z * .06)), z); }
      w.geometry.computeVertexNormals(); this.scene.add(w);
    }
  }

  sea(map) {
    const ht = new THREE.DataTexture(Uint16Array.from(map.h, (v) => THREE.DataUtils.toHalfFloat(v)), map.nx, map.nz, THREE.RedFormat, THREE.HalfFloatType);
    ht.minFilter = ht.magFilter = THREE.LinearFilter; ht.needsUpdate = true;
    const m = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { uT: this.uT, uSun: { value: SUN }, uH: { value: ht }, uB: { value: new THREE.Vector4(map.x0, map.z0, map.x1, map.z1) }, uFog: { value: FOG } },
      vertexShader: 'varying vec3 w;void main(){vec4 p=modelMatrix*vec4(position,1.);w=p.xyz;gl_Position=projectionMatrix*viewMatrix*p;}',
      fragmentShader: `varying vec3 w;uniform float uT;uniform vec3 uSun,uFog;uniform sampler2D uH;uniform vec4 uB;${NOISE}${SKY}
      float wave(vec2 p){return vn2(p*.16+vec2(0,-uT*.32))*1.5+vn2(p*.42+vec2(uT*.2,-uT*.5))*.7+vn2(p*1.2+vec2(-uT*.4,-uT*.7))*.26+vn2(p*3.1-uT*.8)*.09;}
      void main(){
        vec2 uv=(w.xz-uB.xy)/(uB.zw-uB.xy); float dep=9.;
        vec2 cu=clamp(uv,.002,.998); dep=-texture2D(uH,cu).r; if(uv.y>1.)dep=9.; if((uv.x<0.||uv.x>1.)&&uv.y<1.)dep=clamp((w.z-40.)*.18,-1.,9.);
        vec3 V=normalize(cameraPosition-w); float dist=length(cameraPosition-w);
        float e=.22+dist*.0016; float a=wave(w.xz),b=wave(w.xz+vec2(e,0)),c=wave(w.xz+vec2(0,e));
        float amp=mix(.5,.16,smoothstep(80.,320.,dist))*smoothstep(-.1,2.5,dep);
        vec3 N=normalize(vec3((a-b)/e*amp,1.,(a-c)/e*amp));
        float F=.03+.97*pow(1.-max(dot(N,V),0.),5.); vec3 R=reflect(-V,N); R.y=abs(R.y);
        vec3 deep=vec3(.065,.125,.135),mid=vec3(.16,.265,.245); vec3 body=mix(vec3(.36,.40,.31),mix(mid,deep,smoothstep(1.5,8.,dep)),smoothstep(0.,2.2,dep));
        body*=.8+a*.16; vec3 col=mix(body,skyCol(R),clamp(F,0.,.75));
        col+=vec3(1.,.86,.62)*pow(max(dot(R,uSun),0.),180.)*1.6;
        float sw=sin(uT*.55+w.x*.025)*.22; float d2=dep+sw*.6;
        float n=fb2(w.xz*.9+uT*.08), n2=fb2(w.xz*2.4-uT*.12);
        float line=fract(d2*.55-0.+uT*.10+n*.35); float br=smoothstep(.80,.97,line)*smoothstep(3.6,.5,dep)*smoothstep(.35,.6,n2);
        float edge=smoothstep(.42,.02,d2+n*.35-.12)*smoothstep(.25,.55,n2+.12);
        float caps=smoothstep(1.62,1.9,a+n*.25)*smoothstep(3.,8.,dep)*.55;
        float foam=clamp(br*.8+edge*.9+caps,0.,1.);
        col=mix(col,vec3(.93,.94,.90),foam);
        float al=smoothstep(-.12,.9,d2)*.93; al=max(al,foam*smoothstep(-.22,-.02,d2)); if(d2<-.25)discard;
        col=mix(col,uFog,smoothstep(150.,430.,dist)*.94);
        gl_FragColor=vec4(col,al);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
      }` });
    const g = new THREE.PlaneGeometry(1600, 900).rotateX(-Math.PI / 2); g.translate(0, 0, 465);
    const s = new THREE.Mesh(g, m); s.renderOrder = 1; this.scene.add(s);
  }

  props(models, map, q) {
    const mat = paint(false), groups = {}, d = new THREE.Object3D();
    const R = rngOf(3);
    for (const p of map.props) {
      const near = Math.abs(p[1]) < 85 && p[3] > -100;
      (groups[p[0] + (near ? '|1' : '|0')] ||= []).push(p);
    }
    const c = new THREE.Color();
    for (const [k, list] of Object.entries(groups)) {
      const [name, near] = k.split('|');
      for (const part of Object.values(models[name].parts)) {
        const m = new THREE.InstancedMesh(part.geo, mat, list.length);
        list.forEach((p, i) => { d.position.set(p[1], p[2], p[3]); d.rotation.set(0, p[4], 0); d.scale.setScalar(p[5]); d.updateMatrix(); m.setMatrixAt(i, d.matrix); m.setColorAt(i, c.setScalar(.88 + R() * .24)); });
        m.castShadow = near === '1'; m.receiveShadow = true; m.computeBoundingSphere(); this.scene.add(m);
      }
    }
    if (q.grass) {
      const geo = models.grass.parts.base.geo, m = new THREE.InstancedMesh(geo, paint(true), q.grass);
      let i = 0, t = 0;
      while (i < q.grass && t++ < q.grass * 8) {
        const x = (R() * 2 - 1) * 95, z = -100 + R() * 102;
        if (map.slope(x, z) > .9 || Math.hypot(x - map.tower.x, z - map.tower.z) < 13 || this.pathNear(x, z) < 3) continue;
        d.position.set(x, map.height(x, z), z); d.rotation.set(0, R() * 6, 0); d.scale.setScalar(.6 + R() * .8); d.updateMatrix(); m.setMatrixAt(i, d.matrix); m.setColorAt(i, c.setScalar(.8 + R() * .35)); i++;
      }
      m.count = i; m.receiveShadow = true; m.computeBoundingSphere(); this.scene.add(m); this.grass = m;
    }
    const b = models.balloon.parts.base; this.balloons = new THREE.InstancedMesh(b.geo, mat, 6); this.scene.add(this.balloons); this.balloons.frustumCulled = false;
  }

  pathNear(x, z) {
    let b = 1e9;
    for (const L of Object.values(this.map.lanes)) for (let i = 0; i < L.pts.length; i += 2) { const p = L.pts[i], q = Math.hypot(p.x - x, p.z - z); if (q < b) b = q; }
    return b;
  }

  update(t) {
    this.uT.value = t; paint.time.value = t;
    const d = new THREE.Object3D();
    [[-96, 34, 128], [-34, 38, 152], [36, 33, 146], [102, 37, 130], [-130, 40, 175], [146, 36, 178]].forEach(([x, y, z], i) => { d.position.set(x + Math.sin(t * .13 + i) * 2, y + Math.sin(t * .3 + i * 2), z); d.rotation.set(0, 1.2 + Math.sin(t * .1 + i) * .25, Math.sin(t * .4 + i) * .04); d.scale.setScalar(1.15); d.updateMatrix(); this.balloons.setMatrixAt(i, d.matrix); });
    this.balloons.instanceMatrix.needsUpdate = true;
  }
}
