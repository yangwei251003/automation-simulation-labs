from pathlib import Path
import uuid,json,csv

OUT=Path(__file__).parent/'AT89C51_电路复刻'
OUT.mkdir(exist_ok=True)
def uid(): return str(uuid.uuid4())
def q(s): return json.dumps(str(s),ensure_ascii=False)
def f(x): return f'{x:.4f}'.rstrip('0').rstrip('.') if x else '0'
def snap(x):return round(x/1.27)*1.27
def fx(size=1.27,extra=''):return f'(effects (font (size {f(size)} {f(size)})) {extra})'
def prop(n,v,x,y,hide=False,extra=''):
 return f'(property {q(n)} {q(v)} (at {f(x)} {f(y)} 0) {fx(1.27,extra+ (" (hide yes)" if hide else ""))})'
def line(points,width=.254):
 return '(polyline (pts '+ ' '.join(f'(xy {f(x)} {f(-y)})' for x,y in points)+f') (stroke (width {f(width)}) (type default)) (fill (type none)))'
def rect(x1,y1,x2,y2,fill='none'):
 return f'(rectangle (start {f(x1)} {f(-y1)}) (end {f(x2)} {f(-y2)}) (stroke (width 0.254) (type default)) (fill (type {fill})))'
def circle(x,y,r,fill='none'):return f'(circle (center {f(x)} {f(-y)}) (radius {f(r)}) (stroke (width 0.254) (type default)) (fill (type {fill})))'
def pin(num,name,x,y,angle,length=2.54,typ='passive',hide=False):
 return f'(pin {typ} line (at {f(x)} {f(-y)} {angle}) (length {f(length)}) '+('(hide yes) ' if hide else '')+f'(name {q(name)} {fx(1.15)}) (number {q(num)} {fx(1)}))'
LIB={};PINS={}
def lib(name,reference,value,graphics,pins,show=False,power=False):
 LIB[name]=f'(symbol "Replica:{name}" '+('(power) ' if power else '')+f'(pin_names (offset 0.7) '+('' if show else '(hide yes)')+') '+('' if show else '(pin_numbers (hide yes))')+' (in_bom yes) (on_board yes) '+prop('Reference',reference,0,0)+prop('Value',value,0,0)+f'(symbol "{name}_0_1" '+''.join(graphics)+f') (symbol "{name}_1_1" '+''.join(pins)+'))'

mp=[];pinloc={}
def mcu_pin(n,name,x,y,ang,typ='bidirectional',hide=False):
 mp.append(pin(n,name,x,y,ang,2.54,typ,hide));pinloc[str(n)]=(x,y)
