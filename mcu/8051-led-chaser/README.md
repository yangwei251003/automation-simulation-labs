# AT89C51 LED Chaser Lab

一个把 **C 固件、可编辑原理图、真实指令仿真采样与 LED 负载模型** 放在一起的课堂学习工程。保留照片电路重建稿和增加 P3.0 指示灯的完整稿；两份固件分别执行有限两轮和持续循环，不能相互覆盖。

![由本项目原理图导出的完整电路](proteus_delivery/circuit/完整电路图.png)

![由真实采样与负载模型生成的波形](simulation/report/led_waveforms.png)

**状态：软件仿真示例可运行，实板未验证。** [在线回放](https://yangwei251003.github.io/automation-simulation-labs/mcu/8051-led-chaser/simulation/report/) 是实际 Keil 采样记录的可交互回放，不是在浏览器中仿真 MCU，也没有完成 Proteus 集成仿真。

## 最简体验与环境

在线回放无需安装。查看源码需普通文本编辑器，查看可编辑原理图需 KiCad 10。原工程本来使用 KiCad，本轮保留格式，不将其伪称为嘉立创工程或 PCB 制造文件。

重新执行固件需 Windows、合法安装且可用的 Keil C51/uVision（含 S8051 软件仿真器）。工具、注册文件、SDK、硬件调试器均不随包。默认程序位置为 C:/Keil_v5/UV4/UV4.exe；不同位置先设置环境变量（PowerShell）：

```powershell
$env:KEIL_UV4 = 'D:/MyTools/Keil/UV4/UV4.exe'
cd simulation/firmware
./run_simulation.ps1
```

脚本只启动 Simulator 目标，不连接或烧录真实硬件。有限两轮结果写入 results.json、p0_trace.csv；日志和编译产物留在本机。持续循环版本：

```powershell
cd ../../proteus_delivery/firmware
./run_simulation.ps1
cd ..
python verify.py
```

verify.py同时检查该目录现有网络表与新生成的17个端口采样。它不等于重新进行ERC、验证任意编辑后的原理图或完成Proteus仿真。

## 负载模型与报告

需要 Python 3.12、requirements.txt 和自己安装的 ngspice 共享库；本次实测 ngspice46 Windows DLL，库文件不上传。请将 NGSPICE_LIBRARY 指向自己的合法安装文件：

```powershell
python -m venv .venv
./.venv/Scripts/Activate.ps1
pip install -r requirements.txt
$env:NGSPICE_LIBRARY = 'D:/MyTools/ngspice/ngspice.dll'
cd simulation/analog
python run_analog.py
python run_trace_load.py
cd ../report
python make_charts.py
python build_report.py
```

需要先生成有限两轮的 Keil 采样。模型只把端口逻辑作为**单向理想夹位激励**，没有晶振起振、芯片晶体管过载或模拟反馈。现有导出图不代表实物已经点亮。

原图120Ω参数被保留用于教学对照：模型在VOL=0.45V假设下单路需求约20.85mA，超过程序采用的数据手册端口约束；1.5kΩ仅为模型对照，不是已经实板验收的替换方案。原复位电路也保留供电上升时间相关的失败情况。完整条件见 simulation/report/仿真说明.md。

## 结构与重新生成

- build_replica.py：生成原图重建稿及自定义符号；AT89C51_电路复刻/ 保存可编辑源、原网络表与说明。
- finish_replica.py：检查既有网络表/ERC并裁剪导出图；先用KiCad导出所需SVG、PDF、netlist.xml、erc.json，再运行。它不应被当作无前置步骤的整体EDA工具。
- proteus_delivery/build_complete.py：生成带P3.0指示灯的稿件；make_edif.py保留实验性EDIF转换代码，导入试验不完整，不承诺原生Proteus可运行工程。
- simulation/firmware、analog、report：有限固件、负载脚本与交互报告。
- proteus_delivery/firmware：持续流水灯固件，P0低电平亮、P3.0高电平亮。

技术栈：8051 C / Keil 工程、Python/NumPy/Matplotlib、ngspice C接口、KiCad原理图与自定义符号、静态HTML/JavaScript。

## 验证、许可与计划

2026-10-26公开副本重跑：有限固件构建0错误0警告，18个采样序列通过；持续固件17个采样通过，26元件/23网络断言通过；ngspice原电流/复位负载与1.5kΩ对照重新生成，16个点亮区间与Keil一致。旧ERC保留26个悬空脚和2个电源驱动提示，不冒称本轮重新ERC或零错误。

自有代码/符号与文档采用MIT。参考电路照片来源未独立确认，因此照片不上传；这是学习重建稿，不声称原创发明。Microchip数据手册只提供[官方链接](https://ww1.microchip.com/downloads/en/devicedoc/doc0265.pdf)，Keil、KiCad、ngspice、Python依赖保留各自许可，不能按根MIT授权它们。详见 THIRD_PARTY_NOTICES.md。

后续：核实原始图授权和器件参数、修订电气方案、完成正式EDA检查与实板测试。原目录还含其他未归档材料，当前不列为整目录可删除项。更新见 CHANGELOG.md。
