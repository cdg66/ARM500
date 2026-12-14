# ADR 0003: Motor-controller branch eFuse selection

- **Status:** Accepted as the Rev A component selection; electrical configuration and validation pending.
- **Date:** 2026-12-13

## Context

The ARM-500 uses a shared nominal 48 V motor DC bus and six independent joint motor controllers. Each motor-controller input requires individual branch protection and fault isolation. The selected branch device must be evaluated against the actual DC-input current profile, inrush, wiring, thermal conditions and regenerative-braking behavior.

## Decision

Select the **Texas Instruments TPS16851AVMAR** eFuse for each motor-controller DC input.

- Use one TPS16851AVMAR per motor-controller branch, six devices total.
- Place each device between the shared 48 V motor DC bus and its corresponding motor controller.
- Do not use a single eFuse as the only protection for the entire arm.
- Keep the eFuse's current-limit and transient-timer settings open until the motor controller's DC-input current profile and startup behavior are measured or calculated.
- Provide appropriate fault/current-monitor reporting to the joint controller.
- The eFuse is not a safety-rated torque-disable, emergency-stop or regenerative-energy absorption device.

## Verification required before schematic/layout freeze

1. Confirm the exact TPS16851AVMAR datasheet revision, operating limits, pin configuration and recommended layout.
2. Establish continuous and transient 48 V DC-input current for each motor controller. Do not substitute motor phase current for DC-bus current.
3. Select ILIM and ITIMER values that tolerate legitimate acceleration/startup transients while protecting the branch wiring and device.
4. Verify input/output capacitance, inrush, startup sequencing and fault behavior.
5. Calculate conduction and transient losses using the actual current profile, PCB copper, thermal vias and enclosure temperature.
6. Verify reverse-current behavior with the inverter's regenerative-braking topology and ensure a safe energy path remains available.
7. Coordinate branch eFuse protection with upstream supply protection, connector ratings and cable ampacity.

## Consequences

- Each joint has independent electronic branch protection and can report its own branch fault.
- Six devices are required, increasing component count and PCB area.
- The 48 V bus and braking-energy management must remain safe during normal regeneration, faults and controller sleep.
- Final current-limit, timer, thermal and reverse-current validation remains an explicit Rev A design task.
