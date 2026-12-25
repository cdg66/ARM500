#!/usr/bin/env python3
"""ARM-500 Rev B: joint load -> motor/drive electrical spec calculation.

Extends docs/calculations/preliminary_mechanical_loads_revA.md (Rev A + Addendum A).
Purpose: produce the numbers needed to (a) size the 3-phase driver stage and
(b) set the eFuse continuous/peak limits per joint branch.

Model chain per joint:
  tau_out = tau_gravity + (J_link + J_rotor*i^2*eta)*alpha      [N*m]
  tau_motor = tau_out / (i*eta)                                  [N*m]
  I_phase   = tau_motor / Kt                                     [A pk, FOC q-axis]
  P_mech    = tau_motor * omega_motor                            [W]
  P_cu      = 1.5 * I_phase^2 * R_ph                             [W]  (3-phase, R_ph=R_LL/2)
  I_dc_avg  = P_in / V_bus ,  P_in=(P_mech+P_cu)/eta_inv         [A]  (Vbus=48, eta_inv~0.95)

NOT a substitute for inverse dynamics / FEA / thermal design. Masses & ratios are
project assumptions until CAD mass properties exist.
Run: python3 joint_loads_revB.py
"""
V_BUS   = 48.0
ETA_RED = 0.65          # reducer efficiency assumption (Rev A)
ETA_INV = 0.95          # inverter+eFuse conduction/SW efficiency assumption
G       = 9.81

# ---- CubeMars published data ----------------------------------------------------
RO100 = dict(name="RO100 KV55 Std", T_rated=4.0, T_peak=12.0, I_rated=20.0, I_peak=62.0,
             Kt=0.20, R_LL=0.143, J_rotor=8.70e-4, mass=0.710)
RI50  = dict(name="RI50 KV100",     T_rated=0.58, T_peak=1.67, I_rated=1.67, I_peak=4.82,
             Kt=0.58/1.67, R_LL=None, J_rotor=None, mass=0.100)   # Kt=T_r/I_r; R_LL TBD datasheet

def drive_point(mot, tau_motor, omega_motor_rad_s):
    """Return (I_phase_pk, I_dc_avg, I_dc_worst) for a commanded torque/speed."""
    I_ph = tau_motor / mot["Kt"]
    p_mech = tau_motor * omega_motor_rad_s
    if mot["R_LL"]:
        p_cu = 1.5 * I_ph**2 * (mot["R_LL"] / 2.0)   # R_ph = R_LL/2
    else:
        p_cu = 0.0                                   # RI50 phase R unknown -> conservative omit
    p_in = (p_mech + p_cu) / ETA_INV
    i_dc = p_in / V_BUS
    # worst-case DC during transient accel at low speed: back-EMF ~ 0, full torque current
    return I_ph, i_dc

def joint_row(label, mot, tau_g, J_link, ratio, alpha, omega_out_deg_s):
    i, eta = ratio, ETA_RED
    J_ref = (mot["J_rotor"] or 0.0) * i*i * eta
    J_tot = J_link + J_ref
    tau_out = tau_g + J_tot * alpha
    tau_mot = tau_out / (i * eta)
    om_m = math.radians(omega_out_deg_s) * i
    I_ph, I_dc = drive_point(mot, tau_mot, om_m)
    pct_r = 100*tau_mot/mot["T_rated"]
    print(f"{label:14s} i={i:2d}:1 tau_out={tau_out:6.2f} N*m  tau_mot={tau_mot:5.2f} N*m "
          f"({pct_r:5.1f}% rated)  n_mot={om_m*60/(2*math.pi):6.0f} rpm  "
          f"I_phase={I_ph:5.1f} Apk  I_dc={I_dc:5.1f} A")
    return dict(joint=label, tau_out=tau_out, tau_mot=tau_mot, I_ph=I_ph, I_dc=I_dc,
                n_mot=om_m*60/(2*math.pi), pct_rated=pct_r)

import math
print("="*100)
print("J2 shoulder sweep (Rev A loads: tau_g=19.58 N*m, J_link=0.953 kg*m^2, alpha=2 rad/s^2)")
print("  RO100 KV55 candidate, output speed 60 deg/s")
rows=[]
for i in (10, 12, 16, 20, 24):
    rows.append(joint_row("J2/RO100", RO100, 19.58, 0.953, i, 2.0, 60))

print("-"*100)
print("J1 base yaw (estimate from Rev A mass table: sum m*r^2 about base axis, r~0.15 m mean)")
J_yaw = 4.925*0.15**2 + 0.8*0.10**2          # crude; MUST be replaced by CAD inertia tensor
for i in (10, 12, 16):
    joint_row("J1/RO100", RO100, 0.0, J_yaw, i, 3.0, 90)   # no gravity moment on yaw axis

