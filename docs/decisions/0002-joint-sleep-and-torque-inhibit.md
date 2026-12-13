# ADR 0002: Joint-controller sleep and motor-bus safety partition

- **Status:** Accepted as the Rev A architecture baseline; implementation and safety validation pending.
- **Date:** 2026-12-13

## Context

Each joint controller needs low standby power while remaining wakeable over the 10BASE-T1S network. The selected candidate MAC-PHY, onsemi T30HM1TS2500, provides a VBAT-powered sleep/wake domain and an INH output intended to control external regulator enable inputs.

The robot also uses gravity-loaded joints and a shared nominal 48 V motor bus. Turning off the entire motor bus whenever a controller sleeps would add switching complexity and complicate wake-up and brake sequencing. Conversely, leaving the inverter enabled would create an unacceptable dependency on MCU/software state.

## Decision

1. Keep the nominal 48 V motor DC bus available during joint-controller sleep.
2. Provide a protected always-on VBAT branch to each T30HM1TS2500.
3. Use T30 INH to enable/disable the local low-voltage regulator(s); switch off the MCU and control electronics in Sleep as permitted by the datasheet.
4. Do not use the T30 VDD pin as an external load supply.
5. Use a separate hardwired safety chain to inhibit inverter torque production. Network wake and normal MCU software do not authorize torque.
6. Keep motor-energy isolation, emergency stop and protective-stop behavior independent of the AI host and normal network. Final components and architecture require a machine risk assessment.
7. Do not implement PoDL on the shared multidrop T1S pair in Rev A; use separate power conductors.

## Consequences

- Joint electronics can sleep while the motor bus remains available.
- The T30 wake domain requires its own protected always-on supply and careful power sequencing.
- Regenerative energy and bus overvoltage must be handled even when joint electronics are asleep.
- A faulted or sleeping controller must not leave its inverter capable of producing torque.
- A hardwired safety architecture adds components and validation effort but avoids making safety dependent on the network or AI software.
- T1S wake-up and PoDL must be treated separately; the chosen multidrop data topology will use separate power wiring in Rev A.

## Verification required

- Confirm exact T30 datasheet VBAT limits and transient ratings against the selected 48 V bus.
- Measure sleep current and verify local/bus wake at voltage and temperature extremes.
- Verify INH behavior during power-up, brownout, Sleep and fault conditions.
- Verify gate-driver torque inhibit independently of MCU firmware and T1S communication.
- Test controlled stop, emergency stop, brake engagement and regenerative bus behavior.
