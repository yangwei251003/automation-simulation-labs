#include <reg51.h>

/************************ 硬件与常量定义 ************************/
// 共阳数码管段码表 0~9 （a段对应最低位，dp小数点未使用）
unsigned char code seg_table[] = {0xC0, 0xF9, 0xA4, 0xB0, 0x99, 
                                   0x92, 0x82, 0xF8, 0x80, 0x90};

sbit key_add = P1^0;   // 计数增加按键：按下=低电平，松开=高电平
sbit key_clr = P1^1;   // 清零按键：按下=低电平，松开=高电平

unsigned char count = 0; // 计数变量，范围 0~99

/************************ 延时函数 ************************/
// 延时约 ms 毫秒（12MHz晶振下近似值，可根据实际晶振调整）
void delay_ms(unsigned int ms)
{
    unsigned int i, j;
    for(i = ms; i > 0; i--)
        for(j = 120; j > 0; j--);
}

/************************ 主函数 ************************/
void main(void)
{
    unsigned char clear_samples = 0, repeat = 0, add_samples = 0;
    while (1) {
        if (!key_clr) {
            /* Reset takes priority even while ADD is held. */
            if (clear_samples < 2 && ++clear_samples == 2) count = 0;
            repeat = add_samples = 0;
        } else {
            clear_samples = 0;
            if (key_add) {
                repeat = add_samples = 0;
            } else if (repeat) {
                repeat--;
            } else if (++add_samples >= 2) {
                if (++count == 100) count = 0;
                repeat = 9;
                add_samples = 1;
            }
        }
        P0 = seg_table[count / 10];
        P2 = seg_table[count % 10];
        delay_ms(10);
    }
}
