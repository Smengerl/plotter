/*
  SPDX-License-Identifier: GPL-3.0-or-later
  Copyright (c) 2026 Simon Gerlach

  TC2 – Endstop Test
  ==================
  Standalone Arduino sketch – NO GRBL required.
  Flash with:  pio run -e tc2_endstops -t upload

  Purpose
  -------
  This machine has TWO optical endstops, BOTH on the X axis: X_MIN on the
  X_LIMIT pin (D9) and X_MAX on the Y_LIMIT pin (D10). Y has no endstop.
  The sketch checks that the right one fires at each end. The operator
  confirms which physical end was reached.

  Sequence
  --------
    1. Operator centres the carriage. Sketch checks both pins read "clear".
    2. Drive slowly toward X_MIN until a switch fires; stop; back off.
       It has to be D9. Operator confirms: front/left end?
    3. Drive slowly toward X_MAX until a switch fires; stop; back off.
       It has to be D10. Operator confirms: back/right end?
    4. PASS / FAIL.

  Pins (CNC Shield v3 on Arduino Uno)
  ------------------------------------
    D2  – X_STEP   (X_STEP_BIT)
    D5  – X_DIR    (X_DIRECTION_BIT)
    D8  – ENABLE   (STEPPERS_DISABLE_BIT, active LOW)
    D9  – X_MIN    (X_LIMIT_BIT)
    D10 – X_MAX    (Y_LIMIT_BIT)

  Endstop polarity
  ----------------
  The seller of the listed modules states LOW = beam clear, HIGH = blocked.
  The pull-ups are on, as in GRBL: a module that is not connected reads HIGH,
  that means "triggered". If the idle check below reports HIGH with the
  carriage centred and both modules connected, your modules are the other way
  round: invert TRIGGERED_LEVEL here AND set GRBL `$5=0`
  (see electronics.md → Endstops).
*/

#include <Arduino.h>
#include "../plotter_pins.h" // pin numbers derived from GRBL cpu_map.h

// ── Config ────────────────────────────────────────────────────────────────
static constexpr int TRIGGERED_LEVEL = HIGH;     // optical: HIGH = beam blocked
static constexpr uint16_t STEP_DELAY_US = 800;   // slow creep toward the switch
static constexpr uint8_t STEP_PULSE_US = 10;
static constexpr uint32_t MAX_STEPS = 1500UL;    // safety limit (~300 mm @ 5 steps/mm)
static constexpr uint16_t BACKOFF_STEPS = 25;    // ~5 mm pull-off after a hit

// ── Helpers ───────────────────────────────────────────────────────────────
static bool isActive(int pin)
{
    return digitalRead(pin) == TRIGGERED_LEVEL;
}

// Pin of the endstop that is active, 0 if both are clear.
static int activeLimit()
{
    if (isActive(PIN_X_MIN))
        return PIN_X_MIN;
    if (isActive(PIN_X_MAX))
        return PIN_X_MAX;
    return 0;
}

static void printPin(int pin)
{
    Serial.print(pin == PIN_X_MIN ? F("X_MIN (D9)") : F("X_MAX (D10)"));
}

static void step(bool dirHigh)
{
    digitalWrite(PIN_X_DIR, dirHigh ? HIGH : LOW);
    delayMicroseconds(5);
    digitalWrite(PIN_X_STEP, HIGH);
    delayMicroseconds(STEP_PULSE_US);
    digitalWrite(PIN_X_STEP, LOW);
    delayMicroseconds(STEP_DELAY_US);
}

static void waitForEnter(const char *prompt)
{
    Serial.println();
    Serial.print(F(">>> "));
    Serial.println(prompt);
    Serial.println(F("    Press ENTER to continue..."));
    while (true)
    {
        if (Serial.available())
        {
            char c = Serial.read();
            if (c == '\n' || c == '\r')
                break;
        }
    }
}

static bool askYesNo(const char *question)
{
    Serial.println();
    Serial.print(F(">>> "));
    Serial.println(question);
    Serial.println(F("    Type 'y' or 'n' and press ENTER."));
    String input = "";
    while (true)
    {
        if (Serial.available())
        {
            char c = Serial.read();
            if (c == '\n' || c == '\r')
            {
                input.trim();
                if (input.equalsIgnoreCase("y"))
                    return true;
                if (input.equalsIgnoreCase("n"))
                    return false;
                Serial.println(F("    Please type 'y' or 'n'."));
                input = "";
            }
            else
            {
                input += c;
            }
        }
    }
}

// Drive until one of the endstops goes active or maxSteps is reached.
static int driveUntilLimit(bool dirHigh, uint32_t maxSteps)
{
    for (uint32_t i = 0; i < maxSteps; i++)
    {
        if (activeLimit())
            break;
        step(dirHigh);
    }
    return activeLimit();
}

static void backOff(bool dirHigh)
{
    for (uint16_t i = 0; i < BACKOFF_STEPS; i++)
        step(dirHigh);
}

