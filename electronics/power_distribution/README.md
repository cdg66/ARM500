# Power distribution

## Rev A direction

- Shared nominal 48 V motor DC bus, provisional.
- **Selected motor-branch eFuse: TI TPS16851AVMAR, one device per motor controller (six total).**
- Each eFuse is in series between the shared motor bus and its individual joint-controller DC input; it is not a single arm-level eFuse.
- Keep the motor bus available while joint control electronics sleep.
- Provide a separately protected always-on VBAT branch to each onsemi T30HM1TS2500.
- Use each T30 INH output to control the enable input(s) of that joint's low-voltage regulator(s).
- Use separate conductors for motor power and the T30 always-on supply; do not put PoDL on the shared multidrop 10BASE-T1S pair in Rev A.
- Provide an independent hardwired torque-inhibit / safety path for all motor inverters.

## Per-joint power domains

1. **Motor bus:** 48 V nominal candidate, remains present during controller sleep. Each joint motor-controller branch is protected by one TI TPS16851AVMAR eFuse.
2. **Always-on wake domain:** protected VBAT to the T30 MAC-PHY. This domain remains alive in Sleep.
3. **Switched control domain:** local regulator rails enabled by T30 INH. Includes MCU, motor-control logic, encoder interfaces and T30 VCC/VIO where allowed by the datasheet sequence.
4. **Torque-enable domain:** independent hardwired safety permissive to the gate-driver/inverter. It must default to torque inhibited and must not be controlled solely by the T30, MCU or network.

## TPS16851AVMAR implementation requirements

- Use one device per motor-controller DC input, six devices total.
- Set the adjustable current limit and transient timer only after measuring or calculating the motor controller's DC-input current under continuous load, acceleration, current limiting, startup and fault conditions. Do not equate motor phase current directly with 48 V bus current.
- Verify input/output capacitance and inrush against the eFuse startup and timer behavior.
- Validate the fast-trip and overload response against legitimate controller transients and the branch wiring's safe current.
- Check device dissipation, thermal-pad connection, copper area, vias and enclosure temperature using the actual PCB stack-up.
- Confirm reverse-current/regenerative behavior with the inverter and DC-bus energy-management design. The eFuse is not a regenerative-energy sink or bus clamp.
- Keep the eFuse fault response separate from the independent hardwired torque-inhibit and emergency-stop architecture.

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
- Finalize TPS16851AVMAR current-limit and timer settings from motor-controller DC-input measurements.
- Validate TPS16851AVMAR thermal layout and reverse-current behavior.
- Select branch wiring, connectors and any supplementary fuse coordination.
- Select regulator topology and verify INH electrical compatibility.
- Calculate joint peak/continuous power, simultaneous bus loading and cable voltage drop.
- Design regenerative-energy handling and bus discharge/isolation.
- Define safety contactor / energy-isolation and gate-driver inhibit architecture from risk assessment.
