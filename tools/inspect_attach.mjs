import fs from 'fs';
import {
  SkeletonBinary, RegionAttachment, MeshAttachment, BoundingBoxAttachment,
  PathAttachment, PointAttachment, ClippingAttachment, TextureRegion
} from '@esotericsoftware/spine-core';

class DummyLoader {
  newRegionAttachment(skin, name, path) { const a = new RegionAttachment(name); a.region = new TextureRegion(); return a; }
  newMeshAttachment(skin, name, path) { const a = new MeshAttachment(name); a.region = new TextureRegion(); return a; }
  newBoundingBoxAttachment(skin, name) { return new BoundingBoxAttachment(name); }
  newPathAttachment(skin, name) { return new PathAttachment(name); }
  newPointAttachment(skin, name) { return new PointAttachment(name); }
  newClippingAttachment(skin, name) { return new ClippingAttachment(name); }
}

const file = process.argv[2];
const data = new SkeletonBinary(new DummyLoader()).readSkeletonData(fs.readFileSync(file));
const skin = data.skins[0];
for (const slot of data.slots) {
  const att = skin.getAttachment(slot.index, slot.name);
  if (!att) continue;
  let w = 0, h = 0;
  if (att.region) {
    w = att.region.width || 0;
    h = att.region.height || 0;
  }
  if (att.width) w = att.width;
  if (att.height) h = att.height;
  if (w > 400 || h > 400) {
    console.log(`${slot.name} | ${att.constructor.name} | ${w}x${h} | bone=${slot.boneData.name}`);
  }
}
