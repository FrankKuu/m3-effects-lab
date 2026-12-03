import {billboardBasis} from '../../../../../../web/model-transforms.cjs';
import { AnimationReference } from '../../../parsers/m3/animationreference';
import { createSkeletalNodes } from '../../skeletalnode';
import M3Node from './node';
import M3ModelInstance from './modelinstance';
import M3Bone from './bone';
import M3Sts from './sts';
import M3Stc from './stc';
import M3Stg from './stg';
import M3Model from './model';
import { quat, vec3 } from 'gl-matrix';

/**
 * M3 skeleton.
 */
export default class M3Skeleton {
  nodes: M3Node[];
  worldMatrices: Float32Array;
  instance: M3ModelInstance;
  modelNodes: M3Bone[];
  initialReference: Float32Array[];
  sts: M3Sts[];
  stc: M3Stc[];
  stg: M3Stg[];
  boneLookup: Uint16Array;
  billboardBehaviors: any[] = [];

  constructor(instance: M3ModelInstance) {
    const model = <M3Model>instance.model;
    const bones = model.bones;
    const boneLookup = model.boneLookup;
    const sharedNodeData = createSkeletalNodes(bones.length, M3Node);
    const nodes = sharedNodeData.nodes;

    this.nodes = nodes;
    this.worldMatrices = sharedNodeData.worldMatrices;
    this.instance = instance;
    this.modelNodes = bones;
    this.initialReference = model.initialReference;
    this.sts = model.sts;
    this.stc = model.stc;
    this.stg = model.stg;
    this.boneLookup = boneLookup;

    // Set the bone parent references
    for (let i = 0, l = bones.length; i < l; i++) {
      const bone = bones[i];

      if (bone.parent === -1) {
        nodes[i].parent = instance;
      } else {
        nodes[i].parent = nodes[bone.parent];
      }

      if (bone.billboard1) {
        nodes[i].billboarded = true;
      }
    }
  }

  update(dt: number): void {
    const instance = this.instance;
    const nodes = this.nodes;
    const modelNodes = this.modelNodes;

    for (let i = 0, l = nodes.length; i < l; i++) {
      const node = nodes[i];
      const modelNode = modelNodes[i];

      this.getValue4(<Float32Array>node.localRotation, modelNode.rotation, instance);
      this.getValue3(<Float32Array>node.localLocation, modelNode.location, instance);
      this.getValue3(<Float32Array>node.localScale, modelNode.scale, instance);

      node.recalculateTransformation(instance);
      const behavior = this.billboardBehaviors.find(b => b.boneIndex === i && b.billboardType === 6);
      if (behavior && instance.scene) {
        const camera = instance.scene.camera;
        const direction = Array.from(camera.directionZ).map(v => -v);
        const basis = billboardBasis(camera.location, node.worldLocation, camera.directionY, direction, behavior.cameraLookAt);
        if (basis) {
          const rotation = quat.normalize(quat.create(), quat.fromMat3(quat.create(), basis));
          if (modelNode.parent === -1) {
            // Root: official routine composes the animated bone rotation after facing.
            quat.mul(rotation, rotation, node.localRotation);
          } else {
            const correction = [behavior.unknown8a4fe2ab, behavior.unknown51d106ab, behavior.unknownb410610b, behavior.unknown6a9fde72];
            quat.mul(rotation, rotation, correction);
          }
          quat.mul(rotation, node.parent!.inverseWorldRotation, rotation);
          const original = quat.clone(node.localRotation);
          quat.copy(node.localRotation, rotation);
          node.recalculateTransformation(instance);
          quat.copy(node.localRotation, original);
        }
      }

      // Recalculate and update child nodes.
      // Note that this only affects normal nodes such as instances, and not skeletal nodes.
      for (const child of node.children) {
        child.recalculateTransformation();
        child.update(dt);
      }
    }
  }

  getValueUnsafe(animRef: AnimationReference, instance: M3ModelInstance): number | vec3 | quat | Uint8Array | null {
    const sequence = instance.sequence;

    if (sequence !== -1) {
      return this.stg[sequence].getValueUnsafe(animRef, instance);
    }

    return animRef.initValue;
  }

  getValue(animRef: AnimationReference, instance: M3ModelInstance): number {
    return <number>this.getValueUnsafe(animRef, instance);
  }

  getValue2(out: Float32Array, animRef: AnimationReference, instance: M3ModelInstance): Float32Array {
    const unsafeHeap = <Float32Array>this.getValueUnsafe(animRef, instance);

    out[0] = unsafeHeap[0];
    out[1] = unsafeHeap[1];

    return out;
  }

  getValue3(out: Float32Array, animRef: AnimationReference, instance: M3ModelInstance): Float32Array {
    const unsafeHeap = <Float32Array>this.getValueUnsafe(animRef, instance);

    out[0] = unsafeHeap[0];
    out[1] = unsafeHeap[1];
    out[2] = unsafeHeap[2];

    return out;
  }

  getValue4(out: Float32Array, animRef: AnimationReference, instance: M3ModelInstance): Float32Array {
    const unsafeHeap = <Float32Array>this.getValueUnsafe(animRef, instance);

    out[0] = unsafeHeap[0];
    out[1] = unsafeHeap[1];
    out[2] = unsafeHeap[2];
    out[3] = unsafeHeap[3];

    return out;
  }
}
