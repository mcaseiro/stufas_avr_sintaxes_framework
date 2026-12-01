// SPDX-License-Identifier: Apache-2.0
#include "stufas/scheduled_mock.hpp"
#include <avr/io.h>
#include <avr/interrupt.h>
#include <util/atomic.h>
#if F_CPU != 16000000UL
#error Only 16 MHz Mega2560 bench profile defined
#endif
namespace {
volatile uint32_t milliseconds=0;
stufas::ScheduledMock scheduler;
uint32_t now() { uint32_t value; ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { value=milliseconds; } return value; }
}
ISR(TIMER1_COMPA_vect) { ++milliseconds; }
int main() {
 // UART0 and timer only. No GPIO, sensor buses, network or SD.
 UCSR0A=_BV(U2X0); UBRR0H=0; UBRR0L=16;
 UCSR0B=_BV(RXEN0)|_BV(TXEN0); UCSR0C=_BV(UCSZ01)|_BV(UCSZ00);
 TCCR1A=0; TCCR1B=0; TCNT1=0; OCR1A=249; TIFR1=_BV(OCF1A);
 TIMSK1=_BV(OCIE1A); TCCR1B=_BV(WGM12)|_BV(CS11)|_BV(CS10); sei();
 for (;;) {
  const uint32_t t=now(); scheduler.tick(t);
  if(UCSR0A&_BV(RXC0)) {
   const uint8_t status=UCSR0A; const uint8_t b=UDR0;
   if(status&(_BV(FE0)|_BV(DOR0)|_BV(UPE0))) scheduler.abort(t);
   else scheduler.feed(b,t);
  }
  uint8_t b;
  if((UCSR0A&_BV(UDRE0)) && scheduler.next_byte(b)) UDR0=b;
 }
}
