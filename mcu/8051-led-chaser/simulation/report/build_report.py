from pathlib import Path
import json,re,shutil,zipfile
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm

P=Path(__file__).resolve().parent
SIM=P.parent
fw=json.loads((SIM/'firmware/results.json').read_text(encoding='utf-8'))
analog=json.loads((SIM/'analog/analog_results.json').read_text(encoding='utf-8'))
samples=fw['samples']
assert fw['sequence_pass'] and len(samples)==18
assert [int(s['P0'],16) for s in samples]==[255]+[254,253,251,247,239,223,191,127]*2+[255]
assert .195<fw['step_interval_s_min']<fw['step_interval_s_max']<.210
log=(SIM/'firmware/simulator.log').read_text(encoding='utf-8-sig')
actual=re.findall(r'SAMPLE (\d+) states=(\d+) time_s=([\d.]+) P0=(0x[\dA-F]+)',log)
assert len(actual)==18
for row,raw in zip(samples,actual):
    assert row['states']==int(raw[1]) and row['P0']==raw[3] and abs(row['time_s']-float(raw[2]))<1e-9

font=Path('C:/Windows/Fonts/msyh.ttc')
if font.exists():
    fm.fontManager.addfont(str(font));plt.rcParams['font.family']=fm.FontProperties(fname=str(font)).get_name()
plt.rcParams['axes.unicode_minus']=False
a=np.genfromtxt(SIM/'analog/keil_trace_load_R1500.csv',delimiter=',',skip_header=1)
fig,axes=plt.subplots(8,1,figsize=(13,5.6),sharex=True,layout='constrained')
for i,ax in enumerate(axes):
    ax.plot(a[:,0],a[:,1+i*2],color='#b58900',lw=1.3)
    ax.fill_between(a[:,0],0,a[:,1+i*2],color='#f4cc43',alpha=.45)
    ax.set_ylim(-.12,2.8);ax.set_yticks([0,2]);ax.tick_params(axis='y',labelsize=7)
    ax.set_ylabel(f'D{i+8}\nP0.{i}',rotation=0,labelpad=25,va='center',fontsize=9)
    ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.16)
axes[-1].set_xlabel('记录回放时间 / s');axes[-1].set_xlim(0,3.4)
fig.suptitle('Keil 输出记录激励的 LED 支路电流 · 1.5kΩ 对照（mA）',fontsize=15,weight='bold')
fig.savefig(P/'led_waveforms.png',dpi=160);fig.savefig(P/'led_waveforms.svg');plt.close(fig)

