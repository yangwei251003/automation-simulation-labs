# Proteus 仿真导入清单

当前目录中的 KiCad 原理图不能直接作为 Proteus ISIS 工程打开。Proteus 的原理图工程使用 `.pdsprj` 项目文件和其中的 `.dsn` 设计文件；Proteus 手册也将 DSN 作为 ISIS 的设计文件格式。[Proteus ISIS 手册](https://www.ele.uva.es/~jesman/BigSeti/ftp/Cajon_Desastre/Software-Manuales/EBook-%20Proteus%20Manual.pdf)

## 在 Proteus 中新建工程

1. 新建一个 ISIS 工程，例如 `AT89C51_LED_Chaser`。
2. 放置 `AT89C51`（40 脚 DIP）。
3. 放置 `CRYSTAL`，设置为 **12 MHz**；在两端各接 `C1=30 pF`、`C2=30 pF` 到 GND。
4. 放置复位网络：`SW-PUSH`、`C3=10 uF`、`R1=200 ohm`，连接到 U1 的 `RST`（9 脚）。为保证上电复位在仿真中稳定，建议把 R1 改为 `10 kΩ`；若要严格复刻照片则保留 `200 Ω`，并使用按键手动复位。
5. 将 `EA/VPP`（31 脚）接 `VCC`；接入 `VCC=5 V` 和 GND。
6. 放置一个 8 路电阻阵列 `RP1=10 kΩ`，公共端接 VCC，分别接 U1 的 P0.0–P0.7（39–32 脚）。
7. 放置 8 个黄色 LED（D8–D15）和串联电阻。LED 阳极接 VCC，阴极经电阻接 P0.0–P0.7。照片中的电阻为约 `120 Ω`（R11、R13–R19）；该值会使 AT89C51 单个 P0 灯电流约 20.9 mA，超过单脚建议值。建议实际仿真使用 `1.5 kΩ`，单灯约 2.2 mA。

## 加载程序并运行

1. 双击 U1，在 **Program File** 中选择本目录下的 [`led_chaser.hex`](../simulation/firmware/led_chaser.hex)。
2. 将 MCU 的 **Clock Frequency** 设置为 `12 MHz`。
3. 点击运行按钮。P0 应按 `FE → FD → FB → F7 → EF → DF → BF → 7F` 循环变化，对应 8 个低电平有效的流水灯依次点亮。

可直接使用的程序文件：

- [`led_chaser.hex`](../simulation/firmware/led_chaser.hex)
- [`led_chaser.c`](../simulation/firmware/led_chaser.c)
- [`仿真说明.md`](../simulation/report/仿真说明.md)

## 参数核对

| 项目 | 照片复刻值 | 推荐仿真值 |
|---|---:|---:|
| 电源 | 5 V | 5 V |
| 晶振 | 未标注 | 12 MHz |
| C1、C2 | 30 pF | 30 pF |
| 复位电容 C3 | 10 uF | 10 uF |
| R1 | 200 Ω | 10 kΩ（稳定上电复位） |
| P0 上拉 RP1 | 10 kΩ | 10 kΩ |
| LED 限流 | 120 Ω | 1.5 kΩ（保护 P0） |

