"""Author an actual M3: tapered meshes, curved filaments and world-space petals.

No viewer-specific model behavior. All animation and materials are in the M3.
Unknown record bytes come from shipped, version-matched SC2 records; references
and animation channels are rebuilt so no donor effects or tracks remain live.
"""
from pathlib import Path
import copy, hashlib, json, math, shutil, struct, sys

ROOT = Path(__file__).resolve().parents[1]
BIRTH_MS = 120
SPIRAL_PERIOD_MS = 400
STAND_MS = 2000  # Five complete turns: seamless loop at 2.5 revolutions/second.
# Authoring curves use +X; bake a -90 degree Z rotation into the M3.
def sc2_forward(pos):
    x,y,z=pos
    return [y,-x,z]
sys.path.insert(0, str(ROOT))
from app.m3file import M3File, SCHEMA


class Record:
    def __init__(self, model, tag, index=0):
        obj = model.entries(tag)[index]
        self.tag, self.version = tag, obj['_version']
        self.fields, size = SCHEMA.layout(tag, self.version)
        self.data = bytearray(model.data[obj['_offset']:obj['_offset'] + size])

    def clone(self):
        return copy.deepcopy(self)

    def set(self, **values):
        for key, value in values.items():
            f = next(f for f in self.fields if f['name'] == key)
            if 'AnimationReference' in f.get('type', ''):
                tag, ver = SCHEMA.split_type(f['type'])
                struct.pack_into('<HHI', self.data, f['offset'], 0, 0, 0xffffffff)
                for sub in SCHEMA.layout(tag, ver)[0]:
                    if sub['name'] in ('initValue', 'nullValue'):
                        M3File._pack_value(self.data, f['offset'] + sub['offset'], sub['type'], value)
            else:
                M3File._pack_value(self.data, f['offset'], f['type'], value)
        return self

    def clean(self):
        for f in self.fields:
            if f.get('type') == 'Reference': self.set(**{f['name']: [0, 0, 0]})
            if 'AnimationReference' in f.get('type', ''):
                struct.pack_into('<HHI', self.data, f['offset'], 0, 0, 0xffffffff)
        return self

    def animate(self, name, aid):
        f = next(f for f in self.fields if f['name'] == name)
        struct.pack_into('<HHI', self.data, f['offset'], 1, 6, aid)
        return self


class Writer:
    def __init__(self): self.blocks = [('MD34', 11, 1, bytes(24))]
    def raw(self, tag, version, count, data):
        index = len(self.blocks)
        self.blocks.append((tag, version, count, data))
        return [count, index, 0]
    def records(self, rows):
        return self.raw(rows[0].tag, rows[0].version, len(rows), rows)
    def string(self, text):
        data = text.encode('utf-8') + b'\0'
        return self.raw('CHAR', 0, len(data), data)
    def numbers(self, tag, fmt, values):
        return self.raw(tag, 0, len(values), struct.pack('<' + fmt * len(values), *values))
    def save(self, path):
        data, table = bytearray(), []
        for tag, ver, count, payload in self.blocks:
            data.extend(bytes((-len(data)) % 16))
            table.append((tag[::-1].encode(), len(data), count, ver))
            data.extend(b''.join(r.data for r in payload) if isinstance(payload, list) else payload)
        data.extend(bytes((-len(data)) % 16))
        index = len(data)
        for row in table: data.extend(struct.pack('<4sIII', *row))
        struct.pack_into('<4sIIIII', data, 0, b'43DM', index, len(table), 1, 1, 0)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)


