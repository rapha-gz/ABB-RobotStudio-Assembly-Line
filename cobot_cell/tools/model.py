"""Calculations of the report: loads, safety distances, contact limits, economic study and risk factors.
The simulated values come from measured.json. The rest are assumptions or data with a reference, all in the report.

python model.py     prints the results
"""
import json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
_m = os.path.join(HERE, 'measured.json')
MEAS = json.load(open(_m))

# --- loads (flange frame, m, kg, kg m2)
TOOL = dict(m=1.14, z=0.065, x=0.0, J=(0.00274, 0.00245, 0.00125))
PART = dict(m=0.25, z=0.152 + 0.085, x=0.001, J=(0.00086, 0.00214, 0.00133))
def load_check(parts):
    m = sum(p['m'] for p in parts); z = sum(p['m'] * p['z'] for p in parts) / m; x = sum(p['m'] * p['x'] for p in parts) / m
    J = [sum(p['J'][k] + p['m'] * ((p['z'] - z) ** 2 if k < 2 else 0) for p in parts) for k in range(3)]
    L = abs(x)
    ja5 = m * ((z + 0.101) ** 2 + (L + 0.08) ** 2) + max(J[0], J[1])     # ABB 3HAC077390-001 p.61
    ja6 = m * L ** 2 + J[2]
    return dict(m=m, z=z, L=L, J=J, ja5=ja5, ja6=ja6, u5=ja5 / 0.35, u6=ja6 / 0.10)
LOAD_EMPTY = load_check([TOOL]); LOAD_FULL = load_check([TOOL, PART])
# Load diagram of the CRB 15000-5/0.95 digitised from ABB 3HAC077390-001 p.55: mass -> [(L, Z), ...] in m
LD = {1.5: [(0, .310), (.107, .306), (.217, .296), (.240, 0)], 2.0: [(0, .247), (.05, .247), (.10, .244), (.179, .236), (.197, 0)],
      2.5: [(0, .204), (.045, .204), (.152, .195), (.168, 0)], 3.0: [(0, .173), (.04, .173), (.134, .165), (.147, 0)],
      3.5: [(0, .149), (.036, .149), (.119, .142), (.131, 0)], 4.0: [(0, .130), (.038, .129), (.106, .125), (.118, 0)],
      5.0: [(0, .0997), (.091, .095), (.108, 0)], 5.2: [(0, .063), (.021, .063), (.086, .057), (.096, 0)]}
GRIP_N = 40; MU = 0.3; ACC = 5.0
GRIP_REQ = PART['m'] * (9.81 + ACC) / (2 * MU)          # force per finger needed at the worst acceleration
GRIP_SF = GRIP_N / GRIP_REQ

# --- SSM, ISO/TS 15066 eq. (1) with C from ISO 13855
VH = 1.6; T_SCAN = 0.070; T_CTRL = 0.024; T_STOP = 0.35; H_FIELD = 0.20; Z_TOL = 0.065; R_HAZ = 0.70
R_RED, R_YEL = 2.75, 3.80; T_SLOW = 0.65
def separation(vr, ts=T_STOP):
    tr = T_SCAN + T_CTRL; sh = VH * (tr + ts); sr = vr * tr; ss = vr * ts; c = 1.2 - 0.4 * H_FIELD
    return dict(vr=vr, Sh=sh, Sr=sr, Ss=ss, C=c, Z=Z_TOL, S=sh + sr + ss + c + Z_TOL)
SEP250 = separation(0.25); SEP1000 = separation(1.0)

# --- PFL: transient-contact speed limits
M_ROBOT = 28.0
def pfl_limit(k, mh, fqs, ml=LOAD_FULL['m']):
    mr = M_ROBOT / 2 + ml; mu = 1 / (1 / mh + 1 / mr); return 2 * fqs / math.sqrt(k * 1000 * mu)
BODY = [('Forefinger / hand', 75, 0.6, 140), ('Arm nerve', 40, 2, 160), ('Deltoid', 35, 40, 150), ('Sternum', 25, 40, 140)]
PFL = [(n, k, mh, f, pfl_limit(k, mh, f)) for n, k, mh, f in BODY]

