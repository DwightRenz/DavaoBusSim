import pygame
import random
import math
import sys

# DC Bus Simulator v2.1
# Objective: simulate Davao City bus routes R102/R103 and analyze passenger flow,
# boarding efficiency, average wait time, queue growth, and vehicle occupancy.
# Controls: SPACE=Start/Pause, R=Reset, S=Statistics, 1-4=Sim Speed, mouse click button support.

# ── INIT ──────────────────────────────────────────────────────────────────────
pygame.init()
W, H = 1440, 860
screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
pygame.display.set_caption("DC Bus Simulator  v2.1  —  Davao City")
clock = pygame.time.Clock()
FPS = 60
BUS_CAPACITY = 95
 
# ── FONTS ─────────────────────────────────────────────────────────────────────
def F(sz, bold=False): return pygame.font.SysFont("segoeui", sz, bold=bold)
f9=F(9); f10=F(10); f11=F(11); f12=F(12); f13=F(13)
f14=F(14,True); f15=F(15,True); f16=F(16,True)
f18=F(18,True); f20=F(20,True); f22=F(22,True); f26=F(26,True)
 
# ── PALETTE ───────────────────────────────────────────────────────────────────
BG      = (13,  17,  23)
PANEL   = (22,  27,  34)
CARD    = (28,  34,  42)
BORDER  = (48,  56,  70)
CYAN    = (88,  166, 255)
CYAN_D  = (40,  100, 180)
GREEN   = (63,  185, 80)
RED     = (248, 81,  73)
ORANGE  = (210, 153, 34)
YELLOW  = (227, 179, 65)
PURPLE  = (188, 140, 255)
TEAL    = (57,  211, 83)
GRAY    = (139, 148, 158)
LGRAY   = (201, 209, 217)
WHITE   = (230, 237, 243)
 
BUS_COLORS = [GREEN, YELLOW, PURPLE, ORANGE, TEAL]
 
# ── STOP HELPER ───────────────────────────────────────────────────────────────
# bpm = passengers arriving per MINUTE at this stop (realistic: 0.5 – 4.0)
# af  = fraction that alight each stop visit
def ST(n, bpm, af, hi=False, maj=False, strand=False):
    return dict(n=n, bpm=bpm, af=af, hi=hi, maj=maj, strand=strand)
 
# ── ROUTES ────────────────────────────────────────────────────────────────────
# bpm values calibrated so that over a full shift a busy stop accumulates
# ~20-45 passengers between bus visits (bus visits ~every 8-12 sim-minutes)
# High boarding: 2.5-4.0 ppm  |  Normal: 0.5-1.5 ppm
 
ROUTES = {
    "r103_am": {
        "label": "R103 · Toril – Red Cross Roxas",
        "time": "06:00 – 10:00", "shift": "AM", "dur": 240, "color": GREEN,
        "stops": [
            ST("Toril District Hall",        3.5, 0.03, True,  False, False),
            ST("Fusion GTH",                 0.7, 0.08),
            ST("Pepsi Dumoy",                0.6, 0.08),
            ST("Bago Aplaya",                0.8, 0.09),
            ST("Coastal Rd. Times Beach",    0.6, 0.09),
            ST("Ecoland Terminal",           1.0, 0.20, False, True),
            ST("Felcris Centrale",           0.9, 0.10, True),
            ST("Davao City Police Office",   0.8, 0.25, True,  True),
            ST("CM Recto Ave.",              0.8, 0.28, True,  True),
            ST("Red Cross Roxas",            0.5, 0.35, True,  True),
            ST("Artiaga Boulevard",          0.4, 0.08),
            ST("Felcris Centrale (ret)",     0.5, 0.08),
            ST("Yellow Fin Quimpo",          0.4, 0.09),
            ST("Coastal Rd. T. Beach (ret)", 0.4, 0.09),
            ST("Shell Bago Aplaya",          0.3, 0.22, False, True),
            ST("Iwha",                       0.3, 0.20, False, True),
            ST("GTH",                        0.2, 0.12),
        ],
    },
    "r102_am": {
        "label": "R102 · Toril – GE Torres",
        "time": "06:00 – 10:00", "shift": "AM", "dur": 240, "color": CYAN,
        "stops": [
            ST("Toril District Hall",        3.5, 0.03, True),
            ST("Fusion GTH",                 0.6, 0.08),
            ST("Pepsi Dumoy",                0.5, 0.08),
            ST("Bago Aplaya",                0.7, 0.09),
            ST("Gulf View",                  0.4, 0.08),
            ST("Jollibee Puan",              0.4, 0.09),
            ST("Coke Ulas",                  0.4, 0.08),
            ST("Ateneo Sr. High",            0.5, 0.08),
            ST("SPED Bangkal",               0.5, 0.09),
            ST("Tahimik Ave. Matina",        0.4, 0.09),
            ST("Matina Crossing",            0.5, 0.10),
            ST("Kawayan Drive",              0.4, 0.09),
            ST("DGT",                        0.3, 0.07),
            ST("Water Dist. Matina",         0.3, 0.07),
            ST("NCCC Maa",                   0.4, 0.09),
            ST("Ateneo Matina",              0.3, 0.38, False, True),
            ST("GE Torres",                  0.5, 0.18, True),
            ST("Yellow Fin Quimpo",          0.3, 0.09),
            ST("Coastal Rd. Times Beach",    0.3, 0.09),
            ST("Shell Bago Aplaya",          0.2, 0.22, False, True),
            ST("Iwha",                       0.2, 0.20, False, True),
            ST("GTH",                        0.2, 0.10),
        ],
    },
    "r102_pm": {
        "label": "R102 · Ecoland – GE Torres",
        "time": "16:00 – 22:00", "shift": "PM", "dur": 360, "color": CYAN,
        "stops": [
            ST("Ecoland Terminal",           2.2, 0.04, True),
            ST("GE Torres",                  2.5, 0.04, True),
            ST("UM Matina",                  2.2, 0.04, True),
            ST("Alorica Davao",              1.8, 0.02, False, False, True),
            ST("Shrine Hills Matina",        1.2, 0.02, False, False, True),
            ST("Kawayan Drive",              1.0, 0.02, False, False, True),
            ST("Matina Crossing",            0.5, 0.10),
            ST("Tahimik Ave.",               0.4, 0.09),
            ST("SPED Bangkal",               0.4, 0.09),
            ST("Shell Bangkal",              0.3, 0.35, False, True),
            ST("Coke Ulas",                  0.3, 0.08),
            ST("Mercury Puan",               0.3, 0.08),
            ST("Apo Golf",                   0.2, 0.08),
            ST("Shell Bago Aplaya",          0.2, 0.26, False, True),
            ST("Iwha",                       0.2, 0.24, False, True),
            ST("GTH",                        0.2, 0.10),
            ST("Toril District Hall",        0.4, 0.38, True,  True),
            ST("Fusion GTH",                 0.6, 0.08),
            ST("Pepsi Dumoy",                0.5, 0.08),
            ST("Bago Aplaya Crossing",       0.7, 0.09),
            ST("Coastal Rd. Times Beach",    0.3, 0.09),
        ],
    },
    "r103_pm": {
        "label": "R103 · Ecoland – Toril Loop",
        "time": "16:00 – 22:00", "shift": "PM", "dur": 360, "color": GREEN,
        "stops": [
            ST("Ecoland Terminal",           0.7, 0.04),
            ST("Felcris Centrale",           3.0, 0.04, True),
            ST("Davao City Police Office",   2.5, 0.04, True),
            ST("CM Recto Ave.",              2.2, 0.04, True),
            ST("Davao Light",                2.0, 0.04, True),
            ST("UM Bolton",                  1.6, 0.02, False, False, True),
            ST("Felcris Cent. (return)",     1.4, 0.02, False, False, True),
            ST("Yellow Fin Quimpo",          1.2, 0.02, False, False, True),
            ST("Coastal Rd. Times Beach",    1.0, 0.02, False, False, True),
            ST("Shell Bago Aplaya",          0.3, 0.28, False, True),
            ST("Iwha",                       0.3, 0.26, False, True),
            ST("GTH",                        0.2, 0.10),
            ST("Toril District Hall",        0.8, 0.40, True,  True),
            ST("Fusion GTH",                 0.6, 0.08),
            ST("Pepsi Dumoy",                0.5, 0.08),
            ST("Bago Aplaya Crossing",       0.7, 0.09),
            ST("Coastal Rd. Times Beach",    0.3, 0.09),
        ],
    },
}
 