for n,name,y,typ in [(19,'XTAL1',2.54,'input'),(18,'XTAL2',12.7,'output'),(9,'RST',25.4,'input'),(29,'~{PSEN}',40.64,'output'),(30,'ALE',43.18,'output'),(31,'~{EA}',45.72,'input')]:mcu_pin(n,name,-2.54,y,0,typ)
for i in range(8):mcu_pin(i+1,f'P1.{i}',-2.54,53.34+2.54*i,0)
for i in range(8):mcu_pin(39-i,f'P0.{i}/AD{i}',44.45,2.54+2.54*i,180)
for i in range(8):mcu_pin(21+i,f'P2.{i}/A{i+8}',44.45,27.94+2.54*i,180)
for i,name in enumerate(['RXD','TXD','INT0','INT1','T0','T1','WR','RD']):mcu_pin(10+i,f'P3.{i}/{name}',44.45,53.34+2.54*i,180)
mcu_pin(40,'VCC',20.32,0,270,'power_in',True)
mcu_pin(20,'GND',20.32,76.2,90,'power_in',True)
lib('AT89C51','U','AT89C51',[rect(0,0,41.91,76.2)],mp,True)
lib('C','C','30pF',[line([(-.7,-3),(-.7,3)]),line([(.7,-3),(.7,3)])],[pin(1,'~',-5.08,0,0,4.38),pin(2,'~',5.08,0,180,4.38)])
lib('CP','C','10uF',[rect(-1.2,-3,-.7,3),rect(.7,-3,1.8,3),line([(-3,-4),(-1,-4)]),line([(-2,-5),(-2,-3)])]+[line([(.7,y),(1.8,y-1)]) for y in [-1.8,-.3,1.2,2.7]],[pin(1,'+',-5.08,0,0,3.88),pin(2,'-',5.08,0,180,3.28)])
lib('Crystal','X','CRYSTAL',[rect(-2,-1.7,2,1.7),line([(-3,-3),(3,-3)]),line([(-3,3),(3,3)])],[pin(1,'~',0,-7.62,270,4.62),pin(2,'~',0,7.62,90,4.62)])
lib('R','R','120',[rect(-1,-4,1,4)],[pin(1,'~',0,-7.62,270,3.62),pin(2,'~',0,7.62,90,3.62)])
lib('SW','SW','SW-PUSH',[circle(-3.81,0,.7),circle(3.81,0,.7),line([(-4.51,-2),(4.51,-2)]),line([(-2.5,-2),(-2.5,-3.5),(2.5,-3.5),(2.5,-2)])],[pin(1,'~',-7.62,0,0,3.11),pin(2,'~',7.62,0,180,3.11)])
lib('LED','D','LED-YELLOW',[circle(0,0,3.15,'background'),line([(-1.8,-1.4),(1.8,-1.4),(0,1.4),(-1.8,-1.4)]),line([(-1.8,1.4),(1.8,1.4)]),line([(2,-.5),(4,-2.5),(3,-2.5)]),line([(3,1),(5,-1),(4,-1)])],[pin(2,'A',0,-7.62,270,6.22),pin(1,'K',0,7.62,90,6.22)])
rpins=[pin(1,'COM',0,10.16,90,5.08)]+[pin(i+2,f'R{i+1}',6.35+2.54*i,10.16,90,5.08) for i in range(8)]
lib('RN8','RP','10k',[rect(-2.54,0,26.67,5.08)],rpins,False)
LIB['RN8']=LIB['RN8'].replace('(pin_numbers (hide yes))','')
lib('VCC','#PWR','VCC',[line([(0,0),(0,-5.08),(-1.27,-2.54),(1.27,-2.54),(0,-5.08)])],[pin(1,'VCC',0,0,90,0,'power_in',True)],power=True)
lib('GND','#PWR','GND',[line([(0,0),(0,2.54)]),line([(-2.54,2.54),(2.54,2.54)]),line([(-1.6,3.6),(1.6,3.6)]),line([(-.6,4.6),(.6,4.6)])],[pin(1,'GND',0,0,90,0,'power_in',True)],power=True)
root=uid();items=[];parts=[];power_count=0
def place(name,ref,value,x,y,refpos=None,valpos=None,hide=False,angle=0):
 x,y=snap(x),snap(y)
 p=uid()
 refpos=refpos or (x+3,y-2);valpos=valpos or (x+3,y+1)
 items.append(f'(symbol (lib_id "Replica:{name}") (at {f(x)} {f(y)} {angle}) (unit 1) (in_bom '+('no' if ref.startswith('#') else 'yes')+') (on_board yes) (dnp no) '+f'(uuid {p}) '+prop('Reference',ref,*refpos,hide,'(justify left)')+prop('Value',value,*valpos,hide,'(justify left)')+f'(instances (project "AT89C51_replica" (path "/{root}" (reference {q(ref)}) (unit 1)))))')
 parts.append(dict(ref=ref,value=value,symbol=name,x=x,y=y))
def wire(*points):
 points=[(snap(x),snap(y)) for x,y in points]
 for a,b in zip(points,points[1:]):
  if a==b:continue
  items.append(f'(wire (pts (xy {f(a[0])} {f(a[1])}) (xy {f(b[0])} {f(b[1])})) (stroke (width 0) (type default)) (uuid {uid()}))')
def junction(x,y):items.append(f'(junction (at {f(snap(x))} {f(snap(y))}) (diameter 0) (color 0 0 0 0) (uuid {uid()}))')
def power(name,x,y,angle=0):
 global power_count
 power_count+=1;place(name,f'#PWR{power_count:03}',name,x,y,hide=True,angle=angle)
