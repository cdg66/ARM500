# Joint controller

Custom RI-series motor controller PCB — requirements and design not yet frozen.

## Communications

- Network direction: 10BASE-T1S (IEEE 802.3cg) Single Pair Ethernet.
- Multidrop half-duplex operation with PLCA enabled is the baseline to evaluate.
- Select a PHY or SPI MAC-PHY based on the MCU, pin budget, driver availability and reference designs.
- Provide a unique configurable PLCA node ID.
- Application protocol and message schema are separate decisions; Ethernet/IP is the transport foundation.
- Local FOC/current/torque loops must remain on the joint controller, independent of network timing.
- Implement command timeout, watchdog, fault reporting and a hardware-safe disable path.

## Motor-control hardware

Planned design topics:
- three-phase inverter and gate drive;
- phase-current and DC-bus sensing;
- rotor feedback (encoder plus optional Hall inputs);
- independent output encoder interface;
- motor and board temperature sensing;
- hardware overcurrent, undervoltage and overvoltage handling;
- watchdog, fault latch and hardware enable;
- brake driver/interface where fitted;
- 10BASE-T1S interface, bus protection and network connector(s);
- power connectors and local power conversion.

Do not select MOSFET voltage/current ratings or current-sense topology until the bus, motor variant, peak current, braking energy and thermal constraints are defined. Validate the 10BASE-T1S topology, termination and EMC against the chosen transceiver reference design.
