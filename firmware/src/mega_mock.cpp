// SPDX-License-Identifier: Apache-2.0
#include "stufas/mock.hpp"
#include <avr/io.h>
#include <avr/interrupt.h>
#include <util/atomic.h>
#ifndef F_CPU
#error F_CPU required
#endif
#if F_CPU != 16000000UL
#error Only 16 MHz Mega2560 bench profile defined
#endif
namespace {
volatile uint32_t milliseconds=0;
stufas::MockAppliance appliance;
stufas::SerialFrame frame(appliance);
uint32_t now() { uint32_t value; ATOMIC_BLOCK(ATOMIC_RESTORESTATE) { value=milliseconds; } return value; }
void send(uint8_t b) { while(!(UCSR0A & _BV(UDRE0))) {} UDR0=b; }
}
ISR(TIMER1_COMPA_vect) { ++milliseconds; }
int main() {
 // UART0 only. No sensor buses, SD, network, PWM or actuator GPIO initialization.
 UCSR0A=_BV(U2X0); UBRR0H=0; UBRR0L=16; // 115200 nominal at 16 MHz, double speed
 UCSR0B=_BV(RXEN0)|_BV(TXEN0); UCSR0C=_BV(UCSZ01)|_BV(UCSZ00);
 TCCR1A=0; TCCR1B=0; TCNT1=0; OCR1A=249; TIFR1=_BV(OCF1A);
 TIMSK1=_BV(OCIE1A); TCCR1B=_BV(WGM12)|_BV(CS11)|_BV(CS10); sei();
 for (;;) {
   uint32_t t=now(); frame.tick(t,send);
   if(UCSR0A&_BV(RXC0)) {
     const uint8_t status=UCSR0A; const uint8_t b=UDR0;
     // Bad UART data must not complete a request. Force idle recovery.
     if(status&(_BV(FE0)|_BV(DOR0)|_BV(UPE0))) { frame.abort(t,send); }
     else frame.feed(b,t,send);
   }
 }
}
