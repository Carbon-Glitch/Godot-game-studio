"""Explicit raster recipes -> versioned art bundle; no generation or visual scoring."""
from __future__ import annotations
import argparse, hashlib, json, math, pathlib, re, shutil, sys, tempfile

VERSION='1.0'
EXIT={'passed':0,'failed':1,'skipped':2,'unavailable':3}
def read(p):return json.loads(pathlib.Path(p).read_text(encoding='utf-8-sig'))
def write(p,d):pathlib.Path(p).write_text(json.dumps(d,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def need(c,m):
 if not c:raise ValueError(m)
def integers(v,n,positive=False):return isinstance(v,list) and len(v)==n and all(type(x)==int and x>=(1 if positive else 0) for x in v)
def inside(base,name):
 p=(base/name).resolve();need(p.is_relative_to(base.resolve()),f'Output path escapes bundle: {name}');return p
def file(base,name):
 p=pathlib.Path(name);return p.resolve() if p.is_absolute() else (base/p).resolve()

def build(manifest_path,out,ids=None):
 try:from PIL import Image, ImageDraw
 except ImportError as e:raise RuntimeError('Pillow is required') from e
 manifest_path=pathlib.Path(manifest_path).resolve();base=manifest_path.parent;manifest=read(manifest_path)
 out=pathlib.Path(out).resolve();need(not out.exists(),'Use a new output directory; source and prior builds are preserved')
 assets=manifest.get('assets',[]);need(assets,'No assets in manifest')
 all_ids=[a.get('id') for a in assets];need(len(set(all_ids))==len(all_ids),'Duplicate asset IDs')
 for ident in all_ids:need(isinstance(ident,str) and re.fullmatch(r'[a-z][a-z0-9_-]*',ident),f'Invalid asset ID: {ident}')
 selected=ids.split(',') if ids else all_ids;need(set(selected)<=set(all_ids),'Unknown selected asset')
 need(bool(selected),'No selected assets')
 out.parent.mkdir(parents=True,exist_ok=True)
 temp=pathlib.Path(tempfile.mkdtemp(prefix='.art-build-',dir=out.parent))
 index={'schema_version':1,'builder_version':VERSION,'builder_sha256':sha(__file__),'manifest_sha256':sha(manifest_path),'selected_ids':selected,'dependencies':{},'assets':[],'not_built':[i for i in all_ids if i not in selected],'reviews':'not_measured'}
 tiles=[]
 try:
  def dependency(name):
   p=file(base,name);need(p.is_file(),f'Missing dependency: {p}');index['dependencies'][str(name)]=sha(p);return p
  for name in manifest.get('references',[]):dependency(name)
  bindings_seen=set()
  for a in assets:
   if a['id'] not in selected:continue
   ident=a['id'];kind=a.get('kind');need(kind in ['sprite','texture','nine_patch'],f'{ident}: unsupported kind')
   size=a.get('size');need(integers(size,2,True),f'{ident}: size must be positive integers')
   anchor=a.get('anchor',[0,0]);need(integers(anchor,2) and anchor[0]<=size[0] and anchor[1]<=size[1],f'{ident}: invalid anchor')
   scale=a.get('scale',1);need(type(scale) in (float,int) and math.isfinite(scale) and scale>0,f'{ident}: invalid uniform scale')
   filter_name=a.get('filter','linear');need(filter_name in ['linear','nearest'],f'{ident}: unknown filter')
   frames=a.get('frames',[]);need(bool(frames),f'{ident}: no prepared frames')
   if kind!='sprite':need(len(frames)==1,f'{ident}: static asset must have one frame')
   for name in a.get('references',[]):dependency(name)
   if a.get('prompt_file'):dependency(a['prompt_file'])
   folder=temp/ident;folder.mkdir();output_frames=[];entries=[]
   for n,f in enumerate(frames):
    source=dependency(f['source'])
    with Image.open(source) as im:im.load();im=im.convert('RGBA')
    rect=f.get('rect',[0,0,*im.size]);need(integers(rect,4) and min(rect[2:])>0,f'{ident}: bad rectangle')
    x,y,w,h=rect;need(x+w<=im.width and y+h<=im.height,f'{ident}: slice outside source')
    crop=im.crop((x,y,x+w,y+h))
    if kind=='sprite':
     pivot=f.get('pivot');need(integers(pivot,2) and pivot[0]<=w and pivot[1]<=h,f'{ident}: explicit in-crop pivot required')
     scaled=(round(w*scale),round(h*scale));need(min(scaled)>0,f'{ident}: empty scaled frame')
     method=Image.Resampling.NEAREST if filter_name=='nearest' else Image.Resampling.LANCZOS
     crop=crop.resize(scaled,method)
     offset=(anchor[0]-round(pivot[0]*scale),anchor[1]-round(pivot[1]*scale))
     bbox=crop.getchannel('A').getbbox();need(bbox is not None,f'{ident}: empty frame')
     need(bbox[0]+offset[0]>=0 and bbox[1]+offset[1]>=0 and bbox[2]+offset[0]<=size[0] and bbox[3]+offset[1]<=size[1],f'{ident}: visible pixels clipped; enlarge canvas or correct pivot/scale')
     image=Image.new('RGBA',tuple(size));image.paste(crop,offset)
    else:
     # Static resizing is explicit; panels may scale differently on each axis only by recipe.
     image=crop.resize(tuple(size),Image.Resampling.NEAREST if filter_name=='nearest' else Image.Resampling.LANCZOS)
    alpha=image.getchannel('A');extrema=alpha.getextrema();need(extrema[1]>0,f'{ident}: fully empty')
    if a.get('require_transparency'):need(extrema[0]==0,f'{ident}: cutout requires fully transparent pixels, not only an alpha channel')
    png=f'{ident}/frame-{n:03}.png';image.save(temp/png);output_frames.append(image)
    duration=f.get('duration_ms',100);need(type(duration) in (int,float) and math.isfinite(duration) and duration>0,f'{ident}: invalid duration')
    entries.append({'file':png,'duration_ms':duration,'source':f['source'],'source_rect':rect,'pivot':f.get('pivot'),'alpha_bbox':list(alpha.getbbox()),'alpha_extrema':list(extrema)})
    tiles.append((ident,n,image,anchor))
   item={'id':ident,'kind':kind,'size':size,'anchor':anchor,'filter':filter_name,'frames':entries,'status':a.get('status','draft'),'consumers':a.get('consumers',[]),'generation':a.get('generation',{}),'review':'not_measured'}
   if kind=='sprite':
    animations=a.get('animations');need(isinstance(animations,dict) and animations,f'{ident}: animations required')
    for name,anim in animations.items():
     need(re.fullmatch(r'[a-z][a-z0-9_-]*',name),f'{ident}: invalid animation name')
     indices=anim.get('frames');need(isinstance(indices,list) and indices and all(type(i)==int and 0<=i<len(frames) for i in indices),f'{ident}: bad animation frame index')
     need(type(anim.get('loop'))==bool,f'{ident}: explicit animation loop required')
    columns=a.get('columns',min(8,len(frames)));need(type(columns)==int and columns>0,f'{ident}: invalid columns')
    pad=a.get('extrude',1);need(type(pad)==int and 0<=pad<=8,f'{ident}: extrusion must be 0..8')
    cellw,cellh=size[0]+2*pad,size[1]+2*pad;rows=math.ceil(len(frames)/columns)
    atlas=Image.new('RGBA',(columns*cellw,rows*cellh));regions=[]
    for n,image in enumerate(output_frames):
     ox=(n%columns)*cellw+pad;oy=(n//columns)*cellh+pad;atlas.paste(image,(ox,oy))
     if pad:
      atlas.paste(image.crop((0,0,size[0],1)).resize((size[0],pad)),(ox,oy-pad));atlas.paste(image.crop((0,size[1]-1,size[0],size[1])).resize((size[0],pad)),(ox,oy+size[1]))
      atlas.paste(image.crop((0,0,1,size[1])).resize((pad,size[1])),(ox-pad,oy));atlas.paste(image.crop((size[0]-1,0,size[0],size[1])).resize((pad,size[1])),(ox+size[0],oy))
      for cx,cy,dx,dy in [(0,0,-pad,-pad),(size[0]-1,0,size[0],-pad),(0,size[1]-1,-pad,size[1]),(size[0]-1,size[1]-1,size[0],size[1])]:atlas.paste(Image.new('RGBA',(pad,pad),image.getpixel((cx,cy))),(ox+dx,oy+dy))
     regions.append([ox,oy,*size])
    need(max(atlas.size)<=a.get('max_texture_size',4096),f'{ident}: atlas exceeds declared texture budget')
    atlas.save(folder/'sheet.png');item.update(sheet=f'{ident}/sheet.png',regions=regions,animations=animations,extrude=pad)
   if kind=='nine_patch':
    margins=a.get('margins');content=a.get('content_margins',margins)
    need(integers(margins,4) and integers(content,4),f'{ident}: margins must be [left,top,right,bottom]')
    need(margins[0]+margins[2]<size[0] and margins[1]+margins[3]<size[1],f'{ident}: empty nine-patch center')
    mode=a.get('axis_mode','stretch');need(mode in ['stretch','tile','tile_fit'],f'{ident}: bad axis mode')
    bindings=a.get('theme_bindings',[])
    need(isinstance(bindings,list) and all(isinstance(b,dict) and all(isinstance(b.get(k),str) and b[k] for k in ['type','item']) for b in bindings),f'{ident}: malformed theme binding')
    for b in bindings:
     key=(b['type'],b['item']);need(key not in bindings_seen,f'{ident}: duplicate theme binding {key}');bindings_seen.add(key)
     tint=b.get('modulate',[1,1,1,1]);need(isinstance(tint,list) and len(tint)==4 and all(type(v) in (int,float) and 0<=v<=1 for v in tint),f'{ident}: invalid RGBA modulate')
    item.update(margins=margins,content_margins=content,axis_mode=mode,theme_bindings=bindings)
   index['assets'].append(item)
  # Review surface only: alpha checker + target aspect; never a quality score.
  across=min(5,len(tiles));sheet=Image.new('RGB',(across*180,math.ceil(len(tiles)/across)*200),(30,34,40));draw=ImageDraw.Draw(sheet)
  for n,(ident,num,image,anchor) in enumerate(tiles):
   ox=(n%across)*180;oy=(n//across)*200
   for y in range(0,160,10):
    for x in range(0,160,10):draw.rectangle((ox+10+x,oy+10+y,ox+19+x,oy+19+y),fill=(70,73,78) if (x+y)//10%2 else (45,48,53))
   preview=image.copy();preview.thumbnail((160,160));sheet.paste(preview,(ox+10,oy+10),preview);draw.text((ox+10,oy+176),f'{ident[:18]} #{num}',fill='white')
  sheet.save(temp/'contact.png')
  gallery = '''<!doctype html><meta charset="utf-8"><title>Studio asset review</title>
<style>body{background:#20262d;color:#edf1f0;font:16px system-ui;margin:24px}main{display:flex;flex-wrap:wrap;gap:20px}article{padding:16px;background:#303942;max-width:600px}img{display:block;max-width:100%;background:repeating-conic-gradient(#687078 0 25%,#404950 0 50%) 0/16px 16px}button,select{margin:8px}small{display:block;max-width:500px} .patch{box-sizing:border-box;margin:12px 0;resize:both;overflow:auto;min-width:100px;min-height:80px}</style>
<h1>Asset review</h1><p>Derived from one manifest. Review at actual game scale; this page does not approve art.</p><button id="pause">Pause animations</button><main></main><script>
const data=__DATA__;let paused=false;document.querySelector('#pause').onclick=()=>{paused=!paused};
for(const a of data.assets){const el=document.createElement('article');document.querySelector('main').append(el);const h=document.createElement('h2');h.textContent=a.id;el.append(h);const note=document.createElement('small');note.textContent=`${a.kind} | ${a.size.join(' × ')} | ${a.status} | review: not measured`;el.append(note);
if(a.kind==='nine_patch'){for(const width of [180,360]){const p=document.createElement('div');p.className='patch';const [l,t,r,b]=a.margins;p.style.cssText=`width:${width}px;height:100px;border-style:solid;border-width:${t}px ${r}px ${b}px ${l}px;border-image-source:url('${a.frames[0].file}');border-image-slice:${t} ${r} ${b} ${l} fill;border-image-repeat:${a.axis_mode==='stretch'?'stretch':a.axis_mode==='tile'?'repeat':'round'}`;p.textContent='Engine text remains separate';el.append(p)}}
const img=document.createElement('img');img.width=a.size[0];img.height=a.size[1];img.style.imageRendering=a.filter==='nearest'?'pixelated':'auto';img.src=a.frames[0].file;el.append(img);
if(a.animations){const select=document.createElement('select');for(const key of Object.keys(a.animations)){const o=document.createElement('option');o.value=o.textContent=key;select.append(o)}el.append(select);let pos=0;select.onchange=()=>{pos=0};function tick(){const animation=a.animations[select.value];const n=animation.frames[pos];img.src=a.frames[n].file;if(!paused&&(animation.loop||pos<animation.frames.length-1))pos=(pos+1)%animation.frames.length;setTimeout(tick,a.frames[n].duration_ms)}tick()}}
</script>'''
  (temp/'gallery.html').write_text(gallery.replace('__DATA__',json.dumps({'assets':index['assets']},ensure_ascii=False).replace('<','\\u003c')),encoding='utf-8')
  index['outputs']={p.relative_to(temp).as_posix():sha(p) for p in temp.rglob('*') if p.is_file()}
  write(temp/'asset-index.json',index);shutil.move(str(temp),str(out))
  return {'status':'passed','bundle':str(out),'asset_count':len(index['assets']),'not_built':index['not_built'],'visual':'not_measured','scope':'explicit deterministic processing only'}
 finally:
  if temp.exists():shutil.rmtree(temp)

def verify(manifest_path,bundle):
 manifest_path=pathlib.Path(manifest_path).resolve();base=manifest_path.parent;bundle=pathlib.Path(bundle).resolve();index=read(bundle/'asset-index.json');problems=[]
 if sha(manifest_path)!=index['manifest_sha256']:problems.append('Manifest changed; rebuild needed')
 if sha(__file__)!=index['builder_sha256']:problems.append('Builder changed; rebuild or inspect compatibility')
 for name,digest in index['dependencies'].items():
  p=file(base,name)
  if not p.is_file() or sha(p)!=digest:problems.append('Dependency changed/missing: '+name)
 for name,digest in index['outputs'].items():
  p=inside(bundle,name)
  if not p.is_file() or sha(p)!=digest:problems.append('Output changed/missing: '+name)
 manifest=read(manifest_path);built={a['id'] for a in index['assets']}
 requirements=manifest.get('required_ids',[a['id'] for a in manifest['assets']])
 missing=sorted(set(requirements)-built)
 return {'status':'failed' if problems else 'passed','problems':problems,'required_not_built':missing,'all_required_built':not missing,'visual':'not_measured','scope':'freshness and file integrity; does not approve appearance or confirm consumers'}

def godot(manifest,bundle,project,target,binary):
 from studio import run_engine,engine_version
 valid=verify(manifest,bundle);need(valid['status']=='passed','Stale bundle: '+str(valid['problems']))
 project=pathlib.Path(project).resolve();need((project/'project.godot').is_file(),'Godot project not found')
 need(not pathlib.Path(target).is_absolute() and bool(target),'Use a relative target directory')
 dest=inside(project,target);need(not dest.exists(),'Godot target exists; use a new version directory')
 bundle=pathlib.Path(bundle).resolve();shutil.copytree(bundle,dest)
 helper=dest/'build_resources.gd';shutil.copy2(pathlib.Path(__file__).resolve().parent.parent/'assets/runtime/art_import.gd',helper)
 base='res://'+dest.relative_to(project).as_posix();report=dest/'godot-result.json'
 first=run_engine(binary,['--headless','--path',project,'--editor','--import','--quit'],90)
 runs=[first]
 if first['returncode']==0 and not first['errors']:
  runs.append(run_engine(binary,['--headless','--path',project,'--script',base+'/build_resources.gd','--','--bundle',base],60))
 data=read(report) if report.exists() else None
 status='passed' if data and data.get('status')=='passed' and all(r['returncode']==0 and not r['errors'] for r in runs) else 'failed'
 result={'status':status,'engine':engine_version(binary),'target':str(dest),'runs':runs,'resources':data,'scope':'import and generated resources; actual game wiring and visual review separate'}
 write(dest/'import-report.json',result);return result

def main():
 p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
 b=sub.add_parser('build');b.add_argument('--manifest',required=True);b.add_argument('--out',required=True);b.add_argument('--ids')
 v=sub.add_parser('verify');v.add_argument('--manifest',required=True);v.add_argument('--bundle',required=True)
 g=sub.add_parser('godot');g.add_argument('--manifest',required=True);g.add_argument('--bundle',required=True);g.add_argument('--project',required=True);g.add_argument('--target',required=True);g.add_argument('--godot',required=True)
 for c in [b,v,g]:c.add_argument('--report')
 a=p.parse_args()
 try:
  if a.command=='build':r=build(a.manifest,a.out,a.ids)
  elif a.command=='verify':r=verify(a.manifest,a.bundle)
  else:r=godot(a.manifest,a.bundle,a.project,a.target,a.godot)
 except (ValueError,TypeError,KeyError,OSError,RuntimeError) as e:r={'status':'unavailable' if isinstance(e,RuntimeError) else 'failed','reason':str(e)}
 if a.report:
  target=pathlib.Path(a.report);target.parent.mkdir(parents=True,exist_ok=True);write(target,r)
 if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
 print(json.dumps(r,ensure_ascii=False));return EXIT[r['status']]
if __name__=='__main__':sys.exit(main())
