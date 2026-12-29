import * as THREE from 'three';

const M = new THREE.Matrix4(), P = new THREE.Matrix4(), WHITE = new THREE.Color(1, 1, 1);

/** Desenha qualquer quantidade de modelos: cada peça vira uma InstancedMesh refeita a cada quadro. */
export class Batch {
  constructor(scene, models, mat, shadows = true) { this.scene = scene; this.models = models; this.mat = mat; this.shadows = shadows; this.b = new Map(); }

  slot(model, part) {
    const k = model + '.' + part;
    let s = this.b.get(k);
    if (!s) {
      const p = this.models[model].parts[part];
      if (!p) throw new Error('Peça inexistente: ' + k);
      s = { geo: p.geo, pivot: p.pivot, n: 0, cap: 0, mesh: null };
      this.grow(s, 8); this.b.set(k, s);
    }
    return s;
  }

  grow(s, cap) {
    const old = s.mesh, m = new THREE.InstancedMesh(s.geo, this.mat, cap);
    m.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
    m.instanceColor = new THREE.InstancedBufferAttribute(new Float32Array(cap * 3).fill(1), 3).setUsage(THREE.DynamicDrawUsage);
    m.castShadow = m.receiveShadow = this.shadows; m.frustumCulled = false;
    if (old) { m.instanceMatrix.array.set(old.instanceMatrix.array); m.instanceColor.array.set(old.instanceColor.array); this.scene.remove(old); old.dispose(); }
    s.mesh = m; s.cap = cap; this.scene.add(m);
  }

  begin() { for (const s of this.b.values()) s.n = 0; }

  /** base = matriz do modelo; local = giro da peça em torno do próprio pivô. */
  draw(model, part, base, local, color = WHITE) {
    const s = this.slot(model, part);
    if (s.n >= s.cap) this.grow(s, s.cap * 2);
    P.makeTranslation(s.pivot.x, s.pivot.y, s.pivot.z);
    M.multiplyMatrices(base, P);
    if (local) M.multiply(local);
    M.toArray(s.mesh.instanceMatrix.array, s.n * 16);
    color.toArray(s.mesh.instanceColor.array, s.n * 3);
    s.n++;
  }

  all(model, base, color) { for (const p in this.models[model].parts) this.draw(model, p, base, null, color); }

  end() {
    for (const s of this.b.values()) {
      s.mesh.count = s.n; s.mesh.visible = s.n > 0;
      if (!s.n) continue;
      s.mesh.instanceMatrix.clearUpdateRanges(); s.mesh.instanceMatrix.addUpdateRange(0, s.n * 16); s.mesh.instanceMatrix.needsUpdate = true;
      s.mesh.instanceColor.clearUpdateRanges(); s.mesh.instanceColor.addUpdateRange(0, s.n * 3); s.mesh.instanceColor.needsUpdate = true;
    }
  }
}
