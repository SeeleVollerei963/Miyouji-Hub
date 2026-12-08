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
console.log('###', file, data.version);
console.log('slots:');
for (const s of data.slots) {
  const skin = data.skins[0];
  const att = skin.getAttachment(s.index, s.name);
  console.log(`- ${s.name} | bone=${s.boneData.name} | att=${att ? att.name : '(none)'}`);
}
console.log('bones:');
console.log(data.bones.map(b => b.name).join(', '));
