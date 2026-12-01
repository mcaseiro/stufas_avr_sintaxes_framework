/* SPDX-License-Identifier: Apache-2.0 */
#include <avr/io.h>
#if !defined(__AVR_ATmega2560__) || SERIAL_DEBUG != 1 || DEBUG_WITH_MOCK_OBJECTS != 1
#error Diagnostic-only Mega2560
#endif
/* AVR-GCC ABI: call-clobbered registers only, no push/call/SP change.
 * Called after CRT and constructors, before SEI; scan after CLI.
 * Fill [__heap_start, live SP - 64), fixed address-dependent sentinel.
 * A return value of zero means invalid geometry. No arbitrary address input. */
.section .text.stufas_wm_paint,"ax",@progbits
.global stufas_wm_paint
.type stufas_wm_paint,@function
stufas_wm_paint:
    in r24, _SFR_IO_ADDR(SPL)
    in r25, _SFR_IO_ADDR(SPH)
    cpi r25, 0x22
    brsh 2f
    sbiw r24, 32
    brcs 2f
    sbiw r24, 32
    brcs 2f
    ldi r26, lo8(__heap_start)
    ldi r27, hi8(__heap_start)
    cpi r27, 2
    brlo 2f
    cp r26, r24
    cpc r27, r25
    brsh 2f
    ldi r19, 0xa5
1:  mov r18, r26
    eor r18, r19
    st X+, r18
    cp r26, r24
    cpc r27, r25
    brlo 1b
    ret
2:  clr r24
    clr r25
    ret
.size stufas_wm_paint, .-stufas_wm_paint
.section .text.stufas_wm_scan,"ax",@progbits
.global stufas_wm_scan
.type stufas_wm_scan,@function
stufas_wm_scan:
    /* Bound returned by paint, not a wire value. Revalidate against live SP. */
    in r20, _SFR_IO_ADDR(SPL)
    in r21, _SFR_IO_ADDR(SPH)
    cpi r21, 0x22
    brsh 4f
    cp r20, r24
    cpc r21, r25
    brlo 4f
    ldi r26, lo8(__heap_start)
    ldi r27, hi8(__heap_start)
    cpi r27, 2
    brlo 4f
    cp r26, r24
    cpc r27, r25
    brsh 4f
    ldi r19, 0xa5
3:  mov r18, r26
    eor r18, r19
    ld r20, X
    cp r18, r20
    brne 5f
    adiw r26, 1
    cp r26, r24
    cpc r27, r25
    brlo 3b
5:  movw r24, r26
    ret
4:  clr r24
    clr r25
    ret
.size stufas_wm_scan, .-stufas_wm_scan