# --- operator / robot time balance (s)
N = 3
T_INSPECT = 8.0                               # inspect + fold + carton, per shirt (assumption, used in the simulation: 24 s per batch)
T_TURN = 0.6; WALK = (4.20 - 1.10) / 1.2; T_LOAD = 3.2
OP_BATCH = N * T_INSPECT + 2 * T_TURN + 2 * WALK + T_LOAD
OP_SHIRT = OP_BATCH / N
T_PACK_MANUAL = 7.5                           # sort by size, walk to the box, place, count (assumption)
MAN_SHIRT = T_INSPECT + T_PACK_MANUAL
ROB_CYCLE = MEAS['robot_cycle']

# --- economics (EUR, excl. VAT)
WAGE = 25.72; SHIFTS = 2; DAYS = 220; HOURS = 8; OEE = 0.85
LINE_RATE = MEAS['line_rate_final']   # shirts/h delivered by the improved line (simulation)
CELL_RATE = 3600 / OP_SHIRT                    # one operator with the cobot
RATE = min(LINE_RATE, CELL_RATE)              # the slower of the two limits the output
def roi(shifts=SHIFTS, rate=None, t_manual=None, capex_f=1.0, quality=True):
    rate = rate or RATE; tm = t_manual or T_PACK_MANUAL
    hours = shifts * DAYS * HOURS; vol = rate * OEE * hours
    capex = [('Robot', 'ABB GoFa CRB 15000-5/0.95 with OmniCore C30', 33750), ('End effector', 'OnRobot 2FG7 gripper and quick changer', 4900),
             ('Software', 'RobotStudio Premium (1 year) and SafeMove options', 2500), ('Control cabinet', 'Safety relay/PLC, wiring, tower light, reset', 3200),
             ('Safety sensors', '2 x SICK nanoScan3 laser scanners', 8200), ('Mechanics', 'Bench, tray, box fixtures, floor marking', 2800)]
    integ = [('Engineering and design', 60, 45), ('Programming and simulation', 80, 45), ('Installation and commissioning', 60, 40), ('Risk assessment, validation and CE file', 50, 55), ('Operator and maintenance training', 24, 40)]
    cx = sum(c[2] for c in capex); ig = sum(h * r for _, h, r in integ); inv = (cx + ig) * capex_f
    kwh = 0.35 * hours * OEE; opex = [('Preventive maintenance', 1200), ('Fingertips and gripper wear', 300), ('Energy (0.35 kW, 0.15 EUR/kWh)', kwh * 0.15), ('Annual safety validation', 600), ('Refresher training', 400)]
    ox = sum(o[1] for o in opex)
    saved_s = tm - (OP_SHIRT - T_INSPECT); lab = vol * saved_s / 3600 * WAGE
    err = vol * (0.005 - 0.0005) * 3.0 if quality else 0.0
    net = lab + err - ox
    return dict(vol=vol, hours=hours, capex=capex, cx=cx, integ=integ, ig=ig, inv=inv, opex=opex, ox=ox, saved_s=saved_s, hours_saved=vol * saved_s / 3600, lab=lab, err=err, net=net, payback=inv / net if net > 0 else float('inf'),
                npv5=-inv + sum(net / 1.08 ** k for k in range(1, 6)), roi5=(5 * net - inv) / inv)
ROI = roi()
FENCED = [('Mesh fence, 12 m x 2 m at 180 EUR/m', 2160), ('Interlocked gate with guard locking', 1400), ('Light curtain at the hand-over opening', 2600), ('Transfer conveyor or shuttle through the fence', 6500)]

# --- risk assessment, Pilz method: PHR = DPH x PO x PA x FE
def band(p):
    return 'Negligible' if p <= 10.5 else 'Very low' if p <= 20.5 else 'Low' if p <= 45.5 else 'Significant' if p <= 160.5 else 'High' if p <= 500.5 else 'Very high'
