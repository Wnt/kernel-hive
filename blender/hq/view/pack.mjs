// node pack.mjs in.glb out.glb [--trim | --plain]: WebP pictures, packed meshes; positions stay float so that node transforms do not change.
// --plain unpacks: no pictures, no compression, for check_motion.py. Texture coordinates that no material reads are left out. --trim does only that, to a file that is packed already.
import {Logger,NodeIO} from '@gltf-transform/core';import {ALL_EXTENSIONS,EXTMeshoptCompression} from '@gltf-transform/extensions';
import {prune,quantize,reorder,textureCompress,weld} from '@gltf-transform/functions';import {MeshoptDecoder,MeshoptEncoder} from 'meshoptimizer';import sharp from 'sharp';
await MeshoptDecoder.ready;await MeshoptEncoder.ready;
const io=new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({'meshopt.decoder':MeshoptDecoder,'meshopt.encoder':MeshoptEncoder});
const d=(await io.read(process.argv[2])).setLogger(new Logger(Logger.Verbosity.ERROR));
if(process.argv[4]==='--plain'){for(const t of d.getRoot().listTextures())t.dispose();for(const x of d.getRoot().listExtensionsUsed())x.dispose();await io.write(process.argv[3],d);process.exit()}
// a screen's or a paper's own coordinates look unused, but the live picture and the printouts need them: they wait under another name
const screens=d.getRoot().listNodes().filter(n=>n.getMesh()&&/^(screen|paper$)/.test(n.getName())).flatMap(n=>n.getMesh().listPrimitives());
const rename=(a,b)=>{for(const p of screens){const uv=p.getAttribute(a);if(uv)p.setAttribute(a,null).setAttribute(b,uv)}};
rename('TEXCOORD_0','_SCREEN');await d.transform(prune({propertyTypes:['Accessor'],keepAttributes:false,keepExtras:true}));rename('_SCREEN','TEXCOORD_0');
if(process.argv[4]!=='--trim'){
await d.transform(weld(),textureCompress({encoder:sharp,targetFormat:'webp',quality:85}),reorder({encoder:MeshoptEncoder}),quantize({pattern:/^(NORMAL|TEXCOORD_\d)$/,quantizeNormal:10,quantizeTexcoord:14}));
d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({method:EXTMeshoptCompression.EncoderMethod.QUANTIZE});}
await io.write(process.argv[3],d);
