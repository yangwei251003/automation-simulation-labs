"""Experimental KiCad-to-Proteus EDIF2 schematic conversion, verified by importer."""
from pathlib import Path
import re, json, math
BASE=Path(__file__).resolve().parent
tokens=iter(re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+',(BASE/'circuit/AT89C51_replica.kicad_sch').read_text(encoding='utf-8')))
def parse():
    out=[]
    for t in tokens:
        if t==')': return out
        out.append(parse() if t=='(' else json.loads(t) if t.startswith('"') else t)
    return out
tree=parse()[0]
def subs(x,n): return [v for v in x if isinstance(v,list) and v and v[0]==n]
def one(x,n): return next((v for v in x if isinstance(v,list) and v and v[0]==n),None)
def q(v): return json.dumps(str(v),ensure_ascii=True)
def ident(s): return re.sub('[^a-zA-Z0-9_]','_',s)
def point(x,y): return f'(pt {round(x*100/2.54)} {round(-y*100/2.54)})'
def fig(shape): return f'(figure NORMAL {shape})'
def line(a,b): return fig(f'(path (pointList {point(*a)} {point(*b)}))')
def xy(v): return tuple(map(float,v[1:3]))
libs={v[1]:v for v in subs(one(tree,'lib_symbols'),'symbol')}
cells=[]; pinmap={}; instances=[]; loc={}; powerloc={}; used=[]
for key,lib in libs.items():
    name=ident(key); graphics=[]; pins=[]; impl=[]; pinmap[key]={}
    for unit in subs(lib,'symbol'):
        for obj in unit[2:]:
            kind=obj[0]
            if kind=='pin':
                number=one(obj,'number')[1]; label=one(obj,'name')[1]
                at=one(obj,'at'); x=float(at[1]); y=-float(at[2]); a=float(at[3]); length=float(one(obj,'length')[1])
                end=(x+length*math.cos(math.radians(a)),y-length*math.sin(math.radians(a)))
                port='P'+number; pinmap[key][number]=(x,y)
                pins.append(f'(port (rename {port} {q(label if label != "~" else number)}) (direction INOUT) (designator {q(number)}))')
                impl.append(f'(portImplementation {port} (connectLocation {fig("(dot "+point(x,y)+")")}) {line((x,y),end)})')
                if key.endswith('AT89C51'):
                    graphics.append(f'(annotate (stringDisplay {q(label)} (display NORMAL (origin {point(*end)}))))')
            elif kind=='polyline':
                pts=[(float(p[1]),-float(p[2])) for p in one(obj,'pts')[1:]]
                graphics.append(fig('(path (pointList '+' '.join(point(*p) for p in pts)+'))'))
            elif kind=='rectangle':
                a=xy(one(obj,'start')); b=xy(one(obj,'end'))
                graphics.append(fig(f'(rectangle {point(a[0],-a[1])} {point(b[0],-b[1])})'))
            elif kind=='circle':
                c=xy(one(obj,'center')); r=float(one(obj,'radius')[1])
                graphics.append(fig(f'(circle {point(c[0]-r,-c[1])} {point(c[0]+r,-c[1])})'))
    cells.append(f'(cell {name} (cellType GENERIC) (view Normal (viewType SCHEMATIC) (interface '+''.join(pins)+' (symbol '+''.join(graphics+impl)+'))))')

def transform(p,x,y,ang):
    a=math.radians(ang);return (round(x+p[0]*math.cos(a)+p[1]*math.sin(a),4),round(y-p[0]*math.sin(a)+p[1]*math.cos(a),4))
def prop(name,val,x,y):
    return f'(property {q(name)} (string (stringDisplay {q(val)} (display NORMAL (origin {point(x,y)})))))'
for item in subs(tree,'symbol'):
    key=one(item,'lib_id')[1]; props={p[1]:p for p in subs(item,'property')};ref=props['Reference'][2]; val=props['Value'][2]
    x,y=xy(one(item,'at'));ang=float(one(item,'at')[3]);iref=ident(ref)
    used.append(ref)
    for num,p in pinmap[key].items():loc[(ref,num)]=transform(p,x,y,ang)
    if ref.startswith('#'):powerloc.setdefault(val,[]).append(loc[(ref,'1')])
    orientation={0:'R0',90:'R90',180:'R180',270:'R270'}[int(ang)%360]
    rp=xy(one(props['Reference'],'at'));vp=xy(one(props['Value'],'at'))
    properties=prop('Designator',ref,*rp)+prop('Value',val,*vp)
    instances.append(f'(instance {iref} (viewRef Normal (cellRef {ident(key)} (libraryRef PHOTO))) (designator {q(ref)}) (transform (orientation {orientation}) (origin {point(x,y)})) {properties})')

wires=[tuple(xy(p) for p in one(w,'pts')[1:]) for w in subs(tree,'wire')]
parent={}
def canonical(p):return (round(p[0],3),round(p[1],3))
def find(p):
    p=canonical(p);parent.setdefault(p,p)
    if parent[p]!=p:parent[p]=find(parent[p])
    return parent[p]
def union(a,b):parent[find(a)]=find(b)
allpts=set(canonical(p) for p in loc.values())|{canonical(p) for w in wires for p in w}
for a,b in wires:
    union(a,b)
    for p in allpts:
        if abs((b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0]))<.005 and min(a[0],b[0])-.001<=p[0]<=max(a[0],b[0])+.001 and min(a[1],b[1])-.001<=p[1]<=max(a[1],b[1])+.001:union(a,p)
for points in powerloc.values():
    for p in points:union(points[0],p)
# Hidden power pins in the source are global by name.
union(loc[('U1','40')],powerloc['VCC'][0]);union(loc[('U1','20')],powerloc['GND'][0])
netpins={};netwires={}
for (ref,num),p in loc.items():netpins.setdefault(find(p),[]).append(f'(portRef P{num} (instanceRef {ident(ref)}))')
for a,b in wires:netwires.setdefault(find(a),[]).append(line(a,b))
nets=[]
for i,(root,pins) in enumerate(netpins.items()):
    name=next((name for name,pts in powerloc.items() if find(pts[0])==root),f'N{i}')
    nets.append(f'(net {name} (joined '+''.join(pins)+') '+''.join(netwires.get(root,[]))+')')
header='(edif AT89C51_PHOTO (edifVersion 2 0 0) (edifLevel 0) (keywordMap (keywordLevel 0)) (status (written (timeStamp 2026 9 15 15 0 0) (program "Codex EDIF generator"))) (library PHOTO (edifLevel 0) (technology (numberDefinition (scale 1 (e 254 -6) (unit DISTANCE))) (figureGroup NORMAL (pathWidth 5) (textHeight 45))))'
# Keep technology and cell definitions inside the library.
header=header[:-1]
body=''.join(cells)+'(cell ROOT (cellType GENERIC) (view Normal (viewType SCHEMATIC) (interface) (contents (page PAGE1 (pageSize (rectangle '+point(0,0)+' '+point(420,297)+')) '+''.join(instances+nets)+')))))'
text=header+body+' (design ROOT (cellRef ROOT (libraryRef PHOTO))))'
assert text.count('(')==text.count(')')
(BASE/'AT89C51_photo.edf').write_text(text,encoding='ascii')
print(json.dumps({'instances':len(instances),'nets':len(nets),'output':str(BASE/'AT89C51_photo.edf')}))