R = lambda n, title, typ, sub, loc, target, act, desc, r0, m1, r1, w1, m2, r2, w2, std, sf: dict(no=n, title=title, type=typ, sub=sub, loc=loc, target=target, act=act, desc=desc, r0=r0, m1=m1, r1=r1, w1=w1, m2=m2, r2=r2, w2=w2, std=std, sf=sf)
RISKS = [
 R(1, 'Arm or gripper hits the operator at the tray', 'Mechanical', 'Impact / transient contact', 'Shared tray, front of the bench', 'Hand, forearm, chest', 'Operator loads three cartons while the robot moves at 1 m/s',
   'In the initial version the robot does not detect people. The operator enters the working area once per batch, so a free impact is likely.', (3, 4, 2.5, 5),
   'Layout: boxes at 60 to 156 deg, tray at the front, so the robot does not cross the operator side when it packs. Last 245 mm of every approach vertical and limited to 400 mm/s.', (3, 2.5, 2.5, 5), 'PO 4 to 2.5: fewer crossing paths. Severity is unchanged at 1 m/s.',
   'Speed and separation monitoring: two laser scanners, 25 % speed at 3.80 m and protective stop at 2.75 m. SafeMove Tool Speed Supervision at 250 mm/s in the yellow zone.', (0.5, 0.05, 2.5, 5), 'PO to 0.05: the robot stands still when the operator can reach it. DPH to 0.5: at 250 mm/s any contact stays below the TS 15066 limits.',
   'ISO/TS 15066 5.5.4; ISO 13855', 'SSM protective stop (SS2/SOS) and TSP, PL d Cat. 3'),
 R(2, 'Hand trapped between carton and tray or box wall', 'Mechanical', 'Crushing / quasi-static clamping', 'Tray slots and shipping boxes', 'Hand, fingers', 'Operator corrects a carton while the robot descends',
   'Vertical descent towards a rigid surface: the hand cannot move away once it is clamped.', (3, 4, 5, 5),
   'Cartons are held 185 mm above the base, which leaves more than 100 mm free under the fingers. Tray guides are 50 mm high and open at both ends. The carton is the only part that enters the box.', (3, 2.5, 5, 5), 'PO 4 to 2.5: free space according to ISO 13854. The hand still cannot escape a clamping.',
   'SSM stop at 2.75 m. Backup: GoFa collision detection with SafeMove stand-still supervision. Rule: cartons are only corrected when the tower light is red.', (0.5, 0.05, 5, 5), 'PO to 0.05: no motion with a person at the tray. DPH to 0.5: torque limits release the clamping.',
   'ISO 13854 (EN 349); ISO/TS 15066', 'Protective stop and SST, PL d Cat. 3'),
 R(3, 'Fingers pinched by the gripper', 'Mechanical', 'Pinching / shearing', 'OnRobot 2FG7 fingers', 'Fingers', 'Operator touches a carton while the gripper closes',
   'The 2FG7 can close with up to 140 N at 450 mm/s, enough to break a finger bone in the worst case.', (3, 2.5, 2.5, 5),
   'Grip force set to 40 N (safety factor %.1f for a 0.25 kg carton). Opening limited to 46 mm for a 36 mm carton: 5 mm per side, less than a finger.' % GRIP_SF, (0.25, 1.25, 2.5, 5), 'DPH 3 to 0.25: 40 N is far below the 140 N finger limit. PO 2.5 to 1.25: no room for a finger.',
   'The gripper only closes at the pick point with the red zone free. Signal diGripped is monitored with a 2 s time-out.', (0.25, 0.05, 2.5, 5), 'PO to 0.05: nobody is present when the gripper closes.',
   'ISO/TR 20218-1; ISO/TS 15066 Table A.2', 'Protective stop, PL d Cat. 3'),
 R(4, 'Cut or puncture with fingertips or carton edges', 'Mechanical', 'Penetration by sharp edges or points', 'Gripper fingertips, carton corners', 'Hand, forearm', 'Loading the tray, cleaning the gripper',
   'Aluminium fingertips and cardboard edges can scratch or cut the skin.', (0.5, 4, 2.5, 5),
   'Fingertips with 5 mm radius and TPU cover. Cartons handled by their flat faces.', (0.25, 1.25, 2.5, 5), 'DPH 0.5 to 0.25: only a scratch is possible. PO 4 to 1.25: no exposed edges.',
   'Light cut-resistant gloves (EN 388) and a cleaning procedure with the robot stopped.', (0.25, 1.25, 0.75, 3), 'PA 2.5 to 0.75: static edges, easy to avoid. FE 5 to 3: only daily cleaning is left.',
   'ISO 12100 6.2.2.1; EN 388', 'Not required (inherent design)'),
 R(5, 'Carton falls or is thrown during the transfer', 'Mechanical', 'Falling or flying items', 'Path from tray to boxes', 'Head, feet', 'Operator walks near the bench',
   'A carton of 0.25 kg can be lost at 1 m/s and 1.1 m height because of a power cut or a poor grip.', (0.5, 2.5, 5, 5),
   'The 2FG7 is self-locking and keeps the grip without power. AccSet 80,80 limits the acceleration. Grip checked by diGripped before the lift.', (0.5, 1.25, 5, 5), 'PO 2.5 to 1.25: the grip is mechanical and it is checked.',
   'SSM keeps people 2.75 m away while the robot carries a carton. The path stays above the bench.', (0.25, 0.05, 5, 5), 'PO to 0.05: nobody is within reach of a lost carton. DPH to 0.25: it lands on the bench.',
   'ISO 10218-2; ISO 12100', 'Protective stop, PL d Cat. 3'),
 R(6, 'Sleeve, hair or fabric caught by the arm', 'Mechanical', 'Entanglement / shearing', 'Joints 2 to 5 and gripper cable', 'Hand, arm, neck', 'Operator handles textiles next to the moving arm',
   'Loose clothes, hair or a shirt can be caught between links or by the gripper cable.', (3, 2.5, 2.5, 5),
   'GoFa links without pinch points and with internal cables. The gripper cable is fixed to the arm in a smooth sleeve. Shirts reach the robot only inside cartons.', (3, 1.25, 2.5, 5), 'PO 2.5 to 1.25: no loose cable and no loose fabric near the arm.',
   'SSM stop, close-fitting work clothes, hair tied back, no lanyards.', (0.5, 0.05, 2.5, 5), 'PO to 0.05: the arm does not move near people. DPH to 0.5: limited joint torque.',
   'ISO 12100 6.2.2; ISO 10218-1', 'Protective stop, PL d Cat. 3'),
 R(7, 'Operator hit by an IRB 1300 when changing a basket', 'Mechanical', 'Crushing / impact, industrial robot', 'EmberyLine robots L, M and S', 'Head, upper body', 'Entering the line to remove a full basket',
   'The three IRB 1300 are not collaborative and the original station had no guards. Shirts must be taken out several times per hour.', (25, 4, 2.5, 4),
   'Perimeter fence 2.0 m high outside the robot envelope. A counter in RAPID stops the robot at home after 12 shirts, so entries are planned.', (25, 1.25, 2.5, 3), 'PO 4 to 1.25: a fixed guard prevents accidental access. FE 4 to 3: one planned entry per basket.',
   'Interlocked gate with guard locking. It opens only with the robots stopped at home, and the reset is outside with full view of the line. Personal padlock during the change.', (25, 0.05, 2.5, 3), 'PO to 0.05: access and motion exclude each other.',
   'ISO 14119; ISO 14120; ISO 13857; ISO 10218-2', 'Interlocking guard, PL d Cat. 3'),
 R(8, 'Unexpected restart or wrong safety configuration', 'Control system', 'Failure of the safety function', 'Whole cobot cell', 'Hand, upper body', 'Operator hidden behind the bench, or parameters changed after maintenance',
   'The robot resumes by itself when the field is free. A blind spot or a wrong field set could start motion next to a person.', (3, 2.5, 5, 5),
   'Two scanners in opposite corners remove the blind side of the bench. The tower light shows the state from everywhere.', (3, 1.25, 5, 5), 'PO 2.5 to 1.25: no blind spots.',
   'SafeMove configuration locked by user rights and checksum, validated and signed after every change. Restart only when both fields are free. Field test at every shift start.', (3, 0.05, 2.5, 5), 'PO to 0.05: dual channel with diagnostics. PA 5 to 2.5: the light warns before motion.',
   'ISO 13849-1/-2; ISO 14118', 'All safety functions, PL d Cat. 3'),
 R(9, 'Fast joint motion near a singularity', 'Mechanical', 'Unexpected speed of the elbow or wrist', 'Joints 4 to 6', 'Arm, head', 'Programming, hand guiding or a new carton format',
   'Near the wrist singularity a slow TCP motion needs a very fast joint motion, which the operator does not expect.', (3, 2.5, 5, 3),
   'Pick and place poses with |J5| above %.0f deg along the whole cycle, checked in simulation. The transfers are joint moves (MoveJ).' % MEAS['j5_min'], (3, 1.25, 5, 3), 'PO 2.5 to 1.25: the path never comes close to J5 = 0.',
   'SafeMove Axis Speed Supervision, manual mode limited to 250 mm/s with the three-position enabling device, trained programmers.', (3, 0.05, 2.5, 3), 'PO to 0.05: overspeed causes a stop. PA 5 to 2.5: reduced speed in manual mode.',
   'ISO 10218-1; ISO 12100', 'ASP and enabling device, PL d Cat. 3'),
 R(10, 'Repetitive sorting and lifting', 'Ergonomic', 'Repetitive movement, posture', 'Manual packing station', 'Shoulder, wrist, back', 'Sorting and packing every shirt by hand',
   'Without the cobot one person sorts, turns and bends for every carton of the shift.', (0.5, 4, 2.5, 5),
   'The cobot takes over sorting, transfer and packing. Tray at 0.72 m and bench at 0.90 m.', (0.5, 1.25, 2.5, 5), 'PO 4 to 1.25: the repetitive arm movement disappears.',
   'Job rotation every two hours and height-adjustable inspection bench.', (0.25, 1.25, 0.75, 5), 'DPH 0.5 to 0.25 and PA to 0.75: the operator can change posture and pace.',
   'ISO 11228-3; EN 1005-5', 'Not required'),
]
for r in RISKS:
    for k in ('r0', 'r1', 'r2'):
        p = 1
        for f in r[k]: p *= f
        r['p' + k[1]] = p; r['b' + k[1]] = band(p)

