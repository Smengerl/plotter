/*
  SPDX-License-Identifier: GPL-3.0-or-later
  Copyright (c) 2026 Simon Gerlach

  solenoid_guard.c  —  Current and time limit for the pen-lift solenoid
  ----------------------------------------------------------------------
  The coil overheats when it stays energized. The G-code reduces the current
  and switches it off, but only if it is right and if it arrives: when the USB
  connection is lost with the pen up, no M5 comes. This guard therefore

    1. reduces the PWM to SOLENOID_HOLD_PERCENT after SOLENOID_FULL_MS. That
       is enough to hold the plunger once it is pulled in completely.
    2. switches the coil off after SOLENOID_MAX_ON_SECONDS without a break.

  How it works: the PWM timer for D11 (Timer2) overflows about 977 times per
  second. GRBL does not use that interrupt, so the guard counts in it while
  the PWM output is on and starts again at zero as soon as it is off (M5).
  It runs in every GRBL state, also in feed hold and alarm. The GRBL submodule
  stays untouched.

  After step 2 the pen is down although GRBL still thinks it is up. The next
  M5 / M3 of the plot works as usual.
*/

#include <avr/interrupt.h>
#include "../grbl/grbl/grbl.h"

// Full current, to pull the plunger in
#ifndef SOLENOID_FULL_MS
#define SOLENOID_FULL_MS 500
#endif

// Holding current. Same value as S350 in pipeline/configs/grbl_a4_pen.toml
#ifndef SOLENOID_HOLD_PERCENT
#define SOLENOID_HOLD_PERCENT 35
#endif

// Longest pen-up move: the length of an A4 sheet at 3000 mm/min, about 6 s
#ifndef SOLENOID_MAX_ON_SECONDS
#define SOLENOID_MAX_ON_SECONDS 8
#endif

#if SOLENOID_FULL_MS > 3000 || SOLENOID_MAX_ON_SECONDS > 8
#error "Solenoid: at most 3 s with full current and 8 s in all"
#endif

// Fast PWM, prescaler 64 (SPINDLE_TCCRB_INIT_MASK in cpu_map.h), 256 steps
#define OVERFLOWS_PER_SECOND (F_CPU / 64UL / 256UL)
#define FULL_OVERFLOWS (SOLENOID_FULL_MS * OVERFLOWS_PER_SECOND / 1000UL)
#define MAX_OVERFLOWS (SOLENOID_MAX_ON_SECONDS * OVERFLOWS_PER_SECOND)
#define HOLD_PWM (SPINDLE_PWM_MAX_VALUE * SOLENOID_HOLD_PERCENT / 100)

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
    else if (on_time >= FULL_OVERFLOWS && SPINDLE_OCR_REGISTER > HOLD_PWM)
    {
        SPINDLE_OCR_REGISTER = HOLD_PWM;
    }
}