shutil.copy2(SIM.parent/'AT89C51_电路复刻/电路图.png',P/'original_circuit.png')
payload=json.dumps({'samples':samples,'end':samples[-1]['time_s']+.15},ensure_ascii=False)
html='''<!doctype html>
<html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>AT89C51 · 流水灯仿真结果</title>
<style>
:root{font-family:"Microsoft YaHei",system-ui,sans-serif;color:#22374b;background:#f4f6f8;font-size:16px}*{box-sizing:border-box}body{margin:0}main{max-width:1160px;margin:auto;padding:40px 28px 70px}header{border-bottom:1px solid #d4dce3;padding-bottom:25px;margin-bottom:25px}.eyebrow{font-size:12px;letter-spacing:2px;color:#536c80}h1{font-size:34px;margin:12px 0}h2{font-size:22px;margin:0 0 14px}h3{font-size:17px}p{line-height:1.8}.sub{color:#587085;margin:0}.verdict{background:#fff2e4;border-left:4px solid #ba611f;padding:16px 22px;margin-bottom:25px}.verdict strong{color:#99441e}.box{background:white;border:1px solid #dde4ea;border-radius:12px;padding:25px;margin-top:22px}.meta{display:flex;justify-content:space-between;align-items:center;gap:16px}.tag{background:#e3f2ed;color:#246851;font-size:12px;padding:6px 11px;border-radius:5px}.small{font-size:13px;color:#607487}.lamps{display:grid;grid-template-columns:repeat(8,1fr);gap:12px;margin:28px 0 24px}.lamp{text-align:center;padding:16px 5px;background:#f6f8fa;border-radius:8px}.bulb{height:37px;width:37px;border-radius:50%;background:#e2e6e9;border:2px solid #b3bdc5;margin:0 auto 13px;transition:background .05s}.lamp.on .bulb{background:#ffdd43;border-color:#9f8009}.lamp span{font-family:Consolas,monospace;font-size:14px}.lamp small{display:block;margin-top:5px;color:#718293}.controls{display:flex;gap:12px;align-items:center;flex-wrap:wrap}button,select{font:inherit;border:1px solid #ccd5dc;border-radius:6px;background:white;padding:9px 15px;color:#22374b;cursor:pointer}button.primary{background:#213e54;color:white;border-color:#213e54}button:focus-visible,input:focus-visible,select:focus-visible{outline:3px solid #5c9acf;outline-offset:3px}input[type=range]{width:100%;accent-color:#2c637e;margin:20px 0 6px}.numbers{display:flex;justify-content:space-between;font-family:Consolas,monospace;font-size:14px}.grid{display:grid;grid-template-columns:1fr 1fr;gap:20px}.metric{padding:17px 20px;border-radius:8px;background:#f7f9fb}.metric b{display:block;font-size:27px;margin:7px 0}.bad{color:#b74a35}.good{color:#087c74}table{width:100%;border-collapse:collapse;font-size:14px}td,th{padding:12px 10px;border-bottom:1px solid #e0e5e9;text-align:left}th{color:#567083;font-weight:500}img{width:100%;height:auto;display:block;margin:20px 0 5px}a{color:#17678a;text-decoration:none}a:hover{text-decoration:underline}.links{display:flex;gap:20px;flex-wrap:wrap;margin-top:18px}details{margin-top:22px}summary{cursor:pointer;padding:7px 0;font-weight:600}.footer{font-size:13px;color:#687b89;margin-top:28px;line-height:1.8}@media(max-width:650px){main{padding:25px 15px}h1{font-size:26px}.box{padding:17px}.grid{grid-template-columns:1fr}.lamps{gap:5px}.bulb{width:24px;height:24px}.lamp{padding:12px 2px}.lamp span{font-size:11px}.lamp small{font-size:9px}.meta{align-items:flex-start}.tag{max-width:130px}}
</style>
<main>
<header><div class="eyebrow">AT89C51 / 测试记录</div><h1>流水灯能执行，原图参数需调整</h1><p class="sub">用户确认条件：5V · 12MHz · 8 路低电平点亮 · 每灯约 201ms</p></header>
<div class="verdict"><strong>原参数未通过电气检查。</strong>120Ω LED 电阻负载过重；200Ω 复位电阻在慢速上电时可能无法自动复位。下方灯光展示的是已验证的测试程序逻辑。</div>
<section class="box"><div class="meta"><h2>查看流水灯运行记录</h2><span class="tag">Keil 实际执行记录</span></div><p class="small">回放 P0 寄存器的真实采样：两轮流水灯后全部熄灭。亮灭由逻辑值换算，亮度未模拟；不是实时 Proteus 仿真。</p>
<div class="lamps" id="lamps"></div><div class="controls"><button class="primary" id="play">播放记录</button><button id="restart">从头回放</button><label for="speed" class="small">速度</label><select id="speed"><option value="1">1×</option><option value="0.5">0.5×</option><option value="0.25">0.25×</option></select><span id="active" class="small">全部熄灭</span></div>
<div id="predict" style="padding:16px 0"><button id="guess">暂停猜 P0</button>
 <span id="question"></span><div id="choices"></div><p role="status" id="verdict"></p>
 <a href="../firmware/p0_trace.csv">对照 Keil CSV</a> · <a href="../../../../bench.html">返回时序实验台</a></div>
<input id="timeline" type="range" min="0" max="3.370092" step="0.000001" value="0" aria-label="回放时间"><div class="numbers"><span id="time">0.000000 s</span><span id="port">P0 = 0xFF</span></div></section>
<section class="box"><h2>电路仿真发现了什么</h2><div class="grid"><div class="metric"><span>原图单脚负载需求 / 120Ω</span><b class="bad">20.85 mA</b><span class="small">超过 AT89C51 单脚 10mA 稳态上限</span></div><div class="metric"><span>对照单脚负载需求 / 1.5kΩ</span><b class="good">2.20 mA</b><span class="small">八灯全亮约 17.57mA，低于 P0 端口 26mA 上限</span></div></div>
<p class="small">负载需求是在 5V 电源、引脚低电平夹位 0.45V、示例黄色 LED 模型下测得，包含 10kΩ 上拉电流。过载芯片的真实输出电压和电流不由此模型预测。</p>
<img src="electrical_checks.png" alt="120欧与1.5千欧的单脚负载需求对比，以及10毫秒上电时200欧和10千欧的复位波形">
<table><thead><tr><th>复位测试</th><th>原图 200Ω</th><th>对照 10kΩ</th></tr></thead><tbody><tr><td>10ms 电源爬升结束时 RST</td><td class="bad">0.99V：未达到有效高电平</td><td class="good">4.73V：达到有效高电平</td></tr><tr><td>上升结束后的有效高电平窗口</td><td>0ms</td><td>约 27.5ms</td></tr><tr><td>更慢的 100ms 上电</td><td>未通过</td><td>仍未通过</td></tr></tbody></table>
<p>建议将八只 LED 电阻改为 <b>1.5kΩ</b>，复位电阻改为 <b>10kΩ</b> 后再验证实物。若电源启动速度不确定，应使用合适的复位监控器。原始复刻图未被改动。</p></section>
<section class="box"><h2>流水灯对应的电流波形</h2><p class="small">真实 Keil 采样记录驱动 ngspice 的单向负载模型；1.5kΩ 对照的 16 个亮灯区间全部对应正确支路。模型没有将模拟电气状态反馈给单片机。</p><img src="led_waveforms.png" alt="八路LED电流依次出现并重复两轮的波形"></section>
<section class="box"><h2>范围与复现文件</h2><p>测试程序构建无错误、无警告，已执行两轮。没有验证未知原程序、晶振模拟起振、真实芯片过载行为、板卡供电去耦或实际器件容差，也没有向实物烧录。</p><div class="links"><a href="../firmware/led_chaser.hex" download>测试程序 HEX</a><a href="../firmware/led_chaser.c" download>C 源程序</a><a href="../firmware/p0_trace.csv" download>P0 原始记录</a><a href="../firmware/simulator.log">Keil 日志</a><a href="../analog/analog_results.json">电气测试数据</a><a href="仿真说明.md">完整说明</a></div>
<details><summary>查看本次检查对应的原图复刻</summary><img src="original_circuit.png" alt="原参数AT89C51电路复刻图"></details></section>
<div class="footer">依据：<a href="https://ww1.microchip.com/downloads/en/devicedoc/doc0265.pdf">Microchip AT89C51 数据手册</a> · 实际工具：Keil S8051、ngspice 46。所有图表来源于本次软件测试，不代表实物已经通过验证。</div>
</main>
<script>
const data=__DATA__;let t=0,running=false,last=0;const end=data.end;
const lamps=document.querySelector('#lamps'),play=document.querySelector('#play'),slider=document.querySelector('#timeline');slider.max=end;
for(let i=0;i<8;i++){const el=document.createElement('div');el.className='lamp';el.innerHTML=`<div class="bulb" aria-hidden="true"></div><span>D${i+8}</span><small>P0.${i}</small>`;lamps.append(el);}
function paint(){let val=255;for(const s of data.samples){if(s.time_s<=t)val=parseInt(s.P0,16);else break;}let on=[];Array.from(lamps.children).forEach((el,i)=>{const lit=!(val&(1<<i));el.classList.toggle('on',lit);el.setAttribute('aria-label',`D${i+8} ${lit?'亮':'灭'}`);if(lit)on.push('D'+(i+8));});document.querySelector('#active').textContent=on.length?on.join('、')+' 点亮':'全部熄灭';document.querySelector('#time').textContent=t.toFixed(6)+' s';document.querySelector('#port').textContent='P0 = 0x'+val.toString(16).toUpperCase().padStart(2,'0');slider.value=t;play.textContent=running?'暂停':'播放记录';}
play.onclick=()=>{if(t>=end)t=0;running=!running;last=performance.now();paint();};document.querySelector('#restart').onclick=()=>{t=0;running=true;last=performance.now();paint();};slider.oninput=()=>{running=false;t=+slider.value;paint();};function frame(now){if(running){t=Math.min(end,t+(now-last)/1000*(+document.querySelector('#speed').value));if(t>=end)running=false;paint();}last=now;requestAnimationFrame(frame);}paint();requestAnimationFrame(frame);
const elQ=id=>document.getElementById(id);
function leaveQuiz(){
 elQ('question').textContent='';elQ('choices').replaceChildren();elQ('verdict').textContent='';
 elQ('port').style.visibility='visible';
}
for(const b of [play,elQ('restart'),slider])b.addEventListener(b===slider?'input':'click',leaveQuiz);
let index=0;
elQ('guess').onclick=()=>{
 leaveQuiz();running=false;
 const current=data.samples.findLastIndex(s=>s.time_s<=t)
 index=current>0&&current<data.samples.length-1&&current!==index?current:index%16+1;
 const row=data.samples[index];t=row.time_s;paint();
 elQ('port').style.visibility='hidden';
 elQ('question').textContent=' 第 '+index+' 号采样 · 哪个端口值对应亮灯？';
 const code=parseInt(row.P0,16),hexQ=n=>'0x'+n.toString(16).toUpperCase().padStart(2,'0');
 for(const v of [code,255-code,255].sort((x,y)=>x-y)){
  const b=document.createElement('button');b.textContent=hexQ(v);b.onclick=()=>{
   elQ('verdict').textContent=v===code?'正确 · CSV 索引 '+index+'，states '+row.states+'，P0 = '+row.P0+'。只有对应位为 0。':'再看低电平点亮，亮灯对应的那一位应为 0。';
   if(v===code)elQ('port').style.visibility='visible';
  };elQ('choices').append(b)
 }
};
</script></html>'''
(P/'index.html').write_text(html.replace('__DATA__',payload).replace('<a href="../firmware/led_chaser.hex" download>测试程序 HEX</a>','').replace('../firmware/simulator.log','../firmware/results.json').replace('Keil 日志','Keil 采样数据'),encoding='utf-8')
(P/'verification.json').write_text(json.dumps({'firmware_log_reconciled':True,'P0_sequence_pass':True,'time_range_s':[fw['step_interval_s_min'],fw['step_interval_s_max']],'original_electrical_checks':'FAIL','scope':'software simulation and one-way load model; not hardware validation'},ensure_ascii=False,indent=2),encoding='utf-8')
archive=SIM.parent/'AT89C51_仿真测试.zip'
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED) as z:
    for p in SIM.rglob('*'):
        if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('~'):
            z.write(p,p.relative_to(SIM.parent))
print(json.dumps({'html':str(P/'index.html'),'zip':str(archive),'samples':len(samples)},ensure_ascii=False))
