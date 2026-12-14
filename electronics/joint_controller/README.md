# Joint controller

Custom RI-series motor controller PCB — requirements and design not yet frozen.

## Motor-bus branch protection

- **Selected Rev A eFuse:** Texas Instruments TPS16851AVMAR.
- Install one independent eFuse per motor controller (six devices across the six-axis arm); do not use one eFuse for the entire arm.
- Place the eFuse in series between the shared nominal 48 V motor DC bus and that joint's motor-controller DC input.
- Keep the eFuse's adjustable current limit and transient timer configurable from the final electrical design; do not freeze their resistor values until the motor controller's DC-input current profile, startup capacitance and wiring are characterized.
- Route and report each branch's fault and current-monitoring signals to the local MCU where appropriate.
- Validate thermal performance, PCB copper/thermal-pad layout, fault response, startup/inrush behavior, and coordination with upstream branch wiring and fusing against the TI datasheet.
- The eFuse is branch protection, not a safety-rated torque-disable or emergency-stop function.
- Confirm reverse-current behavior with the inverter's regenerative-braking path. Do not allow eFuse operation to leave regenerated energy without a controlled path to the DC bus/braking-energy system.

## Communications

- Candidate MAC-PHY: onsemi T30HM1TS2500, using its SPI host interface.
- Network direction: 10BASE-T1S (IEEE 802.3cg) Single Pair Ethernet.
- Multidrop half-duplex operation with PLCA enabled is the baseline to evaluate.
- Provide a unique configurable PLCA node ID.
- Application protocol and message schema are separate decisions; Ethernet/IP is the transport foundation.
- Local FOC/current/torque loops must remain on the joint controller, independent of network timing.
- Implement command timeout, watchdog, fault reporting and a hardware-safe disable path.
- Validate the TC6 driver, MCU SPI/DMA behavior, wake-up sequence, PLCA configuration and EMC layout.

## Power states

### Always-on domain

- Keep a protected VBAT supply connected to the T30HM1TS2500 while the joint controller is asleep.
- For the provisional 48 V motor bus architecture, derive the T30 VBAT branch from the bus only after verifying the exact datasheet operating limits and transient environment.
- Provide branch fuse/current limiting, reverse-polarity protection and surge/transient protection as required by the final system.
- Keep only the T30 VBAT wake domain and any required passive protection alive during Sleep.

### Switched domain

- Use T30 INH to control the enable input(s) of the local low-voltage regulator(s).
- Switch off the MCU, motor-control logic, encoder interfaces and T30 VCC/VIO as permitted by the datasheet sleep sequence.
- Do not use the T30 VDD output to power external loads.
- INH is a regulator-enable control signal; do not use it to power the 3.3 V rail directly.
- After wake, wait for regulator startup, T30 boot and MCU initialization; verify sensors and faults before accepting commands.

### Torque inhibit and safety

- The 48 V motor bus remains available during controller sleep in the baseline architecture.
- Use an independent hardwired safety chain to inhibit the gate drivers / torque production. The default state must be torque inhibited.
- Network wake, MCU GPIO, normal application software and T30 INH are not safety functions.
- Any emergency stop, protective stop, fault latch, brake release and motor-energy isolation must be designed from a machine risk assessment. Do not claim a safety integrity level or safety rating without a compliant design and validation.
- For gravity-loaded J2/J3, evaluate normally-engaged brakes. The controller must not shut down until the arm is in a permitted state and the brakes are confirmed engaged, where confirmation is required by the safety concept.

## Motor-control hardware

Planned design topics:
- three-phase inverter and gate drive;
- phase-current and DC-bus sensing;
- rotor feedback (encoder plus optional Hall inputs);
- independent output encoder interface;
- motor and board temperature sensing;
- hardware overcurrent, undervoltage and overvoltage handling;
- watchdog, fault latch and hardware enable;
- brake driver/interface and brake-state feedback where fitted;
- T30 VBAT always-on branch and INH-controlled regulator enables;
- 10BASE-T1S interface, bus protection and network connector(s);
- motor-bus eFuse branch and local power conversion.

Do not select inverter MOSFET voltage/current ratings or current-sense topology until the bus, motor variant, peak current, braking energy and thermal constraints are defined. Validate the 10BASE-T1S topology, termination and EMC against the chosen transceiver reference design.

## Bring-up sequence to implement

1. Confirm the motor DC bus, branch-eFuse state and hardware torque-inhibit state.
2. Power the T30 VBAT domain; verify standby/sleep behavior.
3. Apply a valid local or bus wake event; verify INH and switched regulator startup.
4. Verify T30 VCC/VIO, IRQ and SPI communication.
5. Initialize MCU, rotor encoder, output encoder, current sensing and temperature sensing.
6. Run diagnostics and confirm no latched faults.
7. Permit torque only after an independent safety permissive and explicit motion enable.
8. On shutdown, stop motion, engage brakes if required, inhibit torque, then request T30 Sleep and verify the switched rails collapse.
