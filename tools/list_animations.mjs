import fs from 'fs';
import {
  SkeletonBinary, RegionAttachment, MeshAttachment, BoundingBoxAttachment,
  PathAttachment, PointAttachment, ClippingAttachment, TextureRegion
} from '@esotericsoftware/spine-core';

class DummyLoader {
  newRegionAttachment(skin, name, path) {
    const a = new RegionAttachment(name);
    a.region = new TextureRegion();
    return a;
  }
  newMeshAttachment(skin, name, path) {
    const a = new MeshAttachment(name);
    a.region = new TextureRegion();
    return a;
  }
  newBoundingBoxAttachment(skin, name) { return new BoundingBoxAttachment(name); }
  newPathAttachment(skin, name) { return new PathAttachment(name); }
  newPointAttachment(skin, name) { return new PointAttachment(name); }
  newClippingAttachment(skin, name) { return new ClippingAttachment(name); }
}

for (const file of process.argv.slice(2)) {
  const bin = new SkeletonBinary(new DummyLoader());
  const data = bin.readSkeletonData(fs.readFileSync(file));
  console.log('###', file.split(/[\\/]/).pop(), 'version', data.version, 'size', data.width, data.height);
  console.log('animations:', data.animations.map(a => `${a.name}(${a.duration.toFixed(2)}s)`).join(', '));
  console.log('skins:', data.skins.map(s => s.name).join(', '));
  console.log('bones:', data.bones.length, 'slots:', data.slots.length, 'events:', data.events.map(e => e.name).join(', '));
}
