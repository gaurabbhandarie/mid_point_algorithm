"""
Midpoint Subdivision Line Clipping - PART 3 (step by step + falling rejected pieces)

Flow:
  1. Enter the clipping window and the line  -> window + BLUE line are drawn.
  2. Press ENTER -> the midpoint M of the line is calculated and shown as a RED dot.
  3. Press ENTER -> one half is processed first (its two endpoints turn GREEN),
     its own midpoint is calculated (RED dot) ... and so on.
  4. The other half is saved and processed later.
  5. A REJECTED piece is separated from the line and FALLS away (animation).
  6. When nothing is left to process, the clipped line is reported.

Region code bits (TBRL):  Top=1000  Bottom=0100  Right=0010  Left=0001
"""

import math
import threading

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

# Stop subdividing when a segment is shorter than this (prevents infinite subdivision).
TOLERANCE = 1.0

# Region code bits
TOP, BOTTOM, RIGHT, LEFT = 8, 4, 2, 1


# ===============================================================
# Small helpers
# ===============================================================
def fmt(value):
    """Nice number text: 50.0 -> 50, 12.5 -> 12.5, 3.14159265 -> 3.1416."""
    text = f"{value:.4f}".rstrip("0").rstrip(".")
    return "0" if text in ("-0", "") else text


def term(value):
    """Wrap negative numbers in brackets for formulas: 5 + (-3)."""
    return f"({fmt(value)})" if value < 0 else fmt(value)


def pt(p):
    return f"({fmt(p[0])}, {fmt(p[1])})"


def read_number(prompt):
    while True:
        text = input(prompt).strip()
        try:
            return float(text)
        except ValueError:
            print("   Invalid input. Please type a number such as 50 or 12.5.")


# ===============================================================
# Stages 1 and 2: input
# ===============================================================
def get_window_coordinates():
    print("\n========== STAGE 1: CLIPPING WINDOW ==========")
    while True:
        xmin = read_number("Enter xmin (left edge)   : ")
        ymin = read_number("Enter ymin (bottom edge) : ")
        xmax = read_number("Enter xmax (right edge)  : ")
        ymax = read_number("Enter ymax (top edge)    : ")
        if xmin >= xmax:
            print(f"   Error: xmin ({fmt(xmin)}) must be LESS than xmax ({fmt(xmax)}). Re-enter the window.\n")
            continue
        if ymin >= ymax:
            print(f"   Error: ymin ({fmt(ymin)}) must be LESS than ymax ({fmt(ymax)}). Re-enter the window.\n")
            continue
        print(f"Window accepted: x from {fmt(xmin)} to {fmt(xmax)}, y from {fmt(ymin)} to {fmt(ymax)}")
        return xmin, ymin, xmax, ymax


def get_line_coordinates():
    print("\n========== STAGE 2: LINE ENDPOINTS ==========")
    while True:
        x1 = read_number("Enter x1 of P1 : ")
        y1 = read_number("Enter y1 of P1 : ")
        x2 = read_number("Enter x2 of P2 : ")
        y2 = read_number("Enter y2 of P2 : ")
        if x1 == x2 and y1 == y2:
            print("   Error: P1 and P2 are the same point. Enter two different endpoints.\n")
            continue
        print(f"Line accepted: P1 = {pt((x1, y1))}, P2 = {pt((x2, y2))}")
        return (x1, y1), (x2, y2)


# ===============================================================
# Algorithm building blocks
# ===============================================================
def calculate_region_code(point, window):
    """Return the 4-bit region code of a point (a number 0..15)."""
    x, y = point
    xmin, ymin, xmax, ymax = window
    code = 0
    if y > ymax:
        code |= TOP
    if y < ymin:
        code |= BOTTOM
    if x > xmax:
        code |= RIGHT
    if x < xmin:
        code |= LEFT
    return code


def code_text(code):
    """Region code as text, e.g. 9 -> '1001'."""
    return format(code, "04b")


def code_meaning(code):
    if code == 0:
        return "inside the window"
    names = []
    if code & TOP:
        names.append("above (Top)")
    if code & BOTTOM:
        names.append("below (Bottom)")
    if code & RIGHT:
        names.append("to the right (Right)")
    if code & LEFT:
        names.append("to the left (Left)")
    return "outside: " + " and ".join(names)


def calculate_midpoint(a, b):
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)


def classify_segment(code_a, code_b):
    """Trivial tests using the two region codes."""
    if code_a == 0 and code_b == 0:
        return "accept"          # both endpoints inside -> whole segment inside
    if code_a & code_b != 0:
        return "reject"          # both on the same outer side -> whole segment outside
    return "subdivide"           # undecided


