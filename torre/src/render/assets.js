import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { GameMap } from '../sim/map.js';

const asset = (n) => new URL('../assets/' + n, import.meta.url).href, glbUrl = asset('models.glb'), texUrl = asset('terrain.jpg');

async function bytes(url, onp) {
  const r = await fetch(url); if (!r.ok) throw new Error(`${url}: ${r.status}`);
  const total = (!r.headers.get('content-encoding') && +r.headers.get('content-length')) || 1e7, rd = r.body.getReader(), parts = [];
  let n = 0;
  for (;;) {
    const { done, value } = await rd.read();
    if (done) break;
    parts.push(value); n += value.length; onp(Math.min(1, n / total));
  }
  const out = new Uint8Array(n); let o = 0;
  for (const p of parts) { out.set(p, o); o += p.length; }
  return out.buffer;
}

export const NOISE = /* glsl */`
float h31(vec3 p){p=fract(p*.3183099+.1);p*=17.;return fract(p.x*p.y*p.z*(p.x+p.y+p.z));}
float vn3(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);
 return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn2(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb2(vec2 p){return vn2(p)*.5+vn2(p*2.1+7.3)*.27+vn2(p*4.3+1.7)*.15+vn2(p*8.7)*.08;}
`;

/** Um material para tudo: a cor do vértice traz a pintura com a oclusão, e o alfa traz a rugosidade. */
export function paint(sway = false) {
  const m = new THREE.MeshStandardMaterial({ vertexColors: true, roughness: 1, metalness: 0, envMapIntensity: .9 });
  m.onBeforeCompile = (s) => {
    s.uniforms.uT = paint.time;
    s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vObj;uniform float uT;')
      .replace('#include <begin_vertex>', `#include <begin_vertex>\nvObj=position;${sway ? 'vec4 ip=instanceMatrix[3];float sw=max(0.,position.y)*.13;transformed.x+=sin(uT*1.7+ip.x*.35+ip.z*.2)*sw;transformed.z+=cos(uT*1.3+ip.z*.3)*sw*.6;' : ''}`);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vObj;${NOISE}`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float paintR = vColor.a; diffuseColor.a = opacity;
        float pn = vn3(vObj*2.3)*.6+vn3(vObj*9.)*.4;
        diffuseColor.rgb *= .84+pn*.32;`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor = clamp(paintR+(pn-.5)*.25,.12,1.);');
  };
  m.customProgramCacheKey = () => 'paint' + sway;
  return m;
}
paint.time = { value: 0 };

/** Textura do terreno, reduzida na abertura quando o aparelho tem pouca memória. */
async function ground(max) {
  if (max && window.createImageBitmap) try {
    const b = new Blob([await bytes(texUrl, () => {})], { type: 'image/jpeg' }), t = new THREE.Texture(await createImageBitmap(b, { resizeWidth: max, resizeHeight: Math.round(max * .8), resizeQuality: 'high', imageOrientation: 'flipY' }));
    t.flipY = false; t.needsUpdate = true; return t;
  } catch { /* navegador sem redução: usa a original */ }
  return new THREE.TextureLoader().loadAsync(texUrl);
}

export async function loadAssets(progress, max = 0) {
  const [buf, tex, mapData] = await Promise.all([bytes(glbUrl, (p) => progress(p * .85)), ground(max), fetch(asset('terrain.json')).then((r) => r.json())]);
  const gltf = await new GLTFLoader().parseAsync(buf, '');
  const models = {};
  gltf.scene.updateMatrixWorld(true);
  gltf.scene.traverse((o) => {
    if (!o.isMesh) return;
    const [model, part] = (o.userData.name || o.name).split('.');
    const g = o.geometry;
    (models[model] ||= { name: model, parts: {} }).parts[part] = { geo: g, pivot: o.position.clone() };
  });
  tex.colorSpace = THREE.SRGBColorSpace; tex.anisotropy = 8;
  progress(1);
  return { models, tex, map: new GameMap(mapData) };
}
