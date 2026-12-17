#include <REG51.H>

/* AT89C51, 12 MHz. P0 LEDs: active low; P3.0 LED: active high. */
sbit STATUS_LED = P3^0;
volatile unsigned char ticks;

void timer0_isr(void) interrupt 1
{
    TH0 = 0xFC;
    TL0 = 0x18;
    ++ticks;
}

static void wait_step(void)
{
    unsigned char start = ticks;
    while ((unsigned char)(ticks - start) < 200) { }
}

void main(void)
{
    unsigned char step = 0;
    unsigned char code patterns[] = {
        0xFE, 0xFD, 0xFB, 0xF7, 0xEF, 0xDF, 0xBF, 0x7F
    };
    P0 = 0xFF;
    STATUS_LED = 0;
    TMOD = (TMOD & 0xF0) | 1;
    TH0 = 0xFC;
    TL0 = 0x18;
    ET0 = 1;
    EA = 1;
    TR0 = 1;
    for (;;) {
        P0 = patterns[step];
        STATUS_LED = !STATUS_LED;
        wait_step();
        step = (step + 1) & 7;
    }
}