print("-"*100)
print("J3 elbow (Rev A: tau_g=9.37 N*m, J=0.2845 kg*m^2, alpha=2 rad/s^2, RI50 baseline)")
for i in (30, 40, 50):
    joint_row("J3/RI50", RI50, 9.37, 0.2845, i, 2.0, 90)

print("-"*100)
print("J4-J6 wrist (illustrative distal masses; RI50 baseline)")
joint_row("J4/RI50 roll", RI50, 0.0, 0.020, 9,  5.0, 180)
joint_row("J5/RI50 pitch", RI50, 1.2, 0.030, 16, 4.0, 120)
joint_row("J6/RI50 roll", RI50, 0.0, 0.010, 9,  5.0, 180)

print("="*100)
print("Motor envelope limits (published):")
print(f"  RO100: rated {RO100['T_rated']} N*m / {RO100['I_rated']} A dc ; peak {RO100['T_peak']} N*m / {RO100['I_peak']} A dc")
print(f"  RI50 : rated {RI50['T_rated']} N*m / {RI50['I_rated']} A dc ; peak {RI50['T_peak']} N*m / {RI50['I_peak']} A dc")
print()
print("Torque-limit cross-check: I_phase at rated/peak torque")
for m in (RO100, RI50):
    print(f"  {m['name']}: I(T_rated)={m['T_rated']/m['Kt']:5.1f} Apk, I(T_peak)={m['T_peak']/m['Kt']:5.1f} Apk")

# ============================================================================================
# eFuse branch sizing: 2 x TPS16851 (20 A class) in parallel per RO100 branch  [Rev B.1]
# -------------------------------------------------------------------------------------------
# Rationale (see joint_loads_revB.md section 5): the CubeMars DC rating for one RO100 is
# I_rated = 20 A continuous and I_peak = 62 A short-duty. A single 20 A-class TPS16851 cannot
# pass either point with margin, so each RO100 branch (J1, J2) uses TWO devices in TI's
# documented primary/secondary parallel configuration. Numbers below are the design targets
# to set ILIM / ITIMER and to check current sharing.
#   dVds = I * Rdson : max differential between the two channels over the whole load range;
#   ballast LR drops ~1-2% of V_BUS at full branch current -> dominates mismatch, target <10%.
Rdson_nom_moh = 7.0     # placeholder: REPLACE with measured production spread (lot sample)
I_branch_cont = RO100["I_rated"]          # 20 A continuous per RO100 branch
I_branch_peak = RO100["I_peak"]           # 62 A short-duty transient per branch
n_par         = 2
k_match       = 0.30                      # allowed share mismatch factor after ballast
LR_ballast    = 0.010                     # intentional series ballast per channel [Ohm]

dVds_spread_V = I_branch_cont * (Rdson_nom_moh*1e-3) * k_match      # worst-case dVds @ cont.
dI_share_A    = dVds_spread_V / (2*LR_ballast + 2*Rdson_nom_moh*1e-3)  # induced share error
share_hi_pct  = 100*(0.5 + 0.5*dI_share_A/I_branch_cont*n_par/2*2)/1  # simplified below
share_hi_A    = I_branch_cont/2 + dI_share_A/2
ILIM_per_dev  = 12.0                      # per-device: 2x12 = 24 A > 20 A rated + 20% margin
ILIM_check    = f"per-dev {ILIM_per_dev:.0f} A -> branch {ILIM_per_dev*n_par:.0f} A"
t_62A_allow_s = 1.0                       # SOA allowance for 31 A/dev vs 20 A class -- CONFIRM w/ TI
print("\n[eFuse] 2x TPS16851 parallel per RO100 branch (J1, J2):")
print(f"  branch continuous {I_branch_cont:.0f} A -> {I_branch_cont/n_par:.0f} A/dev nominal")
print(f"  branch peak {I_branch_peak:.0f} A -> {I_branch_peak/n_par:.0f} A/dev (SOA time {t_62A_allow_s}s assumed)")
print(f"  ILIM proposal: {ILIM_check}")
print(f"  ballast {LR_ballast*1e3:.1f} mOhm/channel; share worst-case ~{share_hi_A:.1f} A/dev "
      f"(mismatch {dI_share_A:.1f} A from {dVds_spread_V:.0f} mV dVds spread)")
print(f"  RI50 branches J3-J6: single device, ILIM 3-5 A (unchanged)")
