"""Derive a blue Alarak storm using only existing library DDS assets."""
from pathlib import Path
import hashlib,json,struct,sys
ROOT=Path(__file__).resolve().parents[1]
BODY_BLUE=[90,190,255]
sys.path.insert(0,str(ROOT))
from app.m3file import M3File,SCHEMA
from tools.create_floral_sword import Record
from app.service import Service
from app.studio_export import export_model_bytes,plan_export

def main():
    source=ROOT/'reference-library/Assets/effects/protoss/alarak_malash_storm/alarak_malash_storm.m3'
    model=M3File(source);data=bytearray(model.data);changes=[]
    def edit(tag,index,**values):
        row=model.entries(tag)[index];record=Record(model,tag,index).set(**values)
        data[row['_offset']:row['_offset']+len(record.data)]=record.data
        changes.append(dict(tag=tag,index=index,fields=values))
    layers=model.entries('LAYR');materials=model.entries('MAT_')
    def layer_index(ref):return next(i for i,l in enumerate(layers) if l['_block']==ref['index'])
    # Red energy textures have no exact blue counterpart. Preserve their
    # spatial pattern by sampling red intensity and multiplying by a native
    # constant emissive layer. No recolored texture or viewer override.
    for mi in (0,4):
        mat=materials[mi]
        edit('LAYR',layer_index(mat['emissiveLayer']),colorChannelSetting=3)
        edit('LAYR',layer_index(mat['emissive2Layer']),imagePath=[0,0,0],flags=0x400,
             color=[*BODY_BLUE,255],colorChannelSetting=0,brightness=1.,brightMult=1.,midtoneOffset=0.)
        edit('MAT_',mi,emisBlendType=6,emisMode=0,emisMult=2.)
    # Lift only the vortex RGB layer; preserve its separate alpha mask so
    # greater brightness does not turn the transparent center opaque.
    edit('LAYR',layer_index(materials[3]['diffuseLayer']),brightMult=4.)
    # This particle alone draws the red vortex; multiply its grayscale
    # replacement by blue while retaining every original alpha and anim ID.
    p=model.entries('PAR_')[1]
    # The central vortex expands through particle lifetime size, not UV scroll.
    # Swap its small/large limits and keep the long first segment contracting.
    vortex_sizes={}
    for name in ('particleSizes1','particleSizes2'):
        ref=p[name]
        assert not ref['header']['animFlags']&6,'Animated size limits need key edits'
        old=ref['initValue'];values=[old['y'],old['x'],old['x']]
        field=next(f for f in SCHEMA.layout('PAR_',p['_version'])[0] if f['name']==name)
        tag,version=SCHEMA.split_type(field['type'])
        sub=next(f for f in SCHEMA.layout(tag,version)[0] if f['name']=='initValue')
        M3File._pack_value(data,p['_offset']+field['offset']+sub['offset'],sub['type'],values)
        vortex_sizes[name]=values
    for field in SCHEMA.layout('PAR_',p['_version'])[0]:
        if field['name'] not in ('initialColor1','middleColor1','finalColor1','initialColor2','middleColor2','finalColor2'):continue
        tag,version=SCHEMA.split_type(field['type'])
        for sub in SCHEMA.layout(tag,version)[0]:
            if sub['name'] not in ('initValue','nullValue'):continue
            c=p[field['name']][sub['name']];v=max(c['red'],c['green'],c['blue'])
            M3File._pack_value(data,p['_offset']+field['offset']+sub['offset'],sub['type'],[*[round(v*k/255) for k in BODY_BLUE],c['alpha']])
        assert not p[field['name']]['header']['animFlags']&6,'Animated vortex colors need key edits'
    # Native point lights illuminate the ground near the lightning endpoints.
    # The preview does not render LITE, so validate these independently of pixels.
    light_changes=[]
    for i,light in enumerate(model.entries('LITE')):
        color=light['lightColor']
        assert not color['header']['animFlags']&6,'Animated light colors need key edits'
        field=next(f for f in SCHEMA.layout('LITE',light['_version'])[0] if f['name']=='lightColor')
        tag,version=SCHEMA.split_type(field['type'])
        sub=next(f for f in SCHEMA.layout(tag,version)[0] if f['name']=='initValue')
        rgb=[v/255 for v in BODY_BLUE]
        M3File._pack_value(data,light['_offset']+field['offset']+sub['offset'],sub['type'],rgb)
        light_changes.append(dict(index=i,boneIndex=light['boneIndex'],oldColor=color['initValue'],color=rgb))
    replacements={'vortexwarp1e_red.dds':'vortexwarp1e_alpha.dds','glow_red3-b.dds':'glow_blue3.dds',
                  'energywave1_red6.dds':'energywave1_blue6.dds','lightning_10b_swarm_red.dds':'lightning_10b_swarm.dds'}
    dest=ROOT/'creations/Assets/effects/blue_malash_storm';dest.mkdir(parents=True,exist_ok=True)
    out=dest/'blue_malash_storm.m3'
    # export_model_bytes only rewrites texture strings, retaining all blocks.
    model.data=bytes(data)
    names={t:replacements.get(t.replace('\\','/').split('/')[-1].lower(),t.replace('\\','/').split('/')[-1]) for t in model.inspect()['textures']}
    out.write_bytes(export_model_bytes(model,names))
    actual=M3File(out);report=actual.inspect()
    assert len(report['particles'])==3 and len(report['ribbons'])==6
    assert report['sequences']==M3File(source).inspect()['sequences']
    service=Service(ROOT/'output/blue-storm-authoring');resolved=service.inspect(out)
    assert not resolved['missingTextures'],resolved['missingTextures']
    assert all(Path(p).resolve().is_relative_to(service.library.root.resolve()) for p in resolved['texturePaths'].values())
    plan=plan_export(service,out,ROOT/'output/blue-storm-export/Assets')
    assert len(plan['files'])==1,'All DDS must remain library references'
    meta=dict(name='蓝黑白的球星能量波逸散罩子',source=str(source.relative_to(ROOT)),sourceSha256=hashlib.sha256(source.read_bytes()).hexdigest(),
              modelSha256=hashlib.sha256(out.read_bytes()).hexdigest(),textureReplacements=replacements,materialEdits=changes,
              revision=4,bodyBlue=BODY_BLUE,bodyEmissiveMultiplier=2.,vortexRGBBrightness=4.,
              vortexMotion=dict(particleIndex=1,direction='inward',sizes=vortex_sizes),
              lightEdits=light_changes,previewRendersNativeLights=False,
              particles=3,ribbons=6,sequences=report['sequences'],libraryTextures=report['textures'],newDDS=0,officialParityVerified=False)
    (dest/'creation.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    catalog_path=ROOT/'creations/catalog.json';catalog=json.loads(catalog_path.read_text(encoding='utf-8'))
    item=dict(name=meta['name'],description='源于 Alarak Malash Storm；红色改为蓝色，保留白色外环、黑色层次与原动画；仅引用素材库 DDS',
              path=out.relative_to(ROOT/'creations').as_posix(),thumbnail=(dest/'preview.png').relative_to(ROOT/'creations').as_posix(),
              sequence=1,time=2.,duration=10,ground=True,camera=dict(yaw=.8,pitch=1.0,distance=15,target=[0,0,.3]))
    catalog['items']=[x for x in catalog['items'] if x['path']!=item['path']]+[item]
    catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(model=str(out),newDDS=0,libraryTextures=len(report['textures']),sha256=meta['modelSha256']),ensure_ascii=False))

if __name__=='__main__':main()
