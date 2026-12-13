# Joint controller

Custom RI-series motor controller PCB — requirements and design not yet frozen.

Planned design topics:
- three-phase inverter and gate drive;
- phase-current and DC-bus sensing;
- rotor feedback (encoder plus optional Hall inputs);
- independent output encoder interface;
- motor and board temperature sensing;
- hardware overcurrent, undervoltage and overvoltage handling;
- watchdog, fault latch and hardware enable;
- brake driver/interface where fitted;
- communications and power connectors.

Do not select MOSFET voltage/current ratings or current-sense topology until the bus, motor variant, peak current, braking energy and thermal constraints are defined.
