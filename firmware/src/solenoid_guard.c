/*
  SPDX-License-Identifier: GPL-3.0-or-later
  Copyright (c) 2026 Simon Gerlach

  solenoid_guard.c  —  Time limit for the pen-lift solenoid
  ----------------------------------------------------------
  The coil overheats when it stays energized. The G-code switches it off, but
  only if it arrives: when the USB connection is lost with the pen up, no M5
  comes. This guard switches the coil off by itself after
  SOLENOID_MAX_ON_SECONDS without a break.

  How it works: the PWM timer for D11 (Timer2) overflows about 977 times per
  second. GRBL does not use that interrupt, so the guard counts in it while
  the PWM output is on and starts again at zero as soon as it is off (M5).
  It runs in every GRBL state, also in feed hold and alarm. The GRBL submodule
  stays untouched.

  Afterwards the pen is down although GRBL still thinks it is up. The next
  M5 / M3 of the plot works as usual.
*/

#include <avr/interrupt.h>
#include "../grbl/grbl/grbl.h"

// Longest pen-up move: the length of an A4 sheet at 3000 mm/min, about 6 s.
#ifndef SOLENOID_MAX_ON_SECONDS
#define SOLENOID_MAX_ON_SECONDS 15
#endif

// Fast PWM, prescaler 64 (SPINDLE_TCCRB_INIT_MASK in cpu_map.h), 256 steps
#define OVERFLOWS_PER_SECOND (F_CPU / 64UL / 256UL)
#define MAX_OVERFLOWS (SOLENOID_MAX_ON_SECONDS * OVERFLOWS_PER_SECOND)

#if MAX_OVERFLOWS > 65535
#error "SOLENOID_MAX_ON_SECONDS is too long for the 16-bit counter"
#endif

void solenoid_guard_init(void)
{
    TIMSK2 |= (1 << TOIE2);
}

ISR(TIMER2_OVF_vect)
{
    static uint16_t on_time = 0;

    if (!(SPINDLE_TCCRA_REGISTER & (1 << SPINDLE_COMB_BIT)))
    {
        on_time = 0;
    }
    else if (++on_time >= MAX_OVERFLOWS)
    {
        spindle_stop();
        on_time = 0;
    }
}