// Drive to one end, report which endstop fired and back off again.
static bool testEnd(bool dirHigh, int expectedPin, const char *question)
{
    Serial.print(F("\n[TC2] Driving toward "));
    printPin(expectedPin);
    Serial.println(dirHigh ? F(", DIR=HIGH...") : F(", DIR=LOW..."));

    int fired = driveUntilLimit(dirHigh, MAX_STEPS);
    if (!fired)
    {
        Serial.println(F("[TC2] WARNING: step limit reached, no trigger!"));
        return false;
    }
    Serial.print(F("[TC2] Stopped, fired: "));
    printPin(fired);
    Serial.println();
    backOff(!dirHigh); // move away from the switch

    if (fired != expectedPin)
        Serial.println(F("[TC2] ERROR: that is the other endstop."));
    bool endConfirmed = askYesNo(question);
    if (activeLimit())
    {
        Serial.println(F("[TC2] ERROR: still active after backing off."));
        return false;
    }
    return fired == expectedPin && endConfirmed;
}

// ── Setup / loop ──────────────────────────────────────────────────────────
void setup()
{
    Serial.begin(115200);
    while (!Serial)
    {
    }

    pinMode(PIN_X_STEP, OUTPUT);
    pinMode(PIN_X_DIR, OUTPUT);
    pinMode(PIN_ENABLE, OUTPUT);
    pinMode(PIN_X_MIN, INPUT_PULLUP); // as in GRBL: not connected = triggered
    pinMode(PIN_X_MAX, INPUT_PULLUP);
    digitalWrite(PIN_X_STEP, LOW);
    digitalWrite(PIN_X_DIR, LOW);
    digitalWrite(PIN_ENABLE, HIGH); // drivers disabled

    Serial.println(F("============================================"));
    Serial.println(F("  TC2 – Endstop Test  (X_MIN D9, X_MAX D10)"));
    Serial.println(F("============================================"));

    // ── Step 1: idle check ────────────────────────────────────────────────
    waitForEnter("Place the carriage roughly in the CENTRE of the X rail "
                 "(clear of both endstops).");

    Serial.print(F("\n[TC2] Idle: X_MIN (D9) = "));
    Serial.print(digitalRead(PIN_X_MIN) == HIGH ? F("HIGH") : F("LOW"));
    Serial.print(F(", X_MAX (D10) = "));
    Serial.println(digitalRead(PIN_X_MAX) == HIGH ? F("HIGH") : F("LOW"));
    bool idleOk = !activeLimit();
    if (!idleOk)
    {
        Serial.println(F("[TC2] ERROR: limit reads ACTIVE with the carriage centred."));
        Serial.println(F("  Either a switch is blocked or not connected, or the module"));
        Serial.println(F("  polarity is inverted (flip TRIGGERED_LEVEL and $5)."));
        Serial.println(F("  Test ABORTED."));
        return;
    }
    Serial.println(F("[TC2] Idle state OK (both clear)."));

    digitalWrite(PIN_ENABLE, LOW); // enable drivers
    delay(100);

    // ── Step 2: toward X_MIN ──────────────────────────────────────────────
    bool minCorrect = testEnd(/*dirHigh=*/false, PIN_X_MIN,
                              "Did the carriage stop at the FRONT/LEFT end (X_MIN)?");

    // ── Step 3: toward X_MAX ──────────────────────────────────────────────
    // Not if X_MIN is still active: the drive would stop at once.
    bool maxCorrect = !activeLimit() &&
                      testEnd(/*dirHigh=*/true, PIN_X_MAX,
                              "Did the carriage stop at the BACK/RIGHT end (X_MAX)?");

    digitalWrite(PIN_ENABLE, HIGH); // disable drivers

    // ── Result ───────────────────────────────────────────────────────────
    bool allPass = idleOk && minCorrect && maxCorrect;
    Serial.println(F("\n============================================"));
    Serial.print(F("  Idle open        : "));
    Serial.println(idleOk ? F("PASS") : F("FAIL"));
    Serial.print(F("  X_MIN end        : "));
    Serial.println(minCorrect ? F("PASS") : F("FAIL"));
    Serial.print(F("  X_MAX end        : "));
    Serial.println(maxCorrect ? F("PASS") : F("FAIL"));
    Serial.println(allPass ? F("\n  Overall: PASS") : F("\n  Overall: FAIL"));
    if (!allPass)
    {
        Serial.println(F("\n  Hints:"));
        Serial.println(F("  - No trigger at an end: check the 3-pin wiring (GND/5V/SIG)"));
        Serial.println(F("    and that the optical beam is actually blocked there."));
        Serial.println(F("  - The other endstop fired: X_MIN and X_MAX plugs swapped, or"));
        Serial.println(F("    the motor runs the wrong way round."));
    }
    Serial.println(F("============================================"));
}

void loop() {}