def subdivide_segment(a, b, m):
    """Split A-B at M into two halves: (A, M) and (M, B)."""
    return (a, m), (m, b)


def segment_length(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


# ===============================================================
# Graphics
# ===============================================================
def draw_initial_scene(window, p1, p2):
    xmin, ymin, xmax, ymax = window
    (x1, y1), (x2, y2) = p1, p2

    plt.ion()
    fig, ax = plt.subplots(figsize=(9, 7))

    ax.add_patch(Rectangle((xmin, ymin), xmax - xmin, ymax - ymin,
                           fill=False, edgecolor="black", linewidth=2))
    # Original line: BLUE
    original_artists = ax.plot([x1, x2], [y1, y2], color="blue", linewidth=1.5, alpha=0.45, zorder=2)
    original_artists += ax.plot([x1, x2], [y1, y2], "o", color="black", markersize=4, zorder=3)
    ax.annotate(f"P1 {pt(p1)}", p1, textcoords="offset points", xytext=(6, 6), fontsize=8)
    ax.annotate(f"P2 {pt(p2)}", p2, textcoords="offset points", xytext=(6, 6), fontsize=8)

    all_x = [xmin, xmax, x1, x2]
    all_y = [ymin, ymax, y1, y2]
    margin = 0.1 * max(max(all_x) - min(all_x), max(all_y) - min(all_y))
    ax.set_xlim(min(all_x) - margin, max(all_x) + margin)
    ax.set_ylim(min(all_y) - margin, max(all_y) + margin)
    ax.set_aspect("equal", adjustable="box")
    ax.axhline(0, color="black", linewidth=0.8)
    ax.axvline(0, color="black", linewidth=0.8)
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.set_xlabel("X coordinate")
    ax.set_ylabel("Y coordinate")
    ax.set_title("Midpoint Subdivision Line Clipping - original line")

    legend_items = [
        Line2D([0], [0], color="black", linewidth=2, label="Clipping window"),
        Line2D([0], [0], color="blue", linewidth=1.5, alpha=0.45, label="Original line"),
        Line2D([0], [0], color="blue", linewidth=4, label="Segment being processed"),
        Line2D([0], [0], color="blue", linewidth=2, linestyle=":", label="Saved half (processed later)"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="red", markersize=10, label="Midpoint M"),
        Line2D([0], [0], marker="o", color="w", markerfacecolor="limegreen", markersize=10, label="Segment endpoints"),
        Line2D([0], [0], color="darkorange", linewidth=4, label="Accepted (visible) piece"),
        Line2D([0], [0], color="gray", linewidth=3, linestyle="--", label="Rejected piece (falls away)"),
        Line2D([0], [0], color="purple", linewidth=5, label="Final clipped line"),
    ]
    ax.legend(handles=legend_items, loc="upper left", bbox_to_anchor=(1.01, 1.0), fontsize=8)
    fig.tight_layout()

    # state = everything that changes from step to step
    state = {"artists": [], "current": None, "mid": None, "original": original_artists,
             "accepted": [], "rejected_count": 0, "pending": [], "final": None}
    plt.show(block=False)
    plt.pause(0.1)
    return fig, ax, state


def update_visualization(fig, ax, state, title):
    """Remove the old dynamic drawings and redraw them from `state`."""
    for artist in state["artists"]:
        artist.remove()
    state["artists"].clear()
    add = state["artists"].extend

    for a, b in state["pending"]:
        add(ax.plot([a[0], b[0]], [a[1], b[1]], color="blue", linestyle=":", linewidth=2, zorder=3))
    for a, b in state["accepted"]:
        add(ax.plot([a[0], b[0]], [a[1], b[1]], color="darkorange", linewidth=4, zorder=5))

    if state["current"] is not None:
        a, b = state["current"]
        add(ax.plot([a[0], b[0]], [a[1], b[1]], color="blue", linewidth=4, zorder=6))
        add(ax.plot([a[0], b[0]], [a[1], b[1]], "o", color="limegreen",
                    markersize=9, markeredgecolor="black", zorder=8))

    if state["mid"] is not None:
        m = state["mid"]
        add(ax.plot([m[0]], [m[1]], "o", color="red", markersize=10,
                    markeredgecolor="black", zorder=9))
        add([ax.annotate(f"M {pt(m)}", m, textcoords="offset points", xytext=(8, -14),
                         fontsize=8, color="red", zorder=10)])

    if state["final"] is not None:
        a, b = state["final"]
        add(ax.plot([a[0], b[0]], [a[1], b[1]], color="purple", linewidth=5, zorder=7))
        add(ax.plot([a[0], b[0]], [a[1], b[1]], "s", color="purple", markersize=8,
                    markeredgecolor="black", zorder=9))

    ax.set_title(title, fontsize=10)
    fig.canvas.draw_idle()
    plt.pause(0.05)


def animate_rejection(fig, ax, a, b, frames=30):
    """
    Rejected piece animation: the piece detaches from the line and falls down
    (gravity: distance grows with time squared) while tumbling and fading out.
    """
    ymin_axis = ax.get_ylim()[0]
    span = ax.get_ylim()[1] - ymin_axis
    # fall far enough to leave the bottom of the plot
    fall_distance = (min(a[1], b[1]) - ymin_axis) + 0.2 * span
    cx, cy = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2      # centre of the piece (rotation centre)
    spin = math.radians(50)                              # total tumble angle

    line, = ax.plot([a[0], b[0]], [a[1], b[1]], color="gray", linestyle="--",
                    linewidth=3, zorder=11)
    dots, = ax.plot([a[0], b[0]], [a[1], b[1]], "o", color="limegreen",
                    markersize=8, markeredgecolor="black", zorder=12)

    for i in range(1, frames + 1):
        t = i / frames                                   # 0 -> 1
        drop = fall_distance * t * t                     # accelerating fall
        angle = spin * t
        cos_a, sin_a = math.cos(angle), math.sin(angle)
        xs, ys = [], []
        for (x, y) in (a, b):
            rx, ry = x - cx, y - cy                      # rotate around the centre ...
            xs.append(cx + rx * cos_a - ry * sin_a)
            ys.append(cy + rx * sin_a + ry * cos_a - drop)   # ... then move down
        line.set_data(xs, ys)
        dots.set_data(xs, ys)
        line.set_alpha(1 - 0.7 * t)
        dots.set_alpha(1 - 0.7 * t)
        fig.canvas.draw_idle()
        plt.pause(0.03)

    line.remove()
    dots.remove()
    fig.canvas.draw_idle()


def wait_for_next_step(prompt="\nPress ENTER to continue..."):
    """
    Wait for ENTER in the terminal while keeping the Matplotlib window responsive.
    input() runs in a helper thread; the main thread keeps the GUI alive with plt.pause().
    """
    done = threading.Event()

    def read_enter():
        try:
            input(prompt)
        except EOFError:
            pass
        done.set()

    threading.Thread(target=read_enter, daemon=True).start()
    while not done.is_set():
        plt.pause(0.05)


# ===============================================================
# The algorithm (one loop pass = one ENTER press)
# ===============================================================
def midpoint_line_clipping(window, p1, p2, fig, ax, state):
    # From now on the line is shown as pieces (current / saved / accepted), so remove
    # the original line; otherwise a ghost would stay behind when a piece falls away.
    for artist in state["original"]:
        artist.remove()
    state["original"] = []

    stack = [(p1, p2, "ORIGINAL LINE")]    # segments still waiting to be processed
    step = 0
    subdivisions = 0

    while stack:
        a, b, label = stack.pop()
        step += 1
        state["current"] = (a, b)
        state["mid"] = None
        state["pending"] = [(s[0], s[1]) for s in stack]
        falling = None                      # set when this step rejects a piece

        print(f"\n========== STEP {step}: {label} ==========")
        print("Current endpoints:")
        code_a = calculate_region_code(a, window)
        code_b = calculate_region_code(b, window)
        print(f"  A = {pt(a)}   region code = {code_text(code_a)}  ({code_meaning(code_a)})")
        print(f"  B = {pt(b)}   region code = {code_text(code_b)}  ({code_meaning(code_b)})")
        print(f"  Bits are Top Bottom Right Left.  A AND B = {code_text(code_a & code_b)}")

        decision = classify_segment(code_a, code_b)

        if decision == "accept":
            print("Both codes are 0000 -> both endpoints are inside the window.")
            print("TRIVIAL ACCEPT: the whole segment is visible. No midpoint needed.")
            state["accepted"].append((a, b))
            state["current"] = None
            title = f"Step {step}: segment accepted"

        elif decision == "reject":
            print("The codes share a 1-bit (A AND B is not 0000) -> both endpoints are on the same outer side.")
            print("TRIVIAL REJECT: the whole segment is invisible. No midpoint needed.")
            print("The rejected piece will now be separated from the line and fall away.")
            falling = (a, b)
            state["rejected_count"] += 1
            title = f"Step {step}: segment rejected"

        else:
            print("Neither trivial accept nor trivial reject -> need the midpoint.")
            m = calculate_midpoint(a, b)
            state["mid"] = m
            print("\nCalculating midpoint:")
            print(f"  Xm = ({fmt(a[0])} + {term(b[0])}) / 2 = {fmt(m[0])}")
            print(f"  Ym = ({fmt(a[1])} + {term(b[1])}) / 2 = {fmt(m[1])}")
            print(f"  Midpoint M = {pt(m)}")
            code_m = calculate_region_code(m, window)
            print(f"  Region code of M = {code_text(code_m)}  ({code_meaning(code_m)})")
            if code_m == 0:
                print("  M is INSIDE the window, so the visible part includes M.")
            else:
                print("  M is OUTSIDE the window. That does not make the segment invisible:")
                print("  one half may still cross the window, so both halves must be checked.")

            if segment_length(a, b) < TOLERANCE:
                print(f"\nThe segment length is {fmt(segment_length(a, b))}, below the tolerance {fmt(TOLERANCE)}.")
                print("It is too small to subdivide further, so we decide using M:")
                if code_m == 0:
                    print("  M inside -> keep this tiny piece (ACCEPT).")
                    state["accepted"].append((a, b))
                else:
                    print("  M outside -> drop this tiny piece (REJECT).")
                    print("  The rejected piece will now be separated from the line and fall away.")
                    falling = (a, b)
                    state["rejected_count"] += 1
                title = f"Step {step}: tolerance reached"
            else:
                subdivisions += 1
                first, second = subdivide_segment(a, b, m)
                print(f"\nSUBDIVISION #{subdivisions}: split into A-M and M-B.")
                print(f"  Process FIRST : A-M = {pt(first[0])} to {pt(first[1])}")
                print(f"  Save for LATER: M-B = {pt(second[0])} to {pt(second[1])}")
                # push the second half first so the first half is popped next
                stack.append((second[0], second[1], "SAVED SECOND HALF (M-B of an earlier split)"))
                stack.append((first[0], first[1], "FIRST HALF (A-M of the previous split)"))
                title = f"Step {step}: midpoint M, subdivision #{subdivisions}"
                state["pending"] = [(s[0], s[1]) for s in stack[:-1]]   # saved halves only

        update_visualization(fig, ax, state, title)

        if falling is not None:
            plt.pause(0.7)                  # let the student see the piece first
            state["current"] = None         # detach it from the line ...
            state["mid"] = None
            update_visualization(fig, ax, state, title)
            animate_rejection(fig, ax, falling[0], falling[1])   # ... and let it fall

        wait_for_next_step()

    # ---------------- final result ----------------
    pieces = state["accepted"]
    result = {"status": None, "clipped": None, "subdivisions": subdivisions,
              "rejected": state["rejected_count"]}
    if not pieces:
        result["status"] = "REJECTED (completely outside)"
    else:
        # parameter t along P1->P2 for every accepted endpoint; the clipped line spans min..max
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        t_of = lambda p: ((p[0] - p1[0]) * dx + (p[1] - p1[1]) * dy) / (dx * dx + dy * dy)
        points = [p for piece in pieces for p in piece]
        start = min(points, key=t_of)
        end = max(points, key=t_of)
        result["clipped"] = (start, end)
        result["status"] = "ACCEPTED (completely inside)" if subdivisions == 0 else "PARTIALLY CLIPPED"
    return result


# ===============================================================
# Main
# ===============================================================
def main():
    window = get_window_coordinates()
    p1, p2 = get_line_coordinates()
    fig, ax, state = draw_initial_scene(window, p1, p2)

    wait_for_next_step("\nWindow and (blue) line are drawn.\nPress ENTER to calculate the first midpoint...")
    result = midpoint_line_clipping(window, p1, p2, fig, ax, state)

    print("\n========== FINAL RESULT ==========")
    print(f"Original line : P1 = {pt(p1)}, P2 = {pt(p2)}")
    print(f"Status        : {result['status']}")
    print(f"Subdivisions  : {result['subdivisions']}")
    print(f"Rejected pieces (fell away): {result['rejected']}")
    if result["clipped"]:
        s, e = result["clipped"]
        print(f"Clipped line  : {pt(s)} to {pt(e)}   (accurate to about {fmt(TOLERANCE)} unit)")
        state["final"] = result["clipped"]
    else:
        print("Clipped line  : none (nothing is visible)")
    state["current"] = None
    state["mid"] = None
    state["pending"] = []
    update_visualization(fig, ax, state, f"Final result: {result['status']}")

    wait_for_next_step("\nPress ENTER to close the plot...")
    plt.close("all")


if __name__ == "__main__":
    main()