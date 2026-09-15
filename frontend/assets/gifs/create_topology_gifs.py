from PIL import Image, ImageDraw, ImageFont
import math
import os

# ============================================================
# CYBER MASTER - TOPOLOGY GIF GENERATOR
# ============================================================

OUTPUT_DIR = r"D:\Cyber_Master\frontend\assets\images"

os.makedirs(OUTPUT_DIR, exist_ok=True)

WIDTH = 900
HEIGHT = 520
FRAMES = 24

BG = (5, 8, 18)
CYAN = (0, 234, 255)
PURPLE = (168, 85, 247)
PINK = (255, 70, 180)
GREEN = (0, 255, 150)
WHITE = (235, 250, 255)
GRAY = (130, 150, 170)


def font(size):
    try:
        return ImageFont.truetype("arial.ttf", size)
    except:
        return ImageFont.load_default()


TITLE_FONT = font(30)
LABEL_FONT = font(20)
SMALL_FONT = font(16)


def create_base(title):
    img = Image.new("RGB", (WIDTH, HEIGHT), BG)
    draw = ImageDraw.Draw(img)

    draw.text(
        (WIDTH // 2, 25),
        title,
        fill=CYAN,
        font=TITLE_FONT,
        anchor="ma"
    )

    draw.text(
        (WIDTH // 2, 62),
        "CYBER MASTER • NETWORK TOPOLOGY",
        fill=GRAY,
        font=SMALL_FONT,
        anchor="ma"
    )

    return img, draw


def node(draw, x, y, label, number, glow=CYAN):
    # Outer glow circles
    for r, alpha in [(34, 35), (29, 60), (24, 100)]:
        draw.ellipse(
            (x-r, y-r, x+r, y+r),
            outline=glow,
            width=2
        )

    draw.ellipse(
        (x-18, y-18, x+18, y+18),
        fill=(10, 20, 35),
        outline=glow,
        width=3
    )

    draw.text(
        (x, y),
        str(number),
        fill=WHITE,
        font=SMALL_FONT,
        anchor="mm"
    )

    draw.text(
        (x, y+42),
        label,
        fill=WHITE,
        font=LABEL_FONT,
        anchor="ma"
    )


def moving_dot(draw, x, y, color):
    draw.ellipse(
        (x-7, y-7, x+7, y+7),
        fill=color
    )


def line(draw, p1, p2, fill=CYAN, width=3):
    draw.line(
        (p1[0], p1[1], p2[0], p2[1]),
        fill=fill,
        width=width
    )


# ============================================================
# STAR TOPOLOGY
# ============================================================

def make_star():
    frames = []

    center = (450, 270)

    devices = [
        (450, 130, "PC 1", 1),
        (680, 210, "PC 2", 2),
        (650, 390, "PC 3", 3),
        (250, 390, "PC 4", 4),
        (220, 210, "PC 5", 5),
    ]

    for frame in range(FRAMES):
        img, draw = create_base("STAR TOPOLOGY")

        for x, y, _, _ in devices:
            line(draw, center, (x, y))

        node(draw, center[0], center[1], "SWITCH", "S", PURPLE)

        for x, y, label, num in devices:
            node(draw, x, y, label, num, CYAN)

        # Animated packet
        target = frame % len(devices)
        tx, ty, _, _ = devices[target]

        t = (frame % 12) / 12
        if frame >= 12:
            t = 1 - t

        x = center[0] + (tx - center[0]) * t
        y = center[1] + (ty - center[1]) * t

        moving_dot(draw, x, y, GREEN)

        frames.append(img)

    save_gif(frames, "star-topology.gif")


# ============================================================
# MESH TOPOLOGY
# ============================================================

def make_mesh():
    frames = []

    devices = [
        (300, 150, "PC 1", 1),
        (600, 150, "PC 2", 2),
        (700, 350, "PC 3", 3),
        (450, 420, "PC 4", 4),
        (200, 350, "PC 5", 5),
    ]

    connections = []

    for i in range(len(devices)):
        for j in range(i + 1, len(devices)):
            connections.append((i, j))

    for frame in range(FRAMES):
        img, draw = create_base("MESH TOPOLOGY")

        for i, j in connections:
            line(
                draw,
                (devices[i][0], devices[i][1]),
                (devices[j][0], devices[j][1]),
                PURPLE,
                2
            )

        for x, y, label, num in devices:
            node(draw, x, y, label, num, CYAN)

        connection = connections[frame % len(connections)]
        x1, y1, _, _ = devices[connection[0]]
        x2, y2, _, _ = devices[connection[1]]

        t = (frame % 12) / 12

        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t

        moving_dot(draw, x, y, PINK)

        frames.append(img)

    save_gif(frames, "mesh-topology.gif")


# ============================================================
# BUS TOPOLOGY
# ============================================================

def make_bus():
    frames = []

    devices = [
        (180, 180, "PC 1", 1),
        (320, 180, "PC 2", 2),
        (460, 180, "PC 3", 3),
        (600, 180, "PC 4", 4),
        (740, 180, "PC 5", 5),
    ]

    bus_y = 300

    for frame in range(FRAMES):
        img, draw = create_base("BUS TOPOLOGY")

        # Main backbone
        line(draw, (120, bus_y), (780, bus_y), CYAN, 5)

        for x, y, label, num in devices:
            line(draw, (x, y+25), (x, bus_y), PURPLE, 3)
            node(draw, x, y, label, num, CYAN)

        # Packet moving along backbone
        packet_x = 140 + ((frame * 35) % 620)

        moving_dot(draw, packet_x, bus_y, GREEN)

        draw.text(
            (450, 430),
            "Shared communication backbone",
            fill=GRAY,
            font=LABEL_FONT,
            anchor="ma"
        )

        frames.append(img)

    save_gif(frames, "bus-topology.gif")


# ============================================================
# RING TOPOLOGY
# ============================================================

def make_ring():
    frames = []

    devices = []

    center_x = 450
    center_y = 270
    radius_x = 260
    radius_y = 150

    for i in range(6):
        angle = math.radians(i * 60 - 90)

        x = center_x + radius_x * math.cos(angle)
        y = center_y + radius_y * math.sin(angle)

        devices.append(
            (int(x), int(y), f"PC {i+1}", i+1)
        )

    for frame in range(FRAMES):
        img, draw = create_base("RING TOPOLOGY")

        for i in range(len(devices)):
            j = (i + 1) % len(devices)

            line(
                draw,
                (devices[i][0], devices[i][1]),
                (devices[j][0], devices[j][1]),
                PURPLE,
                3
            )

        for x, y, label, num in devices:
            node(draw, x, y, label, num, CYAN)

        # Packet moves around ring
        index = frame % len(devices)
        next_index = (index + 1) % len(devices)

        x1, y1, _, _ = devices[index]
        x2, y2, _, _ = devices[next_index]

        t = (frame % 6) / 6

        x = x1 + (x2 - x1) * t
        y = y1 + (y2 - y1) * t

        moving_dot(draw, x, y, PINK)

        frames.append(img)

    save_gif(frames, "ring-topology.gif")


# ============================================================
# TREE TOPOLOGY
# ============================================================

def make_tree():
    frames = []

    root = (450, 130)

    switches = [
        (280, 260),
        (620, 260)
    ]

    computers = [
    (180, 410, "PC 1", 1),
    (280, 410, "PC 2", 2),
    (380, 410, "PC 3", 3),
    (520, 410, "PC 4", 4),
    (620, 410, "PC 5", 5),
    (720, 410, "PC 6", 6)
]   

    for frame in range(FRAMES):
        img, draw = create_base("TREE TOPOLOGY")

        # Root to switches
        for sw in switches:
            line(draw, root, sw, PURPLE, 3)

        # Switch to computers
        for i in range(3):
            line(
                draw,
                switches[0],
                computers[i],
                CYAN,
                3
            )

        for i in range(3, 6):
            line(
                draw,
                switches[1],
                computers[i],
                CYAN,
                3
            )

        node(draw, root[0], root[1], "CORE", "C", PINK)

        node(
            draw,
            switches[0][0],
            switches[0][1],
            "SW 1",
            "S",
            PURPLE
        )

        node(
            draw,
            switches[1][0],
            switches[1][1],
            "SW 2",
            "S",
            PURPLE
        )

        for x, y, label, num in computers:
            node(draw, x, y, label, num, CYAN)

        # Animated packet
        path = [
            root,
            switches[frame % 2],
            computers[(frame // 2) % 6]
        ]

        segment = frame % 12

        if segment < 6:
            p1 = path[0]
            p2 = path[1]
            t = segment / 6
        else:
            p1 = path[1]
            p2 = path[2]
            t = (segment - 6) / 6

        x = p1[0] + (p2[0] - p1[0]) * t
        y = p1[1] + (p2[1] - p1[1]) * t

        moving_dot(draw, x, y, GREEN)

        frames.append(img)

    save_gif(frames, "tree-topology.gif")


# ============================================================
# SAVE GIF
# ============================================================

def save_gif(frames, filename):
    path = os.path.join(OUTPUT_DIR, filename)

    frames[0].save(
        path,
        save_all=True,
        append_images=frames[1:],
        duration=90,
        loop=0
    )

    print("Created:", path)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    print()
    print("==============================================")
    print(" CYBER MASTER TOPOLOGY GIF GENERATOR")
    print("==============================================")
    print()

    make_star()
    make_mesh()
    make_bus()
    make_ring()
    make_tree()

    print()
    print("==============================================")
    print(" ALL 5 GIFs CREATED SUCCESSFULLY")
    print("==============================================")
    print()
    print("Location:")
    print(OUTPUT_DIR)
    print()