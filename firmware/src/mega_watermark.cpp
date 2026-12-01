// SPDX-License-Identifier: Apache-2.0
#include "stufas/watermark_workload.hpp"
#include <avr/io.h>
#include <avr/interrupt.h>
#include <avr/pgmspace.h>
#if !defined(__AVR_ATmega2560__) || F_CPU != 16000000UL
#error Diagnostic-only Mega2560 16 MHz
#endif
extern "C" uint16_t stufas_wm_paint();
extern "C" uint16_t stufas_wm_scan(uint16_t end);
extern "C" char __heap_start;
namespace {
stufas::ScheduledMock scheduler;
volatile uint32_t ticks=0;
// Reporting happens AFTER measurement and is not included in the watermark.
void send(uint8_t b) {
 for(uint32_t n=0;n<100000UL;++n) if(UCSR0A&_BV(UDRE0)) {UDR0=b;return;}
}
void text(const char* p) {for(uint8_t b;(b=pgm_read_byte(p++))!=0;)send(b);}
void hex16(uint16_t n) {
 for(uint8_t i=0;i<4;++i) {uint8_t d=n>>12;send(d<10?'0'+d:'A'+d-10);n<<=4;}
}
}
ISR(TIMER1_COMPA_vect) {++ticks;}
int main() {
 cli();
 // UART0 TX only. No incoming commands, physical GPIO, sensor buses, SD or network.
 UCSR0A=_BV(U2X0);UBRR0H=0;UBRR0L=16;UCSR0B=_BV(TXEN0);UCSR0C=_BV(UCSZ01)|_BV(UCSZ00);
 const uint16_t end=stufas_wm_paint();
 const uint16_t bottom=reinterpret_cast<uint16_t>(&__heap_start);
 bool ok=end>bottom && static_cast<uint16_t>(end-bottom)>=256;
 uint16_t completed=0;
 if(ok) {
  TCCR1A=0;TCCR1B=0;TCNT1=0;OCR1A=249;TIFR1=_BV(OCF1A);
  TIMSK1=_BV(OCIE1A);TCCR1B=_BV(WGM12)|_BV(CS11)|_BV(CS10);sei();
  for(;completed<128;++completed) if(!stufas::diagnostic::cycle(scheduler,0xffff0000UL+static_cast<uint32_t>(completed)*700000UL)) {ok=false;break;}
 }
 cli();TCCR1B=0;TIMSK1=0;
 const uint32_t elapsed_ticks=ticks;
 const uint16_t first=ok?stufas_wm_scan(end):0;
 const bool valid=ok && first>=bottom && first<=end;
 const uint16_t painted=valid?end-bottom:0;
 const uint16_t untouched=valid?first-bottom:0;
 // At least 256 bytes of low sentinel must remain; this is not a proof of headroom.
 ok=valid && untouched>=256 && completed==128 && elapsed_ticks>=2 && elapsed_ticks<=65535UL;
 text(PSTR("STUFAS-WM1 "));hex16(painted);send(' ');hex16(untouched);send(' ');
 hex16(completed);send(' ');hex16(elapsed_ticks<=65535UL?static_cast<uint16_t>(elapsed_ticks):0);
 send(' ');send(ok?'1':'0');send('\n');
 for(;;) {} // Deliberate one-shot diagnostic, reset to repeat. No active outputs.
}