if __name__ == '__main__':
    f = lambda d: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in d.items()}
    print('LOAD empty', f(LOAD_EMPTY)); print('LOAD full', f(LOAD_FULL)); print('grip req %.1f N, SF %.1f' % (GRIP_REQ, GRIP_SF))
    print('SEP', f(SEP250), 'from J1 %.2f' % (SEP250['S'] + R_HAZ), '| yellow >= %.2f' % (R_RED + VH * T_SLOW))
    print('SEP1000', f(SEP1000))
    for p in PFL: print('PFL', p[0], round(p[4], 3))
    print('operator %.1f s/batch %.1f s/shirt, manual %.1f' % (OP_BATCH, OP_SHIRT, MAN_SHIRT))
    for s in (1, 2, 3):
        r = roi(s); print(s, 'shifts vol %.0f inv %.0f (cx %.0f ig %.0f) opex %.0f lab %.0f err %.0f net %.0f payback %.2f npv5 %.0f roi5 %.0f%%' % (r['vol'], r['inv'], r['cx'], r['ig'], r['ox'], r['lab'], r['err'], r['net'], r['payback'], r['npv5'], 100 * r['roi5']))
    for r in RISKS: print(r['no'], r['title'][:45], '%.1f %s | %.1f %s | %.2f %s' % (r['p0'], r['b0'], r['p1'], r['b1'], r['p2'], r['b2']))