ROUTE_MENU = [
    ("header", "PM SHIFT", ORANGE),
    ("r102_pm", "R102 · Ecoland – GE Torres",   "16:00 – 22:00"),
    ("r103_pm", "R103 · Ecoland – Toril Loop",  "16:00 – 22:00"),
]
 
DMM = {1: 0.65, 2: 1.0, 3: 1.5}
 
# FIX: spawn interval in sim-minutes; passengers arrive each sim-minute
SPAWN_INT  = 1.0    # every 1 sim-minute
BUS_SPEED  = 0.28   # stops per sim-second
 
# ── HELPERS ───────────────────────────────────────────────────────────────────
def hms(sim_time, shift):
    base = 6 * 60 if shift == "AM" else 16 * 60
    tot  = base + int(sim_time)
    return f"{(tot // 60) % 24:02d}:{tot % 60:02d}"
 
def stop_angles(n):
    return [math.pi * 1.5 + 2 * math.pi * i / n for i in range(n)]
 
def rrect(surf, color, rect, r=6, border=None, bw=1):
    pygame.draw.rect(surf, color, rect, border_radius=r)
    if border:
        pygame.draw.rect(surf, border, rect, bw, border_radius=r)
 
def txt(surf, font, text, color, x, y, anchor="tl"):
    s = font.render(str(text), True, color)
    r = s.get_rect()
    anchors = {
        "tl":"topleft","tc":"midtop","tr":"topright",
        "ml":"midleft","mc":"center","mr":"midright",
        "bl":"bottomleft","bc":"midbottom","br":"bottomright"
    }
    setattr(r, anchors.get(anchor, "topleft"), (x, y))
    surf.blit(s, r)
 
def blend(c1, c2, t):
    return tuple(int(c1[i] + (c2[i] - c1[i]) * t) for i in range(3))
 
# ── STATE ─────────────────────────────────────────────────────────────────────
active_key   = "r103_pm"
sim_running  = False
sim_time     = 0.0          # in sim-minutes
sim_speed    = 2.0
demand_lvl   = 2
spawn_t      = 0.0          # accumulates real dt * sim_speed
events            = []
stops_state       = []
buses             = []
show_popup        = False
show_stats        = False
stats             = {}
stats_history      = {}
event_log_offset    = 0
event_log_dragging = False
event_log_drag_y   = 0
event_log_thumb    = pygame.Rect(0, 0, 0, 0)
event_log_max_offset = 0

event_log_scroll_track = pygame.Rect(0, 0, 0, 0)
zoom_level   = 1.0
zoom_min     = 0.6
zoom_max     = 1.4
zoom_step    = 0.1
stats_zoom   = 1.0
stats_zoom_min = 0.7
stats_zoom_max = 1.2
stats_zoom_step = 0.1
stats_scroll = 0
stats_scroll_step = 40

MAX_BUSES = 5
 
def new_bus(offset=0):
    uid = ''.join(random.choices("ABCDEFGHJKLMNPQRSTUVWXYZ23456789", k=4))
    return {"pos": float(offset), "pax": 0, "id": uid}
 
def redistribute_buses():
    """Evenly space all buses around the ring, preserving their IDs and pax."""
    n_stops = len(ROUTES[active_key]["stops"])
    n_buses = len(buses)
    gap = n_stops / n_buses
    for i, bus in enumerate(buses):
        bus["pos"] = (gap * i) % n_stops
 
def add_event(level, msg):
    rd  = ROUTES[active_key]
    ts  = hms(sim_time, rd["shift"])
    col = {"INFO": GRAY, "BOARD": GREEN, "ALIGHT": ORANGE,
           "DONE": CYAN}.get(level, GRAY)
    events.insert(0, (ts, level, msg, col))
    del events[150:]
    if "events" in stats_history:
        stats_history["events"].insert(0, (ts, level, msg))
        del stats_history["events"][200:]
 
def reset_sim():
    global sim_running, sim_time, spawn_t, stops_state, buses
    global events, stats, stats_history, show_popup
    sim_running = False; sim_time = 0.0; spawn_t = 0.0
    events = []; show_popup = False
    rd = ROUTES[active_key]
    # FIX: initial queue is realistic 5-20 passengers, not 20-50
    stops_state = [
        {"queue": random.randint(5, 20), "alighted": 0, "boarded": 0}
        for _ in rd["stops"]
    ]
    buses = [new_bus(0)]
    # No redistribute needed for 1 bus
    stats = {"boarded": 0, "alighted": 0,
             "wait_sum": 0.0, "wait_n": 0, "occ_sum": 0.0, "occ_n": 0}
    stats_history = {
        "time": [],
        "total_pax": [],
        "boarded": [],
        "occ": [],
        "wait": [],
        "queue": [],
        "events": [],
    }
    global event_log_offset, event_log_dragging
    event_log_offset = 0
    event_log_dragging = False
    add_event("INFO", f"Initialized — {rd['label']} ({rd['time']})")
 
reset_sim()

# ── LAYOUT CONSTANTS ──────────────────────────────────────────────────────────
LP_W   = 230
RP_X   = 990
CX     = (LP_W + RP_X) // 2
CY     = 460
CR     = 270