def label(text,x,y):items.append(f'(label {q(text)} (at {f(x)} {f(y)} 0) {fx(1.0,"(justify left bottom)")} (uuid {uid()}))')
place('AT89C51','U1','AT89C51',145,107,(145,103.8),(145,186.4))
place('C','C1','30pF',76.2,96.52,(73.6,90.9),(73.6,102))
place('C','C2','30pF',76.2,119.7,(73.6,114),(73.6,125))
place('Crystal','X1','CRYSTAL',99.06,108.11,(104,106),(104,109.3))
wire((99.06,96.52),(99.06,100.49));wire((99.06,115.73),(99.06,119.7))
wire((48.26,96.52),(71.12,96.52));wire((81.28,96.52),(99.06,96.52),(124.46,96.52),(124.46,109.54),(142.46,109.54))
wire((48.26,96.52),(48.26,108.11),(48.26,119.7),(71.12,119.7))
wire((81.28,119.7),(99.06,119.7),(142.46,119.7))
wire((48.26,108.11),(38.1,108.11));power('GND',38.1,108.11,270)
for xy in [(48.26,108.11),(99.06,96.52),(99.06,119.7)]:junction(*xy)
place('SW','SW1','SW-PUSH',73.66,132.4,hide=True)
power('VCC',38.1,132.4,90)
wire((38.1,132.4),(48.26,132.4),(66.04,132.4));wire((81.28,132.4),(114.3,132.4),(121.92,132.4),(142.46,132.4))
place('CP','C3','10uF',73.66,150.18,(69.5,143.5),(70.7,156))
wire((48.26,132.4),(48.26,150.18),(68.58,150.18));wire((78.74,150.18),(114.3,150.18),(114.3,132.4))
place('R','R1','200',121.92,164.15,(125.7,162.5),(125.7,166))
wire((121.92,132.4),(121.92,156.53));wire((121.92,171.77),(121.92,177.8));power('GND',121.92,177.8)
for xy in [(48.26,132.4),(114.3,132.4),(121.92,132.4)]:junction(*xy)
wire((142.46,152.72),(134.62,152.72),(134.62,145.1));power('VCC',134.62,145.1)
place('RN8','RP1','10k',199.39,85.09,(196.85,79.2),(196.85,82.4))
wire((199.39,95.25),(189.23,95.25),(189.23,92.71));power('VCC',189.23,92.71)
ledrefs=['D8','D9','D10','D11','D12','D13','D14','D15']
rrefs=['R11','R13','R14','R15','R16','R17','R18','R19']
for i in range(8):
 x=269.24+15.24*i;y=109.54+2.54*i;rx=205.74+2.54*i
 place('LED',ledrefs[i],'LED-YELLOW',x,85.09,(x-2,79.9),(x-5.8,90.1))
 # Keep compact labels while preserving all editable values in the project.
 place('R',rrefs[i],'120',x,101.6,(x+2.3,100),(x+2.3,103.3))
 power('VCC',x,72.39);wire((x,72.39),(x,77.47));wire((x,92.71),(x,93.98))
 wire((189.45,y),(rx,y),(x,y),(x,109.22));wire((rx,95.25),(rx,y));junction(rx,y)

# The original Proteus symbol hides its supply pins. Connect these by power-net
# names in KiCad as well, without adding visible wiring across the replica.
# A hidden power pin is globally connected to its pin name by KiCad.
sch='(kicad_sch (version 20250114) (generator "eeschema") '+f'(uuid {root}) (paper "A3") (lib_symbols '+''.join(LIB.values())+') '+''.join(items)+' (sheet_instances (path "/" (page "1"))))'
(OUT/'AT89C51_replica.kicad_sch').write_text(sch,encoding='utf-8')
libfile='(kicad_symbol_lib (version 20241209) (generator "kicad_symbol_editor") '+''.join(v.replace(f'"Replica:{k}"',q(k),1) for k,v in LIB.items())+')'
(OUT/'Replica.kicad_sym').write_text(libfile,encoding='utf-8')
(OUT/'sym-lib-table').write_text('(sym_lib_table (version 7) (lib (name "Replica")(type "KiCad")(uri "${KIPRJMOD}/Replica.kicad_sym")(options "")(descr "Photo replica symbols")))',encoding='utf-8')
(OUT/'AT89C51_replica.kicad_pro').write_text('{}',encoding='utf-8')
with (OUT/'元件清单.csv').open('w',newline='',encoding='utf-8-sig') as out:
 w=csv.writer(out);w.writerow(['编号','数值或型号','说明'])
 for p in parts:
  if p['ref'].startswith('#'):continue
  note=''
  if p['symbol']=='Crystal':note='照片未注明频率；未猜测频率'
  if p['symbol']=='LED':note='黄色LED；D8–D14编号按序推定，D15可辨认'
  if p['ref']=='R19':note='原图最右侧编号被遮挡，按序推定'
  if p['ref']=='SW1':note='原图未显示编号；工程分配SW1'
  w.writerow([p['ref'],p['value'],note])
(OUT/'重建数据.json').write_text(json.dumps({'parts':parts,'mcu_pin_locations':pinloc,'assumptions':['D8-D14 inferred sequential labels','R19 inferred cropped label','X1 frequency unspecified','VCC voltage unspecified','hidden U1 pins 40=VCC,20=GND']},ensure_ascii=False,indent=2),encoding='utf-8')
print(OUT)
