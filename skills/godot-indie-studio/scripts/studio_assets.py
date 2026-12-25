"""Measure sprite files and make a labeled contact sheet; never scores artistic quality."""
from __future__ import annotations
import math, pathlib
from studio import digest, read_json, result, write_json

def audit_assets(manifest_path,report_path):
 try:
  from PIL import Image, ImageDraw
 except ImportError as exc: raise RuntimeError('Pillow unavailable; asset inspection was not performed.') from exc
 manifest_file=pathlib.Path(manifest_path).resolve(); manifest=read_json(manifest_file)
 rows=manifest.get('assets',[]); problems=[]; measured=[]; tiles=[]; ids=set()
 if not rows: problems.append('Manifest has no assets')
 for item in rows:
  ident=str(item.get('id',''))
  local=[]
  if not ident or ident in ids: local.append('Asset ID missing or duplicated')
  ids.add(ident)
  path=pathlib.Path(item.get('file',''))
  if not path.is_absolute(): path=manifest_file.parent/path
  path=path.resolve()
  entry={'id':ident,'file':str(path),'problems':local,'art_quality':'not_measured'}
  if not path.is_file():
   local.append('File missing'); measured.append(entry); problems.extend(f'{ident}: {p}' for p in local); continue
  try:
   with Image.open(path) as source:
    source.load(); actual_size=list(source.size); has_alpha='A' in source.getbands() or 'transparency' in source.info
    image=source.convert('RGBA')
   width,height=map(int,item.get('frame_size',actual_size))
   columns=int(item.get('columns',1)); count=int(item.get('frames',1))
   rows_count=int(item.get('rows',math.ceil(count/max(columns,1))))
   margin=int(item.get('margin',0)); gutter=int(item.get('gutter',0))
   if min(width,height,columns,count,rows_count)<1 or min(margin,gutter)<0: raise ValueError('Invalid dimensions or frame count')
   expected=[2*margin+columns*width+(columns-1)*gutter,2*margin+rows_count*height+(rows_count-1)*gutter]
   if actual_size!=expected: local.append(f'Canvas {actual_size} differs from declared {expected}')
   if count>columns*rows_count: local.append('Frame count exceeds grid')
   if item.get('require_alpha',False) and not has_alpha: local.append('Source has no alpha channel')
   durations=item.get('durations_ms')
   if durations is not None and (len(durations)!=count or any(not isinstance(v,(int,float)) or v<=0 for v in durations)):
    local.append('durations_ms must contain one positive duration per frame')
   anchor=item.get('anchor')
   if anchor is not None and (len(anchor)!=2 or not (0<=anchor[0]<width and 0<=anchor[1]<height)):
    local.append('Anchor must be an in-frame [x,y] pixel position'); anchor=None
   empty=[]
   for index in range(min(count,columns*rows_count)):
    x=margin+(index%columns)*(width+gutter); y=margin+(index//columns)*(height+gutter)
    if x+width>image.width or y+height>image.height: continue
    frame=image.crop((x,y,x+width,y+height))
    if frame.getchannel('A').getbbox() is None: empty.append(index)
    tiles.append((ident,index,frame,anchor,item.get('filter','linear')))
   if empty and not item.get('allow_empty_frames',False): local.append(f'Empty frames: {empty}')
   entry.update({'source_sha256':digest(path),'actual_canvas':actual_size,'declared_canvas':expected,'frame_size':[width,height],
    'frames_measured':min(count,columns*rows_count),'source_has_alpha':has_alpha,'alpha_extrema':list(image.getchannel('A').getextrema()),
    'empty_frames':empty,'status_label':item.get('status','unspecified'),'reference':item.get('reference','unspecified')})
  except (OSError,ValueError,TypeError) as exc: local.append(str(exc))
  measured.append(entry); problems.extend(f'{ident}: {p}' for p in local)
 contact=None
 if tiles:
  cell_w,cell_h=144,160; across=min(6,len(tiles)); down=math.ceil(len(tiles)/across)
  sheet=Image.new('RGB',(across*cell_w,down*cell_h),(24,27,33)); draw=ImageDraw.Draw(sheet)
  for k,(ident,index,frame,anchor,filter_name) in enumerate(tiles):
   ox=(k%across)*cell_w; oy=(k//across)*cell_h
   for by in range(0,128,8):
    for bx in range(0,128,8): draw.rectangle((ox+8+bx,oy+8+by,ox+15+bx,oy+15+by),fill=(65,69,77) if (bx//8+by//8)%2 else (47,51,58))
   scale=min(128/frame.width,128/frame.height)
   size=(max(1,round(frame.width*scale)),max(1,round(frame.height*scale)))
   method=Image.Resampling.NEAREST if filter_name=='nearest' else Image.Resampling.LANCZOS
   rendered=frame.resize(size,method)
   px=ox+8+(128-size[0])//2; py=oy+8+(128-size[1])//2
   sheet.paste(rendered,(px,py),rendered)
   if anchor:
    ax=px+round(anchor[0]*scale); ay=py+round(anchor[1]*scale)
    draw.line((ax-4,ay,ax+4,ay),fill=(255,220,80),width=1); draw.line((ax,ay-4,ax,ay+4),fill=(255,220,80),width=1)
   # ASCII fallback keeps labels portable without installing a font.
   label=f'{ident[:18]} #{index}'.encode('ascii','backslashreplace').decode('ascii')
   draw.text((ox+8,oy+142),label[:24],fill=(235,237,240))
  contact=pathlib.Path(report_path).resolve().with_suffix('.contact-sheet.png'); contact.parent.mkdir(parents=True,exist_ok=True); sheet.save(contact)
 output=result('failed' if problems else 'passed',manifest=str(manifest_file),manifest_sha256=digest(manifest_file),assets=measured,
  problems=problems,contact_sheet=str(contact) if contact else None,scope='file, dimensions, alpha, frame layout and anchor visualization; style, motion and in-game readability require viewing')
 write_json(report_path,output)
 return output
