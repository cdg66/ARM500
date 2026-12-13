# Power distribution

## Rev A direction

- Shared nominal 48 V motor DC bus, provisional.
- Keep the motor bus available while joint control electronics sleep.
- Provide a separately protected always-on VBAT branch to each onsemi T30HM1TS2500.
- Use each T30 INH output to control the enable input(s) of that joint's low-voltage regulator(s).
- Use separate conductors for motor power and the T30 always-on supply; do not put PoDL on the shared multidrop 10BASE-T1S pair in Rev A.
- Provide an independent hardwired torque-inhibit / safety path for all motor inverters.

## Per-joint power domains

1. **Motor bus:** 48 V nominal candidate, remains present during controller sleep. Each branch requires appropriate overcurrent protection and fault isolation.
2. **Always-on wake domain:** protected VBAT to the T30 MAC-PHY. This domain remains alive in Sleep.
3. **Switched control domain:** local regulator rails enabled by T30 INH. Includes MCU, motor-control logic, encoder interfaces and T30 VCC/VIO where allowed by the datasheet sequence.
4. **Torque-enable domain:** independent hardwired safety permissive to the gate-driver/inverter. It must default to torque inhibited and must not be controlled solely by the T30, MCU or network.

## Design cautions

- Confirm the exact T30HM1TS2500 datasheet revision and VBAT operating/absolute maximum limits before connecting a 48 V-derived rail. Include bus transients, regeneration, inductive wiring and load dump-like events in the protection design.
- INH is a high-side switch to VBAT intended to control regulator enable inputs; it is not a power rail for the control electronics.
- The T30 VDD output is not intended to supply external devices or passive loads.
- Determine whether the low-voltage regulator enable pins tolerate the full VBAT level. If not, use a suitable interface/level-shifting transistor stage.
- Define branch fuse/current limiting, reverse-polarity protection, transient suppression, filtering, connector sequencing and ground strategy.
- Ensure motor-bus overvoltage is controlled during regenerative braking and when a joint controller is asleep.
- Do not claim a safety rating until the complete safety architecture is risk-assessed and validated.

## PoDL

No PoDL on the shared multidrop T1S pair in Rev A. Use separate power conductors. Any later attempt to power the multidrop segment over the data pair is a custom engineering project and must not be assumed compliant with point-to-point PoDL implementations.

## Open design tasks

- Confirm nominal/minimum/maximum motor-bus voltage and transient envelope.
- Confirm T30 VBAT operating limits from the exact datasheet revision.
- Select branch protection and filtering.
- Select regulator topology and verify INH electrical compatibility.
- Calculate joint peak/continuous power, simultaneous bus loading and cable voltage drop.
- Design regenerative-energy handling and bus discharge/isolation.
- Define safety contactor / energy-isolation and gate-driver inhibit architecture from risk assessment.
