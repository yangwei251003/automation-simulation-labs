from pathlib import Path
import json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

ROOT=Path(__file__).resolve().parent
ANALOG=ROOT.parent/'analog'
data=json.loads((ANALOG/'analog_results.json').read_text(encoding='utf-8'))
font=Path('C:/Windows/Fonts/msyh.ttc')
if font.is_file():
    import matplotlib.font_manager as fm
    fm.fontManager.addfont(str(font))
    plt.rcParams['font.family']=FontProperties(fname=str(font)).get_name()
plt.rcParams.update({'axes.unicode_minus':False,'font.size':12,'axes.spines.top':False,'axes.spines.right':False})
red='#c74635';teal='#087c74';gray='#667085';blue='#263c55'
fig,axes=plt.subplots(1,2,figsize=(15,5.5),layout='constrained')
ax=axes[0]
values=[item['pin_sink_demand_mA'] for item in data['dc']]
bars=ax.bar(['原图 120Ω','对照 1.5kΩ'],values,color=[red,teal],width=.47)
for b,v in zip(bars,values):ax.text(b.get_x()+b.get_width()/2,v+.55,f'{v:.2f} mA',ha='center',weight='bold',fontsize=14)
ax.axhline(10,color=red,ls='--',lw=1.2,label='单脚稳态上限 10mA')
ax.axhline(3.2,color=gray,ls=':',lw=1.2,label='VOL 参数测试电流 3.2mA')
ax.set_ylim(0,25);ax.set_ylabel('维持 0.45V 低电平所需灌电流 / mA')
ax.set_title('LED 负载：原阻值过重',loc='left',fontweight='bold',pad=18,color=blue)
ax.legend(loc='upper right',frameon=False,fontsize=10)
ax.grid(axis='y',alpha=.13);ax.set_axisbelow(True)
ax=axes[1]
for resistance,color,label in [(200,red,'原图 R1 = 200Ω'),(10000,teal,'对照 R1 = 10kΩ')]:
    a=np.genfromtxt(ANALOG/f'reset_R{resistance}_rise0p01.csv',delimiter=',',skip_header=1)
    t=(a[:,0]-.001)*1000
    ax.plot(t,a[:,2],color=color,lw=2.4,label=label)
ax.plot(t,a[:,1],color=gray,lw=1.3,alpha=.7,label='电源 0 → 5V / 10ms')
ax.plot(t,.7*a[:,1],color='#ae8219',lw=1.6,ls='--',label='RST 高电平阈值 0.7 × VCC')
ax.set_xlim(0,60);ax.set_ylim(-.12,5.4);ax.set_xlabel('从开始上电起 / ms');ax.set_ylabel('电压 / V')
ax.set_title('上电复位：原电路未达到有效高电平',loc='left',fontweight='bold',pad=18,color=blue)
ax.annotate('原图峰值仅 0.99V',xy=(10,.991),xytext=(17,1.6),color=red,arrowprops={'arrowstyle':'-','color':red})
ax.legend(loc='upper right',frameon=False,fontsize=9)
ax.grid(alpha=.13)
fig.suptitle('AT89C51 电路仿真检查 · 5V / 12MHz',fontsize=19,fontweight='bold',color=blue)
fig.savefig(ROOT/'electrical_checks.png',dpi=170)
fig.savefig(ROOT/'electrical_checks.svg')
fig.savefig(ROOT/'electrical_checks.pdf')
plt.close(fig)
print('Electrical plots exported')