def update_layout():
    global LP_W, RP_X, CX, CY, CR
    LP_W = max(220, min(320, int(W * 0.18)))
    RP_X = max(LP_W + 260, W - 360)
    CX = (LP_W + RP_X) // 2
    CY = max(220, H // 2)
    safe_radius = max(100, min((RP_X - LP_W) // 2 - 40, H // 2 - 80))
    CR = max(100, int(safe_radius / zoom_max))

update_layout()
 
BTNS = {}
 
# ── SIMULATION TICK ───────────────────────────────────────────────────────────
def sim_tick(dt):
    """dt is in sim-MINUTES (real_dt * sim_speed already applied)."""
    global sim_time, spawn_t
    rd    = ROUTES[active_key]
    stops = rd["stops"]
    n     = len(stops)
    dm    = DMM[demand_lvl]
 
    sim_time += dt
    spawn_t  += dt   # spawn_t now in sim-minutes too
 
    # FIX: spawn every sim-minute; bpm * elapsed_minutes gives correct arrivals
    if spawn_t >= SPAWN_INT:
        elapsed   = spawn_t           # sim-minutes elapsed since last spawn
        spawn_t   = 0.0
        for i, sd in enumerate(stops):
            # arrivals = passengers_per_minute * elapsed_minutes * demand
            arr = max(0, int(sd["bpm"] * elapsed * dm * random.uniform(0.75, 1.25)))
            stops_state[i]["queue"] += arr
 
    # Move each bus (BUS_SPEED is stops per sim-second → convert to sim-minutes)
    for b_idx, bus in enumerate(buses):
        old_idx = int(bus["pos"]) % n
        bus["pos"] += (BUS_SPEED / 60.0) * dt * 60   # keeps same feel
        new_idx = int(bus["pos"]) % n
 
        if new_idx != old_idx:
            stop = stops[new_idx]
            ss   = stops_state[new_idx]
            tag  = f" [{bus['id']}]" if len(buses) > 1 else ""
 
            # Alight
            al = min(bus["pax"],
                     int(bus["pax"] * stop["af"] * random.uniform(0.88, 1.12)))
            bus["pax"]   = max(0, bus["pax"] - al)
            ss["alighted"] += al
            stats["alighted"] += al
            if al > 0 and stop["maj"]:
                add_event("ALIGHT", f"{stop['n'][:22]}: {al} off{tag}")
 
            # Board passengers normally
            room = BUS_CAPACITY - bus["pax"]
            board = min(ss["queue"], max(0, room))
            bus["pax"] += board; ss["queue"] -= board
            ss["boarded"] += board; stats["boarded"] += board
            stats["wait_sum"] += board * max(
                0.3, ss["queue"] / max(1, stop["bpm"] * dm))
            stats["wait_n"] += board
            if board > 0 and (stop["hi"] or stop["bpm"] >= 2.0):
                add_event("BOARD",
                    f"{stop['n'][:20]}: +{board} on, {ss['queue']} waiting{tag}")
 
            stats["occ_sum"] += bus["pax"] / BUS_CAPACITY
            stats["occ_n"]   += 1

    if not stats_history["time"] or sim_time - stats_history["time"][-1] >= 1.0:
        total_pax = sum(b["pax"] for b in buses)
        occ = int((stats["occ_sum"] / stats["occ_n"]) * 100) if stats["occ_n"] else 0
        stats_history["time"].append(sim_time)
        stats_history["total_pax"].append(total_pax)
        stats_history["boarded"].append(stats["boarded"])
        stats_history["occ"].append(occ)
        stats_history["wait"].append(stats["wait_sum"] / stats["wait_n"] if stats["wait_n"] else 0.0)
        stats_history["queue"].append(sum(ss["queue"] for ss in stops_state))

# ── DRAW HELPERS ──────────────────────────────────────────────────────────────
def occ_color(pax, cap=BUS_CAPACITY):
    r = pax / cap
    if r > 0.93: return RED
    if r > 0.70: return ORANGE
    return GREEN
 
# ── DRAW LEFT PANEL ───────────────────────────────────────────────────────────
def draw_left():
    pygame.draw.rect(screen, PANEL, (0, 70, LP_W, H - 70))
    pygame.draw.line(screen, BORDER, (LP_W, 70), (LP_W, H), 1)
 
    y = 80
    txt(screen, f11, "ROUTE", GRAY, 12, y); y += 18
 
    for item in ROUTE_MENU:
        if item[0] == "header":
            txt(screen, f11, item[1], item[2], 12, y)
            y += 18; continue
        key, label, time_ = item
        is_act = (key == active_key)
        rc = ROUTES[key]["color"]
        bg = blend(CARD, rc, 0.08) if is_act else CARD
        bd = rc if is_act else BORDER
        r  = pygame.Rect(8, y, LP_W - 16, 46)
        rrect(screen, bg, r, 6, bd, 2 if is_act else 1)
        txt(screen, f13, label,  rc if is_act else LGRAY, 16, y + 6)
        txt(screen, f11, time_,  GRAY,                   16, y + 24)
        BTNS[key] = r
        y += 52
 
    y += 6
    pygame.draw.line(screen, BORDER, (8, y), (LP_W - 8, y), 1); y += 8
 
    # Demand
    txt(screen, f11, "PASSENGER DEMAND", GRAY, 12, y); y += 16
    for i, (lbl, lvl) in enumerate([("LOW", 1), ("MED", 2), ("HIGH", 3)]):
        act = (demand_lvl == lvl)
        bx = 8 + i * 72
        r = pygame.Rect(bx, y, 68, 28)
        rrect(screen, blend(CARD, TEAL, 0.25) if act else CARD, r, 5, TEAL if act else BORDER)
        txt(screen, f13, lbl, WHITE if act else GRAY, bx + 34, y + 14, "mc")
        BTNS[f"d{lvl}"] = r
    y += 36
 
    # Speed
    txt(screen, f11, "TIMELAPSE SPEED", GRAY, 12, y); y += 16
    for i, (lbl, sp) in enumerate([("1×",1.0),("2×",2.0),("3×",3.0),("6×",6.0)]):
        act = (sim_speed == sp)
        bx = 8 + i * 54
        r = pygame.Rect(bx, y, 50, 28)
        rrect(screen, blend(CARD, CYAN, 0.25) if act else CARD, r, 5, CYAN if act else BORDER)
        txt(screen, f13, lbl, WHITE if act else GRAY, bx + 25, y + 14, "mc")
        BTNS[f"sp{sp}"] = r
    y += 36
 
    # Fleet controls
    txt(screen, f11, "BUS FLEET", GRAY, 12, y); y += 16
    r_minus = pygame.Rect(8,  y, 34, 28)
    r_plus  = pygame.Rect(LP_W - 42, y, 34, 28)
    rrect(screen, CARD, r_minus, 5, RED   if len(buses) > 1 else BORDER)
    rrect(screen, CARD, r_plus,  5, GREEN if len(buses) < MAX_BUSES else BORDER)
    txt(screen, f16, "−", RED   if len(buses) > 1 else GRAY, r_minus.centerx, r_minus.centery, "mc")
    txt(screen, f16, "+", GREEN if len(buses) < MAX_BUSES else GRAY, r_plus.centerx, r_plus.centery, "mc")
    txt(screen, f14, f"{len(buses)} BUS{'ES' if len(buses)>1 else ''}",
        YELLOW, LP_W // 2, y + 14, "mc")
    BTNS["bus_minus"] = r_minus
    BTNS["bus_plus"]  = r_plus
    y += 34
 
    bw = max(1, (LP_W - 16) // max(1, len(buses)))
    for i, bus in enumerate(buses):
        bcol = BUS_COLORS[i % len(BUS_COLORS)]
        ocol = occ_color(bus["pax"])
        bx = 8 + i * bw
        r = pygame.Rect(bx, y, bw - 2, 32)
        rrect(screen, CARD, r, 4, bcol, 1)
        txt(screen, f10, bus["id"], bcol, bx + (bw - 2) // 2, y + 6, "tc")
        txt(screen, f11, f"{bus['pax']}/{BUS_CAPACITY}", ocol, bx + (bw - 2) // 2, y + 20, "tc")
    y += 38
 
    # Run / Restart
    r_run  = pygame.Rect(8, y, 132, 38)
    r_rst  = pygame.Rect(144, y, LP_W - 152, 38)
    run_bg = blend(CARD, GREEN, 0.25) if not sim_running else blend(CARD, ORANGE, 0.25)
    run_bd = GREEN if not sim_running else ORANGE
    rrect(screen, run_bg, r_run, 6, run_bd, 2)
    rrect(screen, CARD,   r_rst, 6, BORDER)
    txt(screen, f14, "▶ RUN" if not sim_running else "⏸ PAUSE",
        GREEN if not sim_running else ORANGE, r_run.centerx, r_run.centery, "mc")
    txt(screen, f13, "⟳ RESET", GRAY, r_rst.centerx, r_rst.centery, "mc")
    BTNS["run"] = r_run
    BTNS["rst"] = r_rst
    y += 46
 
    rd  = ROUTES[active_key]
    pct = min(1.0, sim_time / rd["dur"])
    txt(screen, f11, "SHIFT PROGRESS", GRAY, 12, y)
    txt(screen, f11, f"{int(pct*100)}%", CYAN, LP_W - 12, y, "tr")
    y += 16
    pygame.draw.rect(screen, BORDER, (8, y, LP_W - 16, 6), border_radius=3)
    if pct > 0:
        pygame.draw.rect(screen, CYAN, (8, y, int((LP_W - 16) * pct), 6), border_radius=3)
    y += 14
 
    for lbl, val, col in [
        ("BOARDED",  stats["boarded"],  GREEN),
        ("ALIGHTED", stats["alighted"], ORANGE),
    ]:
        txt(screen, f10, lbl, GRAY,  12, y)
        txt(screen, f18, str(val), col, 12, y + 12)
        y += 34
        if y > H - 60: break
 
    aw  = (stats["wait_sum"] / stats["wait_n"]) if stats["wait_n"] else 0.0
    occ = int((stats["occ_sum"] / stats["occ_n"]) * 100) if stats["occ_n"] else 0
    txt(screen, f10, "AVG WAIT", GRAY, 12, y)
    txt(screen, f15, f"{aw:.1f} min", ORANGE if aw > 5 else GREEN, 12, y + 12)
    txt(screen, f10, "AVG OCC", GRAY, LP_W // 2, y)
    ocol2 = RED if occ > 90 else ORANGE if occ > 65 else GREEN
    txt(screen, f15, f"{occ}%", ocol2, LP_W // 2, y + 12)
 
# ── DRAW CENTER RING ──────────────────────────────────────────────────────────
def draw_center():
    rd    = ROUTES[active_key]
    rc    = rd["color"]
    stops = rd["stops"]
    n     = len(stops)
    angles = stop_angles(n)

    safe_radius = min((RP_X - LP_W) // 2 - 30, H // 2 - 60)
    current_radius = max(100, min(int(CR * zoom_level), safe_radius))
    pygame.draw.circle(screen, BORDER, (CX, CY), current_radius + 5, 2)
    pygame.draw.circle(screen, blend(PANEL, BG, 0.5), (CX, CY), current_radius - 5)

    for i in range(n):
        a1 = angles[i]; a2 = angles[(i + 1) % n]
        pygame.draw.line(screen, (38, 48, 58),
            (int(CX + current_radius * math.cos(a1)), int(CY + current_radius * math.sin(a1))),
            (int(CX + current_radius * math.cos(a2)), int(CY + current_radius * math.sin(a2))), 1)

    for i, sd in enumerate(stops):
        ang = angles[i]
        sx  = int(CX + current_radius * math.cos(ang))
        sy  = int(CY + current_radius * math.sin(ang))
        ss  = stops_state[i]

        if sd["maj"]:   dcol = ORANGE
        elif sd["hi"]:    dcol = rc
        else:             dcol = (55, 70, 85)

        # Queue bar — scale capped at 60 so it never goes insane
        if ss["queue"] > 0:
            qf = min(1.0, ss["queue"] / 60.0)
            bl = int(qf * 30)
            bx = sx - int(math.cos(ang) * 12)
            by = sy - int(math.sin(ang) * 12)
            ex = sx - int(math.cos(ang) * (12 + bl))
            ey = sy - int(math.sin(ang) * (12 + bl))
            pygame.draw.line(screen, dcol, (bx, by), (ex, ey), 4)
            qx = sx - int(math.cos(ang) * (12 + bl + 9))
            qy = sy - int(math.sin(ang) * (12 + bl + 9))
            qt = f9.render(str(ss["queue"]), True, dcol)
            screen.blit(qt, qt.get_rect(center=(qx, qy)))

        r2 = 8 if (sd["hi"] or sd["maj"]) else 5
        pygame.draw.circle(screen, dcol, (sx, sy), r2)
        pygame.draw.circle(screen, BG,   (sx, sy), r2 - 2)
        pygame.draw.circle(screen, dcol, (sx, sy), r2, 2)

        lx = int(CX + (current_radius + 20) * math.cos(ang))
        ly = int(CY + (current_radius + 20) * math.sin(ang))
        if lx < CX - 15:   anc = "mr"
        elif lx > CX + 15: anc = "ml"
        else:               anc = "mc"
        ncol = LGRAY if (sd["hi"] or sd["maj"]) else GRAY
        name = sd["n"] if len(sd["n"]) <= 20 else sd["n"][:19] + "…"
        txt(screen, f10, name, ncol, lx, ly, anc)
        if sd["maj"] and ss["alighted"] > 0:
            txt(screen, f9, f"↓{ss['alighted']}", ORANGE, lx, ly + 12, anc)

    for b_idx, bus in enumerate(buses):
        bcol = BUS_COLORS[b_idx % len(BUS_COLORS)]
        frac = bus["pos"] % n
        i0   = int(frac) % n;  i1 = (i0 + 1) % n
        t    = frac - int(frac)
        a0   = angles[i0];     a1 = angles[i1]
        da   = a1 - a0
        if da >  math.pi: da -= 2 * math.pi
        if da < -math.pi: da += 2 * math.pi
        ab  = a0 + da * t
        bxb = int(CX + current_radius * math.cos(ab))
        byb = int(CY + current_radius * math.sin(ab))
        ocol = occ_color(bus["pax"])
        pygame.draw.circle(screen, ocol, (bxb, byb), 15)
        pygame.draw.circle(screen, BG,   (bxb, byb), 12)
        pygame.draw.circle(screen, ocol, (bxb, byb), 15, 2)
        txt(screen, f10, bus["id"],      bcol, bxb, byb - 3, "mc")
        txt(screen, f9,  str(bus["pax"]), ocol, bxb, byb + 7, "mc")

    cw, ch = 170, 90; cx2 = CX - cw // 2; cy2 = CY - ch // 2
    rrect(screen, (16, 22, 30), pygame.Rect(cx2, cy2, cw, ch), 10, BORDER)
    total_pax = sum(b["pax"] for b in buses)
    total_cap = len(buses) * BUS_CAPACITY
    occ2 = total_pax / max(1, total_cap)
    ocol2 = occ_color(total_pax, total_cap)
    txt(screen, f11, "TOTAL ON BUSES", GRAY,  CX, cy2 + 12, "tc")
    txt(screen, f26, str(total_pax),   ocol2, CX, cy2 + 30, "tc")
    txt(screen, f11, f"/ {total_cap} cap", GRAY, CX, cy2 + 58, "tc")
    bw2 = 130
    pygame.draw.rect(screen, BORDER, (CX - bw2//2, cy2 + 74, bw2, 6), border_radius=3)
    if occ2 > 0:
        pygame.draw.rect(screen, ocol2,
            (CX - bw2//2, cy2 + 74, int(bw2 * occ2), 6), border_radius=3)

    txt(screen, f11, "ROUTE LOOP", GRAY, CX, 78, "tc")
    txt(screen, f16, rd["label"],  rc,   CX, 92, "tc")

    lx0 = LP_W + 20
    for i, (sym, col, lbl) in enumerate([
        ("●", rc,     "High boarding stop"),
        ("●", ORANGE, "Major alight stop"),
    ]):
        txt(screen, f11, sym, col, lx0, H - 60 + i * 16)
        txt(screen, f11, lbl, GRAY, lx0 + 14, H - 60 + i * 16)

# ── DRAW RIGHT EVENT LOG ──────────────────────────────────────────────────────
def draw_right():
    global event_log_offset, event_log_thumb, event_log_max_offset, event_log_scroll_track
    pygame.draw.rect(screen, PANEL, (RP_X, 70, W - RP_X, H - 70))
    pygame.draw.line(screen, BORDER, (RP_X, 70), (RP_X, H), 1)

    txt(screen, f11, "LIVE EVENT LOG", LGRAY, RP_X + 12, 78)
    txt(screen, f10, f"{len(events)} events", GRAY, W - 12, 78, "tr")
    pygame.draw.line(screen, BORDER, (RP_X + 8, 96), (W - 8, 96), 1)

    log_x = RP_X + 12
    log_y = 102
    log_w = W - RP_X - 34
    log_h = H - 110
    line_height = 16
    wrapped_lines = []
    for ts, level, msg, col in events:
        prefix = f"[{ts}] {level}: "
        words = (prefix + msg).split()
        line = ""
        for w in words:
            test = (line + " " + w).strip()
            if f10.size(test)[0] < log_w:
                line = test
            else:
                if line:
                    wrapped_lines.append((line, col))
                line = w
        if line:
            wrapped_lines.append((line, col))
    visible_lines = max(1, log_h // line_height)
    total_lines = len(wrapped_lines)
    event_log_max_offset = max(0, total_lines - visible_lines)
    event_log_offset = min(event_log_offset, event_log_max_offset)

    track_x = W - 20
    track_y = log_y
    track_h = log_h
    pygame.draw.rect(screen, BORDER, (track_x, track_y, 10, track_h), border_radius=5)
    if total_lines > visible_lines:
        thumb_h = max(40, int(track_h * visible_lines / total_lines))
        if event_log_max_offset > 0:
            thumb_y = int(track_y + (track_h - thumb_h) * event_log_offset / event_log_max_offset)
        else:
            thumb_y = track_y
        event_log_thumb = pygame.Rect(track_x, thumb_y, 10, thumb_h)
    else:
        event_log_thumb = pygame.Rect(track_x, track_y, 10, track_h)
    pygame.draw.rect(screen, CYAN, event_log_thumb, border_radius=5)
    event_log_scroll_track = pygame.Rect(track_x, track_y, 10, track_h)

    y = log_y
    for i in range(event_log_offset, min(total_lines, event_log_offset + visible_lines)):
        text, col = wrapped_lines[i]
        txt(screen, f9, text, col, log_x, y)
        y += line_height
def draw_topbar():
    pygame.draw.rect(screen, PANEL, (0, 0, W, 70))
    pygame.draw.line(screen, BORDER, (0, 70), (W, 70), 1)

    pygame.draw.rect(screen, CYAN, (12, 12, 44, 44), border_radius=8)
    txt(screen, f14, "DC", BG, 34, 34, "mc")

    txt(screen, f20, "DC BUS SIMULATOR", WHITE, 66, 8)
    txt(screen, f11, "Davao City · Route Optimization & Passenger Flow Analysis", GRAY, 66, 34)
    txt(screen, f11, "v2.1", CYAN, 310, 10)
    txt(screen, f10, "Space=Play/Pause  ·  R=Reset  ·  S=Stats  ·  1-4=Speed", GRAY, 66, 52)
    txt(screen, f10, "Ctrl+Wheel = Zoom current view · 0 resets zoom", GRAY, 66, 66)

    rd   = ROUTES[active_key]
    base = 6 * 60 if rd["shift"] == "AM" else 16 * 60
    tot  = base + int(sim_time)
    clk  = f"{(tot//60)%24:02d}:{tot%60:02d}:00"

    txt(screen, f11, "SIM CLOCK",        GRAY,  W - 420, 10)
    txt(screen, f22, clk,                CYAN,  W - 420, 26)
    txt(screen, f11, "BUSES ON ROUTE",   GRAY,  W - 220, 10)
    txt(screen, f22, f"{len(buses)} / {MAX_BUSES}",  YELLOW, W - 220, 26)

    total_pax = sum(b["pax"] for b in buses)
    txt(screen, f11, "TOTAL PAX",        GRAY,  W - 100, 10)
    ocol = occ_color(total_pax, len(buses) * BUS_CAPACITY)
    txt(screen, f18, str(total_pax),     ocol,  W - 100, 26)

    stats_btn = pygame.Rect(W - 120, 10, 108, 32)
    btn_bg = blend(CARD, CYAN, 0.35) if show_stats else CARD
    btn_bd = CYAN if show_stats else BORDER
    rrect(screen, btn_bg, stats_btn, 8, btn_bd, 2)
    txt(screen, f13, "STATISTICS", CYAN if show_stats else GRAY,
        stats_btn.centerx, stats_btn.centery, "mc")
    BTNS["stats"] = stats_btn

# ── STATISTICS SCREEN ─────────────────────────────────────────────────────────
def draw_stats():
    global stats_scroll
    inner_y = 70
    content_h = H - inner_y
    content_x = 40
    content_w = W - 80

    if content_w >= 1360:
        info_top = 208
    elif content_w >= 700:
        info_top = 216
    else:
        info_top = 492

    chart_top = info_top + 96
    chart_margin = 20
    if content_w >= 1200:
        chart_h = 240
        total_height = chart_top + chart_h * 2 + chart_margin + 20
    else:
        chart_h = 220
        total_height = chart_top + 4 * chart_h + 3 * chart_margin + 20
    total_height = max(content_h, total_height)

    stats_surface = pygame.Surface((W, total_height), pygame.SRCALPHA)
    pygame.draw.rect(stats_surface, PANEL, (0, 0, W, total_height))

    txt(stats_surface, f20, "STATISTICS DASHBOARD", CYAN, W//2, 28, "tc")
    txt(stats_surface, f11, "Press S or click STATISTICS to go back", GRAY, W//2, 54, "tc")
    txt(stats_surface, f10, "Ctrl+Wheel zooms current view · 0 resets zoom", GRAY, W//2, 74, "tc")

    cards = [
        ("Total Boarded", str(stats["boarded"]), GREEN),
        ("Total Alighted", str(stats["alighted"]), ORANGE),
        ("Avg Wait", f"{(stats['wait_sum'] / stats['wait_n'] if stats['wait_n'] else 0.0):.1f} min", ORANGE),
        ("Avg Occupancy", f"{(int((stats['occ_sum'] / stats['occ_n']) * 100) if stats['occ_n'] else 0)}%", CYAN),
    ]
    content_x = 40
    content_w = W - 80

    if content_w >= 1360:
        card_w = min(320, (content_w - 30) // 4)
        for i, (lbl, val, col) in enumerate(cards):
            rx = content_x + i * (card_w + 10)
            ry = 100
            rrect(stats_surface, CARD, pygame.Rect(rx, ry, card_w, 90), 12, BORDER)
            txt(stats_surface, f12, lbl, LGRAY, rx + 16, ry + 14)
            txt(stats_surface, f22, val, col, rx + 16, ry + 44)
        info_top = 208
    elif content_w >= 700:
        card_w = (content_w - 10) // 2
        for i, (lbl, val, col) in enumerate(cards):
            rx = content_x + (i % 2) * (card_w + 10)
            ry = 100 + (i // 2) * 108
            rrect(stats_surface, CARD, pygame.Rect(rx, ry, card_w, 90), 12, BORDER)
            txt(stats_surface, f12, lbl, LGRAY, rx + 16, ry + 14)
            txt(stats_surface, f22, val, col, rx + 16, ry + 44)
        info_top = 216
    else:
        card_w = content_w
        for i, (lbl, val, col) in enumerate(cards):
            rx = content_x
            ry = 100 + i * 98
            rrect(stats_surface, CARD, pygame.Rect(rx, ry, card_w, 90), 12, BORDER)
            txt(stats_surface, f12, lbl, LGRAY, rx + 16, ry + 14)
            txt(stats_surface, f22, val, col, rx + 16, ry + 44)
        info_top = 492

    total_queue = sum(ss["queue"] for ss in stops_state)
    avg_queue = total_queue / len(stops_state) if stops_state else 0
    busiest = max(range(len(stops_state)), key=lambda i: stops_state[i]["queue"]) if stops_state else 0
    busiest_name = ROUTES[active_key]["stops"][busiest]["n"] if stops_state else "N/A"
    peak_queue = max(stats_history["queue"]) if stats_history["queue"] else total_queue
    peak_occ = max(stats_history["occ"]) if stats_history["occ"] else (int((stats["occ_sum"] / stats["occ_n"]) * 100) if stats["occ_n"] else 0)
    avg_board_rate = stats["boarded"] / max(sim_time, 1.0)

    if content_w >= 900:
        col_w = (content_w - 40) // 3
        for i, text in enumerate([
            f"Current Total Queue: {total_queue}",
            f"Route: {ROUTES[active_key]['label']}",
            f"Peak queue: {peak_queue}",
        ]):
            txt(stats_surface, f12, text, GRAY,
                content_x + i * (col_w + 20), info_top, "tl")
        for i, text in enumerate([
            f"Avg queue per stop: {avg_queue:.1f}",
            f"Demand level: {demand_lvl}",
            f"Peak occupancy: {peak_occ}%",
        ]):
            txt(stats_surface, f12, text, GRAY,
                content_x + i * (col_w + 20), info_top + 20, "tl")
        for i, text in enumerate([
            f"Hot stop: {busiest_name[:24]} ({stops_state[busiest]['queue']})",
            f"Boarded / min: {avg_board_rate:.2f}",
            f"Recorded samples: {len(stats_history['time'])}",
        ]):
            txt(stats_surface, f12, text, GRAY,
                content_x + i * (col_w + 20), info_top + 40, "tl")
        txt(stats_surface, f12, f"Logged events: {len(stats_history['events'])}", GRAY,
            content_x + 2 * (col_w + 20), info_top + 60, "tl")
    else:
        info_x = content_x
        txt(stats_surface, f12, f"Current Total Queue: {total_queue}", GRAY, info_x, info_top, "tl")
        txt(stats_surface, f12, f"Avg queue per stop: {avg_queue:.1f}", GRAY, info_x, info_top + 20, "tl")
        txt(stats_surface, f12, f"Hot stop: {busiest_name[:24]} ({stops_state[busiest]['queue']})", GRAY, info_x, info_top + 40, "tl")
        txt(stats_surface, f12, f"Route: {ROUTES[active_key]['label']}", GRAY, info_x, info_top + 70, "tl")
        txt(stats_surface, f12, f"Demand level: {demand_lvl}", GRAY, info_x, info_top + 90, "tl")
        txt(stats_surface, f12, f"Boarded / min: {avg_board_rate:.2f}", GRAY, info_x, info_top + 110, "tl")
        txt(stats_surface, f12, f"Peak queue: {peak_queue}", GRAY, info_x, info_top + 140, "tl")
        txt(stats_surface, f12, f"Peak occupancy: {peak_occ}%", GRAY, info_x, info_top + 160, "tl")
        txt(stats_surface, f12, f"Recorded samples: {len(stats_history['time'])}", GRAY, info_x, info_top + 180, "tl")
        txt(stats_surface, f12, f"Logged events: {len(stats_history['events'])}", GRAY, info_x, info_top + 200, "tl")

    chart_top = info_top + 96
    chart_margin = 20
    if content_w >= 1200:
        chart_w = (content_w - chart_margin) // 2
        chart_h = 240
        chart_sizes = [
            (content_x, chart_top, chart_w, chart_h),
            (content_x + chart_w + chart_margin, chart_top, chart_w, chart_h),
            (content_x, chart_top + chart_h + chart_margin, chart_w, chart_h),
            (content_x + chart_w + chart_margin, chart_top + chart_h + chart_margin, chart_w, chart_h),
        ]
    else:
        chart_w = content_w
        chart_h = 220
        chart_sizes = [
            (content_x, chart_top, chart_w, chart_h),
            (content_x, chart_top + chart_h + chart_margin, chart_w, chart_h),
            (content_x, chart_top + 2 * (chart_h + chart_margin), chart_w, chart_h),
            (content_x, chart_top + 3 * (chart_h + chart_margin), chart_w, chart_h),
        ]

    chart_x, chart_y, chart_w, chart_h = chart_sizes[0]
    pygame.draw.rect(stats_surface, CARD, (chart_x, chart_y, chart_w, chart_h), border_radius=12)
    txt(stats_surface, f14, "Queue Size by Stop", WHITE, chart_x + 16, chart_y + 16)
    stops = ROUTES[active_key]["stops"]
    max_q = max((ss["queue"] for ss in stops_state), default=1)
    if stops:
        bar_w = max(8, (chart_w - 40) // len(stops))
        for i, ss in enumerate(stops_state):
            bx = chart_x + 20 + i * bar_w
            bh = int((ss["queue"] / max_q) * (chart_h - 80)) if max_q > 0 else 0
            pygame.draw.rect(stats_surface, CYAN, (bx, chart_y + chart_h - 24 - bh, bar_w - 6, bh))
            if bar_w > 24:
                txt(stats_surface, f9, str(stops[i]["n"][:10]), LGRAY,
                    bx + (bar_w - 6) // 2, chart_y + chart_h - 8, "mc")

    chart_x, chart_y, chart_w, chart_h = chart_sizes[1]
    pygame.draw.rect(stats_surface, CARD, (chart_x, chart_y, chart_w, chart_h), border_radius=12)
    txt(stats_surface, f14, "Occupancy Trend", WHITE, chart_x + 16, chart_y + 16)
    history = stats_history["occ"]
    if history:
        max_occ = max(max(history), 1)
        points = []
        length = min(len(history), 40)
        for i, value in enumerate(history[-length:]):
            px = chart_x + 20 + i * ((chart_w - 40) / max(length - 1, 1))
            py = chart_y + chart_h - 24 - int((value / max_occ) * (chart_h - 80))
            points.append((px, py))
        if len(points) > 1:
            pygame.draw.lines(stats_surface, GREEN, False, points, 3)
        for px, py in points:
            pygame.draw.circle(stats_surface, CYAN, (int(px), int(py)), 4)
    txt(stats_surface, f10, "time →", LGRAY, chart_x + chart_w - 40, chart_y + chart_h - 16, "mr")

    chart_x, chart_y, chart_w, chart_h = chart_sizes[2]
    pygame.draw.rect(stats_surface, CARD, (chart_x, chart_y, chart_w, chart_h), border_radius=12)
    txt(stats_surface, f14, "Boarded Trend", WHITE, chart_x + 16, chart_y + 16)
    history = stats_history["boarded"]
    if history:
        max_val = max(max(history), 1)
        points = []
        length = min(len(history), 40)
        for i, value in enumerate(history[-length:]):
            px = chart_x + 20 + i * ((chart_w - 40) / max(length - 1, 1))
            py = chart_y + chart_h - 24 - int((value / max_val) * (chart_h - 80))
            points.append((px, py))
        if len(points) > 1:
            pygame.draw.lines(stats_surface, CYAN, False, points, 3)
        for px, py in points:
            pygame.draw.circle(stats_surface, GREEN, (int(px), int(py)), 4)
    txt(stats_surface, f10, "time →", LGRAY, chart_x + chart_w - 40, chart_y + chart_h - 16, "mr")

    chart_x, chart_y, chart_w, chart_h = chart_sizes[3]
    pygame.draw.rect(stats_surface, CARD, (chart_x, chart_y, chart_w, chart_h), border_radius=12)
    txt(stats_surface, f14, "Average Wait Trend", WHITE, chart_x + 16, chart_y + 16)
    history = stats_history["wait"]
    if history:
        max_wait = max(max(history), 1)
        points = []
        length = min(len(history), 40)
        for i, value in enumerate(history[-length:]):
            px = chart_x + 20 + i * ((chart_w - 40) / max(length - 1, 1))
            py = chart_y + chart_h - 24 - int((value / max_wait) * (chart_h - 80))
            points.append((px, py))
        if len(points) > 1:
            pygame.draw.lines(stats_surface, ORANGE, False, points, 3)
        for px, py in points:
            pygame.draw.circle(stats_surface, ORANGE, (int(px), int(py)), 4)
    txt(stats_surface, f10, "time →", LGRAY, chart_x + chart_w - 40, chart_y + chart_h - 16, "mr")

    visible_h = content_h
    if stats_zoom != 1.0:
        scaled_w = max(1, int(W * stats_zoom))
        scaled_h = max(1, int(total_height * stats_zoom))
        scaled = pygame.transform.smoothscale(stats_surface, (scaled_w, scaled_h))
        if scaled_h > visible_h:
            stats_scroll = max(0, min(stats_scroll, scaled_h - visible_h))
            offset_x = (W - scaled_w) // 2 if scaled_w < W else 0
            screen.blit(scaled, (offset_x, inner_y), pygame.Rect(0, stats_scroll, scaled_w, visible_h))
            pygame.draw.rect(screen, BORDER, (W - 18, inner_y, 10, visible_h), border_radius=5)
            thumb_h = max(40, int(visible_h * visible_h / scaled_h))
            thumb_y = inner_y + int((visible_h - thumb_h) * stats_scroll / max(1, scaled_h - visible_h))
            pygame.draw.rect(screen, CYAN, (W - 16, thumb_y, 6, thumb_h), border_radius=3)
        else:
            offset_x = (W - scaled_w) // 2 if scaled_w < W else 0
            screen.blit(scaled, (offset_x, inner_y))
    else:
        if total_height > visible_h:
            stats_scroll = max(0, min(stats_scroll, total_height - visible_h))
            screen.blit(stats_surface, (0, inner_y), pygame.Rect(0, stats_scroll, W, visible_h))
            pygame.draw.rect(screen, BORDER, (W - 18, inner_y, 10, visible_h), border_radius=5)
            thumb_h = max(40, int(visible_h * visible_h / total_height))
            thumb_y = inner_y + int((visible_h - thumb_h) * stats_scroll / max(1, total_height - visible_h))
            pygame.draw.rect(screen, CYAN, (W - 16, thumb_y, 6, thumb_h), border_radius=3)
        else:
            screen.blit(stats_surface, (0, inner_y))

    BTNS["stats_close"] = pygame.Rect(W - 140, 10, 128, 32)

# ── DRAW POPUP ──────────────────────────────────────────────────────────────
def draw_popup():

    # summary cards
    cards = [
        ("Total Boarded", str(stats["boarded"]), GREEN),
        ("Total Alighted", str(stats["alighted"]), ORANGE),
        ("Avg Wait", f"{(stats['wait_sum'] / stats['wait_n'] if stats['wait_n'] else 0.0):.1f} min", ORANGE),
        ("Avg Occupancy", f"{(int((stats['occ_sum'] / stats['occ_n']) * 100) if stats['occ_n'] else 0)}%", CYAN),
    ]
    for i, (lbl, val, col) in enumerate(cards):
        rx = 40 + i * 340
        ry = 110
        rrect(screen, CARD, pygame.Rect(rx, ry, 320, 90), 12, BORDER)
        txt(screen, f12, lbl, LGRAY, rx + 16, ry + 14)
        txt(screen, f22, val, col, rx + 16, ry + 44)

    # queue bar chart by stop
    chart_x, chart_y = 40, 220
    chart_w, chart_h = 560, 320
    pygame.draw.rect(screen, CARD, (chart_x, chart_y, chart_w, chart_h), border_radius=12)
    txt(screen, f14, "Queue Size by Stop", WHITE, chart_x + 16, chart_y + 16)
    stops = ROUTES[active_key]["stops"]
    max_q = max((ss["queue"] for ss in stops_state), default=1)
    bar_w = max(6, (chart_w - 40) // len(stops))
    for i, ss in enumerate(stops_state):
        bx = chart_x + 20 + i * bar_w
        bh = int((ss["queue"] / max_q) * (chart_h - 80)) if max_q > 0 else 0
        pygame.draw.rect(screen, CYAN, (bx, chart_y + chart_h - 24 - bh, bar_w - 4, bh))
        if bar_w > 18:
            txt(screen, f9, str(stops[i]["n"][:10]), LGRAY, bx + (bar_w-4)//2, chart_y + chart_h - 8, "mc")

    # time-series occupancy chart
    line_x, line_y = 640, 220
    line_w, line_h = 740, 320
    pygame.draw.rect(screen, CARD, (line_x, line_y, line_w, line_h), border_radius=12)
    txt(screen, f14, "Occupancy Trend", WHITE, line_x + 16, line_y + 16)
    history = stats_history["occ"]
    if history:
        max_occ = max(history)
        points = []
        for i, value in enumerate(history[-min(len(history), 40):]):
            px = line_x + 20 + i * ((line_w - 40) / 39)
            py = line_y + line_h - 24 - int((value / max(max_occ, 1)) * (line_h - 80))
            points.append((px, py))
        if len(points) > 1:
            pygame.draw.lines(screen, GREEN, False, points, 3)
        for px, py in points:
            pygame.draw.circle(screen, CYAN, (int(px), int(py)), 4)
    txt(screen, f10, "time →", LGRAY, line_x + line_w - 40, line_y + line_h - 16, "mr")

    BTNS["stats_close"] = pygame.Rect(W - 140, 10, 128, 32)
    pygame.draw.rect(screen, PANEL, (0, 0, W, 70))
    pygame.draw.line(screen, BORDER, (0, 70), (W, 70), 1)
 
    pygame.draw.rect(screen, CYAN, (12, 12, 44, 44), border_radius=8)
    txt(screen, f14, "DC", BG, 34, 34, "mc")
 
    txt(screen, f20, "DC BUS SIMULATOR", WHITE, 66, 8)
    txt(screen, f11, "Davao City · Route Optimization & Passenger Flow Analysis", GRAY, 66, 34)
    txt(screen, f11, "v2.1", CYAN, 310, 10)
 
    rd   = ROUTES[active_key]
    base = 6 * 60 if rd["shift"] == "AM" else 16 * 60
    tot  = base + int(sim_time)
    clk  = f"{(tot//60)%24:02d}:{tot%60:02d}:00"
 
    txt(screen, f11, "SIM CLOCK",        GRAY,  W - 420, 10)
    txt(screen, f22, clk,                CYAN,  W - 420, 26)
    txt(screen, f11, "BUSES ON ROUTE",   GRAY,  W - 220, 10)
    txt(screen, f22, f"{len(buses)} / {MAX_BUSES}",  YELLOW, W - 220, 26)
 
    total_pax = sum(b["pax"] for b in buses)
    txt(screen, f11, "TOTAL PAX",        GRAY,  W - 100, 10)
    ocol = occ_color(total_pax, len(buses) * BUS_CAPACITY)
    txt(screen, f18, str(total_pax),     ocol,  W - 100, 26)

    stats_btn = pygame.Rect(W - 120, 10, 108, 32)
    btn_bg = blend(CARD, CYAN, 0.35) if show_stats else CARD
    btn_bd = CYAN if show_stats else BORDER
    rrect(screen, btn_bg, stats_btn, 8, btn_bd, 2)
    txt(screen, f13, "STATISTICS", CYAN if show_stats else GRAY,
        stats_btn.centerx, stats_btn.centery, "mc")
    BTNS["stats"] = stats_btn
 
# ── DRAW POPUP ────────────────────────────────────────────────────────────────
def draw_popup():
    rd  = ROUTES[active_key]
    aw  = (stats["wait_sum"] / stats["wait_n"]) if stats["wait_n"] else 0.0
    occ = int((stats["occ_sum"] / stats["occ_n"]) * 100) if stats["occ_n"] else 0
 
    ov = pygame.Surface((W, H), pygame.SRCALPHA)
    ov.fill((0, 0, 0, 195))
    screen.blit(ov, (0, 0))
 
    cw, ch = 580, 430; cx = (W - cw) // 2; cy = (H - ch) // 2
    rrect(screen, PANEL, pygame.Rect(cx, cy, cw, ch), 14, BORDER, 2)
 
    pygame.draw.rect(screen, rd["color"], (cx, cy, cw, 64), border_radius=14)
    pygame.draw.rect(screen, rd["color"], (cx, cy + 40, cw, 24))
    txt(screen, f18, "SIMULATION COMPLETE — FINAL RESULTS",
        BG, cx + cw//2, cy + 16, "tc")
    txt(screen, f12, f"{rd['label']}  ·  {rd['time']}  ·  {len(buses)} bus{'es' if len(buses)>1 else ''}",
        BG, cx + cw//2, cy + 46, "tc")
 
    rows = [
        ("Passengers Boarded",  str(stats["boarded"]),  GREEN),
        ("Passengers Alighted", str(stats["alighted"]), ORANGE),
        ("Avg Wait Time",       f"{aw:.1f} min",        ORANGE if aw > 5 else GREEN),
        ("Avg Occupancy",       f"{occ}%",              RED if occ>90 else ORANGE if occ>65 else GREEN),
    ]
    cols = 2
    rw   = (cw - 48) // cols
    for i, (lbl, val, col) in enumerate(rows):
        col2 = i % cols; row2 = i // cols
        rx = cx + 16 + col2 * (rw + 8)
        ry = cy + 76 + row2 * 78
        rrect(screen, CARD, pygame.Rect(rx, ry, rw, 68), 8, BORDER)
        txt(screen, f11, lbl, GRAY,  rx + 12, ry + 10)
        txt(screen, f22, val, col,   rx + 12, ry + 28)
 
    txt(screen, f12,
        "Press  ENTER / SPACE  to close   ·   R to restart",
        GRAY, cx + cw//2, cy + ch - 22, "tc")
 
    BTNS["popup_close"] = pygame.Rect(cx, cy, cw, ch)
 
# ── MAIN LOOP ─────────────────────────────────────────────────────────────────
while True:
    rdt = clock.tick(FPS) / 1000.0
    # dt in sim-minutes: real seconds * speed_factor
    dt  = rdt * sim_speed
 
    for ev in pygame.event.get():
        if ev.type == pygame.QUIT:
            pygame.quit(); sys.exit()
        if ev.type == pygame.VIDEORESIZE:
            W, H = ev.w, ev.h
            screen = pygame.display.set_mode((W, H), pygame.RESIZABLE)
            update_layout()
            event_log_offset = 0
            continue

        if ev.type == pygame.KEYDOWN:
            if ev.key in (pygame.K_RETURN, pygame.K_SPACE):
                if show_popup: show_popup = False
                else: sim_running = not sim_running
            if ev.key == pygame.K_r:
                reset_sim()
            if ev.key == pygame.K_s:
                show_stats = not show_stats
            for k, sp in [(pygame.K_1,1.0),(pygame.K_2,2.0),(pygame.K_3,3.0),(pygame.K_4,6.0)]:
                if ev.key == k: sim_speed = sp
            if ev.key == pygame.K_EQUALS or ev.key == pygame.K_PLUS:
                if len(buses) < MAX_BUSES:
                    buses.append(new_bus(0))
                    redistribute_buses()
            if ev.key == pygame.K_MINUS:
                if len(buses) > 1:
                    buses.pop()
                    redistribute_buses()
            if ev.key == pygame.K_0:
                if show_stats:
                    stats_zoom = 1.0
                else:
                    zoom_level = 1.0
 
        if ev.type == pygame.MOUSEBUTTONDOWN:
            mx, my = ev.pos
            if mx > RP_X:
                if ev.button == 4:
                    event_log_offset = max(0, event_log_offset - 1)
                elif ev.button == 5:
                    event_log_offset += 1
            if ev.button == 1:
                if show_popup:
                    show_popup = False; continue

                if event_log_thumb.collidepoint(mx, my):
                    event_log_dragging = True
                    event_log_drag_y = my
                    continue

                for key, rect in BTNS.items():
                    if not rect.collidepoint(mx, my): continue
                    if key in ROUTES:
                        active_key = key; reset_sim()
                    elif key == "d1": demand_lvl = 1
                    elif key == "d2": demand_lvl = 2
                    elif key == "d3": demand_lvl = 3
                    elif key == "sp1.0": sim_speed = 1.0
                    elif key == "sp2.0": sim_speed = 2.0
                    elif key == "sp3.0": sim_speed = 3.0
                    elif key == "sp6.0": sim_speed = 6.0
                    elif key == "run": sim_running = not sim_running
                    elif key == "rst": reset_sim()
                    elif key == "stats": show_stats = not show_stats
                    elif key == "bus_plus":
                        if len(buses) < MAX_BUSES:
                            buses.append(new_bus(0))
                            redistribute_buses()
                    elif key == "bus_minus":
                        if len(buses) > 1:
                            buses.pop()
                            redistribute_buses()

        if ev.type == pygame.MOUSEBUTTONUP and ev.button == 1:
            event_log_dragging = False

        if ev.type == pygame.MOUSEWHEEL:
            if pygame.key.get_mods() & pygame.KMOD_CTRL:
                if show_stats:
                    stats_zoom = max(stats_zoom_min, min(stats_zoom_max, stats_zoom + stats_zoom_step * ev.y))
                else:
                    zoom_level = max(zoom_min, min(zoom_max, zoom_level + zoom_step * ev.y))
            else:
                if show_stats:
                    stats_scroll = max(0, stats_scroll - ev.y * stats_scroll_step)
                else:
                    mx, _ = pygame.mouse.get_pos()
                    if mx > RP_X:
                        event_log_offset = max(0, event_log_offset - ev.y)

        if ev.type == pygame.MOUSEMOTION and event_log_dragging:
            mx, my = ev.pos
            track_top = 100
            track_h = H - 110
            thumb_h = event_log_thumb.height
            if track_h > thumb_h and event_log_max_offset > 0:
                fraction = (my - track_top - thumb_h / 2) / (track_h - thumb_h)
                event_log_offset = int(max(0, min(event_log_max_offset, fraction * event_log_max_offset)))

    dur = ROUTES[active_key]["dur"]
    if sim_running and sim_time < dur:
        sim_tick(dt)
    elif sim_time >= dur and not show_popup:
        show_popup   = True
        sim_running  = False
        aw  = (stats["wait_sum"] / stats["wait_n"]) if stats["wait_n"] else 0.0
        occ = int((stats["occ_sum"] / stats["occ_n"]) * 100) if stats["occ_n"] else 0
        add_event("DONE",
            f"DONE — Boarded:{stats['boarded']} "
            f"Wait:{aw:.1f}m Occ:{occ}%")

    screen.fill(BG)
    BTNS.clear()
    if show_stats:
        draw_topbar()
        draw_stats()
    else:
        draw_center()
        draw_left()
        draw_right()
        draw_topbar()
    if show_popup:
        draw_popup()
 
    pygame.display.flip()