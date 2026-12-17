from pathlib import Path
import json,collections,xml.etree.ElementTree as ET,fitz,cairosvg,zipfile
P=Path(__file__).parent/'AT89C51_电路复刻'
tree=ET.parse(P/'netlist.xml')
nets=[{(n.attrib['ref'],n.attrib['pin']) for n in net.findall('node')} for net in tree.findall('.//nets/net')]
results=[]
def check(title,expected):
 expected=set(expected)
 matches=[n for n in nets if n==expected]
 assert len(matches)==1,(title,expected)
 results.append({'检查':title,'结果':'PASS','节点':sorted(expected)})
rrefs=['R11','R13','R14','R15','R16','R17','R18','R19']
for i,r in enumerate(rrefs):
 check(f'P0.{i} ↔ RP1.{i+2} ↔ {r}.2',[('U1',str(39-i)),('RP1',str(i+2)),(r,'2')])
 check(f'D{i+8}阴极 ↔ {r}.1',[(f'D{i+8}','1'),(r,'1')])
check('XTAL1',[('C1','2'),('X1','1'),('U1','19')])
check('XTAL2',[('C2','2'),('X1','2'),('U1','18')])
check('RST',[('SW1','2'),('C3','2'),('R1','1'),('U1','9')])
check('GND',[('C1','1'),('C2','1'),('R1','2'),('U1','20')])
check('VCC',[('SW1','1'),('C3','1'),('RP1','1'),('U1','31'),('U1','40')]+[(f'D{i+8}','2') for i in range(8)])
comps={c.attrib['ref']:c.findtext('value') for c in tree.findall('.//components/comp')}
expected={'U1':'AT89C51','C1':'30pF','C2':'30pF','C3':'10uF','R1':'200','X1':'CRYSTAL','RP1':'10k','SW1':'SW-PUSH'}
expected.update({r:'120' for r in rrefs});expected.update({f'D{i+8}':'LED-YELLOW' for i in range(8)})
assert comps==expected,(comps,expected)
unused={str(n) for n in list(range(1,9))+list(range(10,18))+list(range(21,31))}
singles=[n for n in nets if len(n)==1]
assert singles and {next(iter(n)) for n in singles}=={('U1',n) for n in unused}
erc=json.loads((P/'erc.json').read_text(encoding='utf-8'))
violations=[v for s in erc['sheets'] for v in s['violations']]
counts=collections.Counter(v['type'] for v in violations)
assert counts=={'pin_not_connected':26,'power_pin_not_driven':2},counts
(P/'连线核验.json').write_text(json.dumps({'status':'PASS','components':24,'active_nets_checked':21,'intentionally_unused_U1_pins':sorted(unused,key=int),'ERC':dict(counts),'checks':results},ensure_ascii=False,indent=2),encoding='utf-8')

# Crop only the page frame of KiCad's exported vector artwork.
svg=P/'预览/AT89C51_replica.svg'
root=ET.parse(svg).getroot()
root.set('viewBox','31 63 363 130');root.set('width','363mm');root.set('height','130mm')
ET.register_namespace('','http://www.w3.org/2000/svg')
cropped=ET.tostring(root,encoding='unicode')
(P/'电路图.svg').write_text(cropped,encoding='utf-8')
cairosvg.svg2png(bytestring=cropped.encode(),write_to=str(P/'电路图.png'),output_width=4800)
pdf=fitz.open(P/'AT89C51_A3.pdf')
page=pdf[0];unit=72/25.4
page.set_cropbox(fitz.Rect(31*unit,63*unit,394*unit,193*unit))
pdf.save(P/'电路图.pdf')

readme='''# AT89C51 电路照片复刻

## 打开与使用

- `AT89C51_replica.kicad_pro`：使用本机 KiCad 10 打开工程。
- `AT89C51_replica.kicad_sch`：可编辑的原理图，包含真实元件引脚、导线、连接点与网络。
- `Replica.kicad_sym` 和 `sym-lib-table`：配套符号库，请与工程放在同一文件夹。
- `电路图.pdf` / `电路图.svg` / `电路图.png`：裁去空白的矢量 PDF、SVG 和 4800 像素高清图。
- `AT89C51_A3.pdf`：A3 页面导出。
- `元件清单.csv`：元件型号、参数和不确定项。
- `netlist.xml`、`连线核验.json`、`erc.json`：KiCad 导出网络及核验记录。

## 按照片保留的内容

AT89C51 的左侧晶振、复位、EA 接法和右侧 P0 八路 LED、排阻布局均按照片重建。
C1/C2 = 30pF，C3 = 10uF，R1 = 200Ω，RP1 = 8 路共端 10kΩ 排阻。
八个 LED 串联电阻均为 120Ω。R11 后直接为 R13，保留原图的编号跳号。
LED 阳极接 VCC，阴极经 120Ω 电阻接对应 P0；排阻公共端接 VCC。
U1 的 40 脚 VCC、20 脚 GND 按原图 Proteus 隐藏电源脚的方式连接。
该引脚映射核对自 [Microchip AT89C51 数据手册](https://ww1.microchip.com/downloads/en/devicedoc/doc0265.pdf)。

## 照片信息不足与格式差异

- 原图没有给出晶振频率，保留 X1 = CRYSTAL；没有猜测频率。
- 原图电源箭头未标电压，因此只建立 VCC 网络，没有擅自标为 5V。
- LED 编号 D8–D14 根据排列和末端可读的 D15 推定，不能保证与遮挡的原稿完全一致。
- 最右侧电阻编号被截断，暂按顺序标 R19；数值按可见的 120 重建。
- 按钮原图没有显示编号，本工程分配 SW1，并在图面隐藏其编号和值以接近照片。
- 交付格式为 KiCad，非 Proteus 的 `.pdsprj` / `.dsn` 原生文件。没有声称完成 Proteus 仿真。
- 字体、颜色、符号笔画与 Proteus 不同；元件相对布局和连接关系已复刻。
- 黄色 LED 图形只是颜色标识，不代表正在仿真点亮。

## 核验结果与边界

KiCad 10 已成功解析并导出原理图、PDF、SVG 和网络表。
24 个元件的编号及数值检查通过；21 个有效网络逐一比对通过，包括全部八路 LED 和排阻，未发现多连、漏连或八路信号短接。
26 个原图闲置的 U1 引脚保持悬空：P1、P2、P3 全部，以及 PSEN、ALE。
ERC 原始报告有 28 项：26 项为上述原图闲置脚，2 项为未在照片中画出的外部电源驱动。
这些报告被保留，没有为了显示“零错误”而删除或屏蔽检查。引脚和导线端点的网格检查已通过。
本次交付是原理图复刻；照片未提供程序文件和晶振频率，因此未进行功能仿真，也不是完成验证的 PCB 制造文件。
'''
(P/'使用说明.md').write_text(readme,encoding='utf-8')
with zipfile.ZipFile(P.parent/'AT89C51_电路复刻.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in P.rglob('*'):
  if p.is_file() and '预览' not in p.parts and not p.name.endswith(('.lck','.kicad_prl','.workspace')):z.write(p,p.relative_to(P.parent))
print(json.dumps({'components':len(comps),'verified_nets':len(results),'erc':dict(counts),'output':str(P)},ensure_ascii=False))