def main():
    sakura = M3File(ROOT / 'creations/Assets/effects/sakura_fall/sakura_fall.m3')
    donor = M3File(ROOT / 'reference-library/Assets/effects/protoss/arbiter_purifier_coop_missile/arbiter_purifier_coop_missile.m3')
    w = Writer()
    model = Record(donor, 'MODL').clean()
    w.records([model])  # MD34.model always points at block 1.
    bounds = [[-2, -3, -3], [2, 6, 2], 7.5]
    model.set(modelName=w.string('Floral Sword Flight'), boundings=bounds,
              numberOfBonesToCheckForSkin=2, vFlags=0x1820261)
    # Channel IDs are unique and sequence-bound, including each emission rate.
    channels = {}
    def channel(record, field, kind, keys):
        aid = 0x61000000 + len(channels)
        record.animate(field, aid)
        channels[aid] = (kind, keys)
        return aid
    fade = [([0, BIRTH_MS], [1, 1]), ([0, STAND_MS], [1, 1]), ([0, 120, 600], [1, 0, 0])]
    bone = Record(sakura, 'BONE').clean().set(name=w.string('Root'), flags=0x2800,
        parent=-1, location=[0, 0, 0], rotation=[0, 0, 0, 1], scale=[1, 1, 1], ar1=1)
    bones = [bone]
    spin=bone.clone().set(name=w.string('Spiral rotation'),parent=0,flags=0x2a07)
    bones.append(spin)
    def rotation_keys(end,phase_ms=0):
        frames=list(range(0,end,25))+[end]
        return frames,[[0,math.sin(math.pi*(t+phase_ms)/SPIRAL_PERIOD_MS),0,math.cos(math.pi*(t+phase_ms)/SPIRAL_PERIOD_MS)] for t in frames]
    # Intermediate quaternions preserve a complete revolution; identity ->
    # identity alone would interpolate to no motion in the native engine.
    channel(spin,'rotation','quat',[rotation_keys(BIRTH_MS,-BIRTH_MS),rotation_keys(STAND_MS),rotation_keys(600)])
    def emitter_bone(name, pos):
        bones.append(bone.clone().set(name=w.string(name), flags=0, parent=0,
            location=sc2_forward(pos),rotation=[0,0,-math.sqrt(.5),math.sqrt(.5)]))
        return len(bones)-1
    mat_proto = Record(sakura, 'MAT_').clean()
    layer_proto = Record(sakura, 'LAYR').clean()
    materials = []
    def material(name, texture, additive=False, particle=False, animated=False, flow=False, wave=False):
        mat = mat_proto.clone().set(name=w.string(name), flags=0x800000bb,
            additionalFlags=12, blendMode=2 if additive else 1, emisMult=1., specMult=0.)
        # Native MAT initialization unconditionally dereferences alphaMask and
        # specular layers, including inactive ones (97579 crash RVA 1c17851).
        # Preserve separate empty records; sharing one would alias channel edits.
        for field in mat.fields:
            slot=field['name']
            ref=sakura.entries('MAT_')[0].get(slot,{})
            if field.get('type')=='Reference' and isinstance(ref,dict) and ref.get('entries') and slot!='name':
                li=next(i for i,l in enumerate(sakura.entries('LAYR')) if l['_block']==ref['index'])
                empty=Record(sakura,'LAYR',li).clean().set(flags=0)
                mat.set(**{slot:w.records([empty])})
        layer = layer_proto.clone().set(imagePath=w.string('Assets/Textures/'+texture) if texture else [0,0,0],
            flags=0x40 | (8 if flow else 0) | (0 if texture else 0x400), color=[255,255,255,255],uvSource=6 if particle else 0,
            colorChannelSetting=0, brightness=1., brightMult=1., midtoneOffset=0.,
            noiseAmp=0., noiseFreq=0., uvOffset=[0, 0], uvAngle=[0, 0, 0], uvTiling=[1, 1])
        if animated: channel(layer, 'brightMult', 'float', fade)
        if flow:
            def flow_keys(end, phase=0):
                frames=list(range(0,end,50))+[end]
                return frames,[[0,(t+phase)/500 + (.08*math.sin(4*math.pi*(t+phase)/1000) if wave else 0)] for t in frames]
            channel(layer, 'uvOffset', 'vec2', [flow_keys(BIRTH_MS,-BIRTH_MS),flow_keys(STAND_MS),flow_keys(600)])
        mat.set(diffuseLayer=w.records([layer]))
        if not additive:
            mask=layer.clone().set(colorChannelSetting=2, flags=0, brightMult=1.)
            mat.set(alphaMaskLayer=w.records([mask]))
        materials.append(mat)
        return len(materials)-1
    core_mat=material('Cyan white core','cleanbeam.dds',True,animated=True)
    silk_mat=material('Flowing mint filaments','storm_energytrail01.dds',True,animated=True,flow=True)
    flower_mat=material('Six petal flowers','FloralSword_Flower_6Petal.dds',particle=True)
    petal_mat=material('Pink petal atlas','Sakura_Petals_3x3.dds',particle=True)
    trail_mat=material('Faint movement remnant','storm_energytrail01.dds',True)
    blade_mat=material('Faceted cyan blade','cleanbeam.dds',True,animated=True)
    energy_mat=material('Blade energy waves','storm_energytrail01.dds',True,animated=True,flow=True,wave=True)

    # Curves use +X internally; serialization rotates the leading edge to -Y.
    # All three axes
    # have actual geometry; camera billboarding is limited to flowers/petals.
    vertices, faces, regions, batches = [], [], [], []
    def mesh(points, indices, mat, bone_index=0):
        first, face_start = len(vertices), len(faces)
        vertices.extend((*p,bone_index) for p in points); faces.extend(indices)
        reg=Record(donor,'REGN').set(firstVertexIndex=first, numberOfVertices=len(points),
            firstFaceVertexIndexIndex=face_start, numberOfFaceVertexIndices=len(indices),
            numberOfBones=1, firstBoneLookupIndex=0, numberOfBoneLookupIndices=1,
            numberOfBoneWeightPairsPerVertex=1, rootBoneIndex=bone_index, uvwMult=1., uvwOffset=0.)
        regions.append(reg)
        batches.append(Record(donor,'BAT_').set(regionIndex=len(regions)-1,materialReferenceIndex=mat))
    def strip(curve, width, angle, color, mat, length_uv=1., samples=48,bone_index=0):
        points, indices = [], []
        for i in range(samples+1):
            t=i/samples; x,y,z=curve(t); half=width(t)/2
            for side in (-1,1):
                alpha=max(0,min(255,round(color[3]*min(1,t*7,(1-t)*14))))
                points.append(((x,y+math.cos(angle)*half*side,z+math.sin(angle)*half*side),
                    ((side+1)/2,t*length_uv),(*color[:3],alpha)))
            if i<samples:
                j=i*2; indices.extend([j,j+1,j+2,j+1,j+3,j+2])
        mesh(points,indices,mat,bone_index)
    # A flat diamond-shaped shell crossed by a much thinner vertical shell.
    shape=lambda t: max(0,math.sin(math.pi*t))**.7
    line=lambda t:(-3.2+5*t,0,0)
    for angle,scale,alpha in [(0,1,72),(math.pi/2,.40,48)]:
        strip(line,lambda t,s=scale:.7*shape(t)*s,angle,(85,226,210,alpha),core_mat)
    for angle in (0, math.pi/2):
        strip(line,lambda t:.105*shape(t),angle,(215,255,249,235),core_mat)
    # A pointed, closed diamond cross-section. The shoulder is near the front,
    # then converges to a single tip. Vertex alpha fades the rear into the shaft.
    rings=[(-1.25,.045,.025,0),(-.65,.13,.075,28),(.1,.32,.21,90),
           (.58,.29,.19,105),(1.25,.125,.095,115),(1.8,0,0,120)]
    # Separate vertices per facet keep a visible ridge instead of averaging
    # the four faces into one glowing shell. A textured overlay follows the
    # same closed geometry, so UV energy is visible from oblique/side views.
    facet_colors=[(185,255,249),(62,170,174),(46,137,159),(112,214,232)]
    for energy in (False,True):
        points=[];indices=[]
        for k in range(4):
            base=len(points)
            for x,width,depth,alpha in rings:
                cross=[(width,0),(0,depth),(-width,0),(0,-depth)]
                for side,edge in enumerate((k,(k+1)%4)):
                    y,z=cross[edge]
                    uv=(side,(x+1.25)/3.05) if energy else (.5,.5)
                    color=(120,242,235,min(72,round(alpha*.6))) if energy else (*facet_colors[k],alpha)
                    points.append(((x,y*(1.005 if energy else 1),z*(1.005 if energy else 1)),uv,color))
            for i in range(len(rings)-1):
                a=base+i*2;indices.extend([a,a+1,a+2,a+1,a+3,a+2])
        mesh(points,indices,energy_mat if energy else blade_mat)
    # Sweep two blade edges into the tip; these stay fixed while the outer
    # filaments orbit, keeping the leading silhouette clear during rotation.
    for side in (-1,1):
        strip(lambda t,s=side:(-.75+2.55*t,s*.34*math.sin(math.pi*t)**.85,.01),
            lambda t:.055*shape(t),0,(190,255,249,225),core_mat)
    for phase in (0,2*math.pi/3,4*math.pi/3):
        def curve(t,p=phase):
            a=math.sin(math.pi*t)**.7*.32
            return (-3.5+5.15*t,a*math.sin(t*math.pi*2+p),a*.65*math.cos(t*math.pi*2+p))
        strip(curve,lambda t:.105*shape(t),0,(130,245,224,205),silk_mat,bone_index=1)
        strip(curve,lambda t:.055*shape(t),math.pi/2,(130,245,224,140),silk_mat,bone_index=1)
    packed=bytearray()
    for (x,y,z),(u,v),(r,g,b,a),bone_index in vertices:
        x,y,z=sc2_forward((x,y,z))
        packed.extend(struct.pack('<3f4B4B4B4B2h4B',x,y,z,255,0,0,0,bone_index,0,0,0,
            127,128,255,255,b,g,r,a,round(u*32767),round(v*32767),127,0,127,255))
    for region in regions:region.set(numberOfBones=2,numberOfBoneLookupIndices=2)
    model.set(vertices=w.raw('U8__',0,len(packed),packed),boneLookup=w.numbers('U16_','H',[0,1]))
    msec=Record(donor,'MSEC').clean().set(bounding=bounds)
    division=Record(donor,'DIV_').clean().set(faces=w.numbers('U16_','H',faces),
        regions=w.records(regions),objects=w.records(batches),msec=w.records([msec]))
    model.set(divisions=w.records([division]))

    particles=[]
    def particle(name,pos,mat,rate,flower=False):
        p=Record(sakura,'PAR_').clean().set(boneIndex=emitter_bone(name,pos),
            materialReferenceIndex=mat,additionalFlags=11, flags=0x200001,
            maxParticles=128 if flower else 640,indexPlusHighestIndex=len(particles)+1,
            emissionRate=rate,partEmit=0,emissionAreaType=1,
            emissionAreaSize=[1.2,.48,.352] if not flower else [1.04,.288,.224],
            emissionAreaRadius=0.,emissionType=0,
            emissionAngleX=0.,emissionAngleY=-90.,emissionSpreadX=.18,emissionSpreadY=.18,
            emissionSpeed1=.15 if flower else .3,emissionSpeed2=.25 if flower else .55,
            lifespan1=.5 if flower else 5.,lifespan2=.65 if flower else 6.,
            drag=2.8 if flower else 1.2,zAcceleration=-.12 if flower else -.65,mass=1.,mass2=1.,
            particleSizes1=[.35,.65,.48] if flower else [.224,.352,.208],
            particleSizes2=[.42,.78,.55] if flower else [.32,.48,.272],
            rotationValues1=[-.4,.1,.35],rotationValues2=[2.,2.3,2.8],
            initialColor1=[255,255,255,0],middleColor1=[255,255,255,240],finalColor1=[255,255,255,0],
            alphaAnimationMiddle=.12,alphaHoldTime=.05,sizeAnimationMiddle=.13,
            numberOfRows=1 if flower else 3,numberOfColumns=1 if flower else 3,
            rowHeight=1. if flower else 1/3,columnWidth=1. if flower else 1/3,
            phase1EndImageIndex=0 if flower else 8,phase2StartImageIndex=0 if flower else 8,
            phase2EndImageIndex=0 if flower else 8)
        if not flower:
            # Keep petals visible during descent: short appearance, long hold,
            # then fade only over the last 12% of their lifetime.
            p.set(colorSmoothingType=3,alphaAnimationMiddle=.46,alphaHoldTime=.42)
        if flower:
            # Birth flowers are larger when spawned; existing world-space
            # particles retain these sampled sizes when Stand begins.
            for field,normal in [('particleSizes1',[.35,.65,.48]),('particleSizes2',[.42,.78,.55])]:
                large=[v*1.6 for v in normal]
                channel(p,field,'vec3',[([0,BIRTH_MS],[large,large]),
                    ([0,STAND_MS],[normal,normal]),([0,600],[normal,normal])])
        birth_rate=([0,40,80,BIRTH_MS],[24,24,7.2,7.2]) if flower else ([0,BIRTH_MS],[rate,rate])
        channel(p,'emissionRate','float',[birth_rate,([0,STAND_MS],[rate,rate]),([0,600],[0,0])])
        particles.append(p)
    particle('Flowers A',[-.75,.2,.08],flower_mat,9.,True)
    particle('Flowers B',[-2.1,-.22,.12],flower_mat,9.,True)
    particle('Loose pink petals',[1.25,0,.05],petal_mat,45.)
    rib=Record(donor,'RIB_').clean().set(boneIndex=emitter_bone('World trail',[-3.,0,0]),
        materialReferenceIndex=trail_mat,additionalFlags=8,ribbonType=0,
        speed=0.,lifespan=.3,size=[.35,.15,0],sizeMiddleTime=.4,alphaMiddleTime=.3,
        baseColoring=[116,235,211,70],centerColoring=[116,235,211,35],tipColoring=[116,235,211,0],
        active=1,flags=0xc080,indexPlusHighestIndex=1)
    # Native examples (MothershipCoreMissile) use SDFG/FLAG for active, not SDU3.
    channel(rib,'active','flag',[([0,BIRTH_MS],[0,0]),([0,STAND_MS],[1,1]),([0,600],[0,0])])
    # Keep the leading tip y=-1.8 fixed: y' = scale*y - 1.8*(1-scale).
    # Animate the root only after cloning child bones so its channels are not
    # accidentally inherited by every emitter and applied multiple times.
    bone.set(flags=0x2a00)
    birth_frames=[0,40,80,BIRTH_MS]
    scales=[[.25,.035,.25],[.7,.35,.7],[.96,.78,.96],[1,1,1]]
    channel(bone,'scale','vec3',[(birth_frames,scales),([0,STAND_MS],[[1,1,1]]*2),([0,600],[[1,1,1]]*2)])
    channel(bone,'location','vec3',[(birth_frames,[[0,-1.8*(1-s[1]),0] for s in scales]),
        ([0,STAND_MS],[[0,0,0]]*2),([0,600],[[0,0,0]]*2)])
    model.set(particles=w.records(particles),ribbons=w.records([rib]),bones=w.records(bones),
        standardMaterials=w.records(materials),materialReferences=w.records([
            Record(donor,'MATM').set(materialType=1,materialIndex=i) for i in range(len(materials))]))
    inverse=[]
    for i,b in enumerate(bones):
        decoded=SCHEMA.decode(b.data,'BONE',1,0)['location']['initValue']
        x,y,z=(decoded[k] for k in ('x','y','z'))
        matrix=([[1,0,0,0],[0,1,0,0],[0,0,1,0],[-x,-y,-z,1]] if i<2 else
                [[0,1,0,0],[-1,0,0,0],[0,0,1,0],[y,-x,-z,1]])
        inverse.append(Record(donor,'IREF').set(matrix=matrix))
    model.set(absoluteInverseBoneRestPositions=w.records(inverse))

    seqs,stcs,stgs,stss=[],[],[],[]
    track_kinds={'float':('SDR3','sdr3',5,'REAL','f'),'vec2':('SD2V','sd2v',1,'VEC2','2f'),
                 'flag':('SDFG','sdfg',11,'FLAG','I'),'quat':('SD4Q','sd4q',3,'QUAT','4f'),
                 'vec3':('SD3V','sd3v',2,'VEC3','3f')}
    for si,(name,end) in enumerate([('Birth',BIRTH_MS),('Stand',STAND_MS),('Death',600)]):
        seq=Record(sakura,'SEQS',si).clean().set(name=w.string(name),animStartInMS=0,animEndInMS=end,
            flags=0 if name=='Stand' else 1,boundingSphere=bounds)
        stc=Record(sakura,'STC_').clean().set(name=w.string(name+'_full'),stsIndex=si,stsIndexCopy=si)
        event=Record(sakura,'EVNT').clean().set(name=w.string('Evt_SeqEnd'))
        endtrack=Record(sakura,'SDEV').clean().set(frames=w.numbers('I32_','i',[end]),
            flags=1,fend=end,keys=w.records([event]))
        stc.set(sdev=w.records([endtrack]))
        ids,refs,tracks=[104820057],[0],{}
        for aid,(kind,keys) in channels.items():
            frames,values=keys[si];tag,slot,code,keytag,fmt=track_kinds[kind]
            rows=tracks.setdefault(slot,[])
            # The SD* record layout is the same 32-byte frames/flags/end/keys tuple.
            tr=Record(sakura,'SDR3').clean();tr.tag=tag
            payload=b''.join(struct.pack('<'+fmt,*(v if isinstance(v,list) else [v])) for v in values)
            tr.set(frames=w.numbers('I32_','i',frames),flags=1 if name=='Stand' else 0,
                fend=end,keys=w.raw(keytag,0,len(values),payload))
            ids.append(aid);refs.append((code<<16)|len(rows));rows.append(tr)
        for slot,rows in tracks.items(): stc.set(**{slot:w.records(rows)})
        idref=w.numbers('U32_','I',ids)
        stc.set(animIds=idref,animRefs=w.numbers('U32_','I',refs))
        stss.append(Record(sakura,'STS_').clean().set(animIds=idref))
        stgs.append(Record(sakura,'STG_').clean().set(name=w.string(name),stcIndices=w.numbers('U32_','I',[si])))
        seqs.append(seq);stcs.append(stc)
    model.set(sequences=w.records(seqs),sequenceTransformationCollections=w.records(stcs),
        sequenceTransformationGroups=w.records(stgs),sts=w.records(stss))
    dest=ROOT/'creations/Assets/effects/floral_sword_flight'
    out=dest/'floral_sword_flight.m3';w.save(out)
    shutil.copyfile(ROOT/'designs/floral_sword_flight/assets/FloralSword_Flower_6Petal.dds',
                    ROOT/'creations/Assets/Textures/FloralSword_Flower_6Petal.dds')
    check=M3File(out);report=check.inspect()
    assert len(report['particles'])==3 and len(check.entries('REGN'))==14
    assert len(report['textures'])==4
    meta=dict(name='花系剑气 · 飞行',axis='-Y',length=5.,vertices=len(vertices),triangles=len(faces)//3,
        meshBatches=len(regions),particles=3,ribbons=1,sequences=['Birth','Stand','Death'],spiralPeriod=.4,revision=11,
        spiralStrands=3,spiralDegreesPerSecond=-900.,spiralAxis=[0,-1,0],bladeEnergyUV=dict(cyclesPerSecond=2.,speedWaveAmplitude=.08),
        petalEmitter=dict(position=[0,-1.25,.05],rate=45.,areaSize=[1.2,.48,.352],simulationSpace='world'),
        petalDescent=dict(lifetime=[5.,6.],speed=[.3,.55],drag=1.2,zAcceleration=-.65,fadeStartFraction=.88,maxParticles=640),
        petalSizeMultiplier=1.6,
        flowerEmitters=dict(rateEach=9.,totalRate=18.,areaSize=[1.04,.288,.224],simulationSpace='world'),
        birth=dict(durationMS=BIRTH_MS,mode='tip-anchored scale expansion',tip=[0,-1.8,0],globalFade=False,
            flowers=dict(sizeMultiplier=1.6,rateFrames=[0,40,80,BIRTH_MS],ratesEach=[24,24,7.2,7.2]),
            petals=dict(rate=45.,emitter='Same head emitter as Stand')),
        authoredMotion='Model has no baked flight translation. Move the actor along -Y; particles and ribbon remain in world space.',
        officialValidation='Pending official editor playback; not claimed as engine-verified.',
        sourceTemplates={str(x.path.relative_to(ROOT)):hashlib.sha256(x.data).hexdigest() for x in (sakura,donor)})
    validation=dest/'official-validation.json'
    if validation.exists():
        prior=json.loads(validation.read_text(encoding='utf-8'))
        if prior.get('modelSha256')==hashlib.sha256(check.data).hexdigest() and prior.get('standVisible'):
            meta['officialValidation']='B97579 Stand visible; user confirmed no crash. See official-validation.json. Official movement/Birth/Death and game runtime remain unverified.'
    (dest/'creation.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
    catalog_path=ROOT/'creations/catalog.json';catalog=json.loads(catalog_path.read_text(encoding='utf-8'))
    item=dict(name=meta['name'],description='立体刃面与流动能量、反向旋转三股光丝、头部樱花；XY 跟随鼠标可观察残留',
        path='Assets/effects/floral_sword_flight/floral_sword_flight.m3',
        thumbnail='Assets/effects/floral_sword_flight/preview.png',sequence=1,time=.5,duration=6,ground=False,
        camera=dict(yaw=-1.35-math.pi/2,pitch=.55,distance=9,target=[0,.85,0]))
    catalog['items']=[r for r in catalog['items'] if r['path']!=item['path']]+[item]
    catalog_path.write_text(json.dumps(catalog,ensure_ascii=False,indent=2),encoding='utf-8')
    print(json.dumps(dict(model=str(out),**meta),ensure_ascii=False))


if __name__=='__main__': main()
