import math

from PIL import Image, ImageDraw

from .engine import (
    COLORS, Camera, W, H, arrow, backdrop, cubic_path, ease_in_out, ease_out,
    font, lerp, multiline, project_card, rgb, rounded, title, token,
)
from .brand import BrandIntro, BrandOutro


_BRAND_INTRO = BrandIntro()
_BRAND_OUTRO = BrandOutro()
_OUTRO_SOURCES = [(155, 590), (410, 590), (670, 590), (925, 590), (540, 790)]


def _draw_bg(kind):
    image = backdrop(kind)
    return image, ImageDraw.Draw(image)


def _ring(draw, camera, cx, cy, z, rx, ry, color, width=8, phase=0):
    pts = []
    for i in range(73):
        a = 2 * math.pi * i / 72 + phase
        pts.append(camera.project(cx + math.cos(a) * rx, cy + math.sin(a) * ry, z)[:2])
    draw.line(pts, fill=rgb(color), width=width, joint="curve")


def _label(draw, value, xy, size=34, color=None):
    draw.text(xy, value, font=font(size), fill=rgb(color or COLORS["cyan"]), anchor="mm")


def shot01(local, cap):
    image, d = _draw_bg("night")
    cam = Camera(z=lerp(-280, 250, ease_in_out(local / 3.5)),
                 yaw=math.sin(local * 0.6) * 0.06)
    # First 3 seconds: answer, token fracture, and next-token selection are one continuous action.
    question_p = ease_out(min(1.0, local / 0.42))
    d.text((540, 420), "CHATGPT ANSWER", font=font(int(72 + 14 * question_p)),
           fill=rgb(COLORS["white"]), anchor="mm")
    d.text((540, 510), "KAISE BANATA HAI?", font=font(64),
           fill=rgb(COLORS["cyan"]), anchor="mm")

    fracture = ease_in_out((local - 0.65) / 1.15)
    answer_y = int(lerp(820, 860, fracture))
    answer_width = int(lerp(860, 820, fracture))
    answer_height = int(lerp(280, 230, fracture))
    rounded(d, (540-answer_width//2, answer_y-answer_height//2,
                540+answer_width//2, answer_y+answer_height//2),
            rgb(COLORS["white"]), COLORS["cyan"], 36, 6)
    d.text((540, answer_y-62), "EXPLAIN AI", font=font(38),
           fill=rgb(COLORS["ink"]), anchor="mm")
    d.text((540, answer_y+15), "in simple words", font=font(58),
           fill=rgb(COLORS["blue"]), anchor="mm")

    if local >= 1.18:
        separation = ease_out((local - 1.18) / 0.72)
        chips = [("Explain", 210), ("AI", 540), ("simple", 870)]
        for i, (word, x) in enumerate(chips):
            tx = lerp(540, x, separation)
            ty = lerp(answer_y+15, 1120 + (i%2)*64, separation)
            width = int(lerp(650, 250, separation))
            token(d, cam, tx, ty, lerp(80, 180, separation), word,
                  (width, int(lerp(220, 150, separation))),
                  COLORS["cyan"] if i == 0 else COLORS["violet"],
                  yaw=lerp(0, (i-1)*0.06, separation),
                  text_size=int(lerp(78, 54, separation)))

    selection = ease_out((local - 2.25) / 0.78)
    if selection > 0:
        x = int(lerp(870, 540, selection))
        y = int(lerp(1120, 1320, selection))
        token(d, cam, x, y, lerp(180, 20, selection), "next",
              (int(lerp(260, 190, selection)), int(lerp(150, 120, selection))),
              COLORS["cyan"], yaw=lerp(0.06, 0, selection),
              text_size=int(lerp(54, 48, selection)))
        d.line((x, y-90, 540, 1320), fill=rgb(COLORS["cyan"]), width=6)
    _BRAND_INTRO.draw(image, local)
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def shot02(local, cap):
    image, d = _draw_bg("paper")
    cam = Camera(x=lerp(-60, 170, ease_in_out(local / 3.5)),
                 z=lerp(-120, 110, ease_in_out(local / 3.5)), yaw=-0.08)
    _label(d, "THE QUESTION BECOMES DATA", (540, 500), 43, COLORS["ink"])
    p = ease_out(local / 0.65)
    card_x = lerp(-320, 540 + cam.x, p)
    extraction = ease_out((local - 0.55) / 0.85)
    card_scale = 1 - .94 * extraction
    if card_scale > .1:
        project_card(d, cam, (card_x, lerp(720, 520, extraction)),
                     (int(850*card_scale), int(370*card_scale)),
                     lerp(-90, 280, extraction),
                     "Explain AI in simple words", rgb(COLORS["white"]), COLORS["blue"],
                     COLORS["ink"], yaw=-0.08, pitch=0.025,
                     text_size=int(54*card_scale))
    # The text is peeled into three coherent strips, then follows a curved route.
    words = ["Explain AI", "in simple", "words"]
    for i, word in enumerate(words):
        lag = 0.55 + i * 0.16
        progress = ease_in_out((local - lag) / 0.9)
        p0 = (card_x + (i - 1) * 175,
              lerp(720, 520, extraction) + (i - 1) * 72)
        p1 = (540 + (i - 1) * 130, 800 + i * 45)
        p2 = (790, 1060 + i * 30)
        p3 = (540, 1370)
        px, py = cubic_path(p0, p1, p2, p3, 32)[int(progress * 31)]
        if local > lag and progress < .97:
            shrink = 1 - .3 * ease_out((progress - .7) / .27)
            half_w = int(260 * shrink)
            half_h = int(42 * shrink)
            d.rounded_rectangle((px-half_w, py-half_h, px+half_w, py+half_h),
                                radius=max(4, int(20*shrink)),
                                fill=rgb(COLORS["white"]), outline=rgb(COLORS["cyan"]), width=4)
            d.text((px, py), word, font=font(44*shrink),
                   fill=rgb(COLORS["ink"]), anchor="mm")
    # Aperture inherits the strips' destination.
    aperture = ease_out((local - 1.7) / 1.0)
    _ring(d, cam, 540, 1330, 80 + aperture * 300,
          220 + aperture * 70, 120 + aperture * 40, COLORS["cyan"], 10)
    if local >= 1.8:
        settle = ease_out((local - 1.8) / 0.55)
        for i, word in enumerate(words):
            x = 270 + i * 270
            y = 1320 + (i % 2) * 70
            scale = lerp(0.72, 1.0, settle)
            token(d, cam, x, y, 80 + aperture * 300, word,
                  (int(250 * scale), int(140 * scale)),
                  COLORS["cyan"] if i == 0 else COLORS["blue"],
                  yaw=(i - 1) * 0.04, text_size=int(42 * scale))
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def shot03(local, cap):
    image, d = _draw_bg("violet")
    cam = Camera(z=lerp(-80, 110, ease_in_out(local / 3.5)),
                 yaw=lerp(-0.04, 0.06, local / 3.5),
                 pitch=0.025 * math.sin(local * 1.2))
    title(d, "TEXT  →  TOKENS", 170, 70, COLORS["white"])
    _label(d, "SIMPLIFIED ILLUSTRATION", (540, 500), 32, COLORS["mint"])
    # One readable sentence fractures into an ordered, spatial token ribbon.
    if local < .72:
        size = 85
        d.text((540, 850), "Explain AI", font=font(size), fill=rgb(COLORS["white"]), anchor="mm")
        d.text((540, 960), "in simple words", font=font(size), fill=rgb(COLORS["white"]), anchor="mm")
    labels = ["Explain", "AI", "in", "simple", "words"]
    targets = [(190, 880), (540, 870), (890, 880), (350, 1160), (730, 1160)]
    if local <= 2.35:
        for i, (word, target) in enumerate(zip(labels, targets)):
            separation = ease_out((local - (.78 + i * .2)) / .5)
            if local < .78 + i * .2:
                continue
            origin = (540 + (i - 2) * 17, 905 + (i - 2) * 17)
            x = lerp(origin[0], target[0], separation)
            y = lerp(origin[1], target[1], separation)
            z = lerp(-100, (i % 2) * 38 - 12, separation)
            width = 300 if i in (0, 3) else 220
            tile(d, cam, x, y, z, word, (width, 158),
                 COLORS["cyan"] if i == 0 else COLORS["blue"],
                 yaw=lerp((i-2)*.08, 0, separation), text_size=56)
    else:
        # The ordered chips feed the same leading token into the tunnel aperture.
        travel = ease_in_out((local - 2.35) / 1.15)
        p0, p1, p2, p3 = (190, 880), (170, 1140), (430, 1260), (540, 1330)
        path = cubic_path(p0, p1, p2, p3, 48)
        progress = int(travel * 47)
        d.line(path[:progress + 1], fill=rgb(COLORS["cyan"]), width=8)
        x, y = path[progress]
        z = lerp(-12, 240, travel)
        size = int(300 + 30 * travel)
        tile(d, cam, x, y, z, "Explain", (size, 158), COLORS["cyan"],
             yaw=lerp(0, .04, travel), text_size=56)
        for j in range(4):
            trail_t = max(0, travel - (j + 1) * .18)
            tx, ty = cubic_path(p0, p1, p2, p3, 48)[int(trail_t * 47)]
            r = int(12 - j * 2)
            d.ellipse((tx-r, ty-r, tx+r, ty+r),
                      fill=rgb(COLORS["violet"] if j % 2 else COLORS["cyan"]))
    if local > 1.75:
        _label(d, "A TOKEN CAN BE A WORD OR PART", (540, 1400), 34, COLORS["mint"])
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def tile(draw, cam, x, y, z, label, size, accent, yaw=0, pitch=0, text_size=62):
    return token(draw, cam, x, y, z, label, size, accent, yaw=yaw, pitch=pitch,
                 text_size=text_size)


def shot04(local, cap):
    image, d = _draw_bg("model")
    cam = Camera(x=18 * math.sin(local * 0.8), y=0,
                 z=lerp(110, 500, ease_in_out(local / 3.5)),
                 yaw=lerp(-0.12, 0.18, local / 3.5),
                 pitch=0.035 * math.sin(local * 0.8))
    # Stacked elliptical contours form a specific aperture, not a generic node cloud.
    for i in range(7):
        z = 1700 - i * 190
        rx = 690 - i * 40
        ry = 350 - i * 20
        color = COLORS["cyan"] if i % 2 == 0 else COLORS["blue"]
        _ring(d, cam, 540, 1020, z, rx, ry, color, 7,
              phase=i * 0.045 + local * 0.035)
    _label(d, "PROMPT  +  CONTEXT", (540, 170), 46, COLORS["white"])
    # A single selected tile follows the tunnel centerline; the rings carry the depth.
    progress = ease_in_out(local / 3.5)
    depth = cam.z + 130
    y = lerp(1330, 940, progress)
    size = int(330)
    token(d, cam, 540, y, depth, "Explain", (size, int(size * .48)),
          COLORS["cyan"], yaw=.04*math.sin(local), text_size=58)
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def shot05(local, cap):
    image, d = _draw_bg("violet")
    cam = Camera(z=lerp(300, -70, ease_in_out(local / 3.5)),
                 yaw=0.12 * math.sin(local * 0.65))
    _label(d, "WHAT COMES NEXT?", (540, 500), 48, COLORS["white"])
    _ring(d, cam, 540, 930, 90, 300, 180, COLORS["blue"], 8, local * 0.08)
    opts = [("helpful", -280, -110, COLORS["violet"]),
            ("clear", 0, 120, COLORS["cyan"]),
            ("simple", 280, -90, COLORS["blue"])]
    for i, (word, ox, oy, accent) in enumerate(opts):
        fan = ease_out(local / 0.75)
        x = 540 + ox * fan
        y = 900 + oy * fan + 30 * math.sin(local * 1.4 + i)
        z = 140 + 130 * math.sin(local * 1.1 + i * 2)
        tile(d, cam, x, y, z, word, (280, 190), accent,
             yaw=(i-1)*0.15, pitch=0.025*math.sin(local+i), text_size=66)
    _label(d, "POSSIBLE NEXT TOKENS", (540, 1370), 36, COLORS["mint"])
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def _screen_world(camera, x, y, z=0):
    scale = camera.focal / max(200, camera.focal + z - camera.z)
    return (W / 2 + camera.x + (x - W / 2) / scale,
            H / 2 + camera.y + (y - H / 2) / scale)


def _sequence_caption(draw, value):
    if not value:
        return
    f = font(68)
    words = value.split()
    lines, line = [], ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=f)[2] > 900 and line:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    line_height = 78
    top = 1438
    height = len(lines) * line_height + 36
    rounded(draw, (70, top, 1010, top + height), rgb(COLORS["night"]),
            COLORS["cyan"], 26, 4)
    for index, text in enumerate(lines):
        draw.text((540, top + 18 + index * line_height), text, font=f,
                  fill=rgb(COLORS["white"]), anchor="ma")


def _sequence_header(draw, title_text, subtitle, subtitle_y=450):
    title_font_size = 82
    while title_font_size > 54:
        title_font = font(title_font_size)
        if draw.textbbox((0, 0), title_text, font=title_font)[2] <= 960:
            break
        title_font_size -= 2
    draw.text((540, 170), title_text, font=font(title_font_size),
              fill=rgb(COLORS["white"]), anchor="mm")
    draw.text((540, subtitle_y), subtitle, font=font(34),
              fill=rgb(COLORS["mint"]), anchor="mm")


def _answer_chip_centers(words):
    left, top, right, bottom = 82, 1100, 998, 1410
    available = right - left - 76
    text_sizes = [font(48).getlength(word) + 60 for word in words]
    gap = 12
    scale = min(1.0, (available - gap * (len(words) - 1)) / sum(text_sizes)) if words else 1.0
    widths = [int(size * scale) for size in text_sizes]
    x = left + 38
    centers = []
    for width in widths:
        centers.append(x + width / 2)
        x += width + gap
    return centers


def _draw_answer_rail(draw, words, show_empty=True, hero=0.0):
    left, right, bottom = 82, 998, 1410
    top = int(lerp(1100, 840, hero))
    rounded(draw, (left, top, right, bottom), rgb("#0B1730"),
            COLORS["cyan"], 38, 6)
    draw.text((left + 38, top + 34), "REPLY", font=font(38 + 8 * hero),
              fill=rgb(COLORS["mint"]), anchor="lm")
    draw.text((right - 36, top + 34), f"{len(words)} TOKEN" + ("S" if len(words) != 1 else ""),
              font=font(30 + 6 * hero), fill=rgb(COLORS["muted"]), anchor="rm")
    baseline = bottom - 110
    if not words:
        draw.line((left + 38, baseline, right - 38, baseline),
                  fill=rgb("#34496B"), width=4)
        if show_empty:
            draw.text((540, baseline), "EMPTY REPLY RAIL",
                      font=font(38), fill=rgb(COLORS["muted"]), anchor="mm")
        return
    draw.line((left + 38, baseline, right - 38, baseline),
              fill=rgb("#34496B"), width=4)

    text_size = 48 + 22 * hero
    text_sizes = [font(text_size).getlength(word) + 60 for word in words]
    gap = 12
    available = right - left - 76
    scale = min(1.0, (available - gap * (len(words) - 1)) / sum(text_sizes))
    widths = [int(size * scale) for size in text_sizes]
    x = left + 38
    for word, width in zip(words, widths):
        box_height = int((132 + 58 * hero) * scale)
        rounded(draw, (int(x), baseline - box_height // 2,
                       int(x + width), baseline + box_height // 2),
                rgb(COLORS["navy"]), COLORS["cyan"], 19, 4)
        draw.text((x + width / 2, baseline), word,
                  font=font(text_size * scale), fill=rgb(COLORS["white"]), anchor="mm")
        x += width + gap


def _choice_card(draw, camera, label, score, center_y, depth,
                 width=910, height=210, selected=False, scale=1.0):
    x, y = _screen_world(camera, 540, center_y, depth)
    color = COLORS["cyan"] if selected else COLORS["blue"]
    fill = rgb("#123A4A" if selected else COLORS["navy"])
    project_card(draw, camera, (x, y), (width * scale, height * scale), depth,
                 fill=fill, edge=color, yaw=0.025 if selected else -0.018)
    px, py, projected_scale = camera.project(x, y, depth)
    text_color = COLORS["white"]
    draw.text((px - 140 * projected_scale, py), label,
              font=font(100 * projected_scale * scale),
              fill=rgb(text_color), anchor="mm")
    draw.text((px + 305 * projected_scale, py), f"{score}%",
              font=font(52 * projected_scale * scale),
              fill=rgb(COLORS["gold"] if selected else COLORS["muted"]),
              anchor="mm")


def shot06(local, cap):
    image, d = _draw_bg("night")
    camera = Camera(z=lerp(-35, 80, ease_in_out(local / 3.5)), yaw=0)
    d.text((540, 170), "CONTEXT  →  NEXT TOKEN",
           font=font(64), fill=rgb(COLORS["white"]), anchor="mm")

    input_progress = ease_out(local / 1.05)
    input_words = ["Explain AI", "in simple", "words"]
    input_x = [210, 540, 870]
    for i, (word, tx) in enumerate(zip(input_words, input_x)):
        sx = lerp(tx - 150, tx, input_progress)
        sy = lerp(520, 650, input_progress)
        width = 280 if i != 2 else 360
        token(d, camera, sx, sy, lerp(-80, 130, input_progress), word,
              (width, 150), COLORS["cyan"] if i == 1 else COLORS["blue"],
              yaw=lerp(-0.08 + i * 0.04, 0, input_progress),
              text_size=52)

    model_p = ease_out((local - 0.82) / 0.55)
    if model_p > 0 and local < 1.55:
        cx, cy = 540, 980
        r = int(170 + 30 * model_p)
        d.ellipse((cx-r, cy-r, cx+r, cy+r),
                  outline=rgb(COLORS["violet"]), width=10)
        d.ellipse((cx-r+38, cy-r+38, cx+r-38, cy+r-38),
                  outline=rgb(COLORS["cyan"]), width=6)
        d.text((cx, cy), "MODEL", font=font(58),
               fill=rgb(COLORS["white"]), anchor="mm")

    selection = ease_out((local - 1.55) / 0.85)
    if selection > 0:
        _label(d, "ILLUSTRATIVE SCORES", (540, 400), 34, COLORS["mint"])
        choices = [("AI", 58), ("models", 27), ("it", 15)]
        for i, (word, score) in enumerate(choices):
            y = 744 + i * 145
            chosen = i == 0
            chosen_p = ease_out((selection - i * 0.08) / max(0.01, 1 - i * 0.08))
            width = int(lerp(760, 900, chosen_p)) if chosen else 620
            height = int(lerp(110, 135, chosen_p)) if chosen else 125
            color = COLORS["cyan"] if chosen else COLORS["blue"]
            if chosen and local >= 2.15:
                continue
            rounded(d, (540-width//2, y-height//2, 540+width//2, y-height//2+height),
                    rgb(COLORS["navy"]), color, 28, 7 if chosen else 4)
            d.text((540-width//2+70, y), word, font=font(72 if chosen else 54),
                   fill=rgb(COLORS["white"]), anchor="lm")
            d.text((540+width//2-55, y), f"{score}%", font=font(42),
                   fill=rgb(COLORS["gold"] if chosen else COLORS["muted"]), anchor="rm")

        selected_p = ease_out((local - 2.15) / 0.75)
        if selected_p > 0:
            y = int(lerp(744, 1040, selected_p))
            scale = lerp(1.0, 1.20, selected_p)
            width = int(520 * scale)
            height = int(lerp(135, 100, selected_p))
            rounded(d, (540-width//2, y-height//2, 540+width//2, y-height//2+height),
                    rgb("#123A4A"), COLORS["cyan"], 34, 8)
            d.text((540, y), "AI", font=font(108),
                   fill=rgb(COLORS["white"]), anchor="mm")
    _draw_answer_rail(d, [], show_empty=True)
    if cap:
        _sequence_caption(d, cap)
    return image


def shot07(local, cap):
    image, d = _draw_bg("gold")
    d.text((540, 170), "SELECTED TOKEN  →  OUTPUT",
           font=font(64), fill=rgb(COLORS["white"]), anchor="mm")
    camera = Camera(z=lerp(-30, 70, ease_in_out(local / 4)))
    hero = ease_out((local - 0.15) / 1.15)
    selected_y = int(lerp(1040, 1288, ease_in_out((local - 0.15) / 2.0)))
    selected_x = int(lerp(540, 540, hero))
    width = int(lerp(720, 520, hero))
    height = int(lerp(260, 220, hero))
    docked = local >= 2.2
    hero = ease_out((local - 2.2) / 0.65) if docked else 0
    _draw_answer_rail(d, ["AI"] if docked else [], show_empty=local < 2.2, hero=hero)
    if not docked:
        rounded(d, (selected_x-width//2, selected_y-height//2,
                    selected_x+width//2, selected_y+height//2),
                rgb("#123A4A"), COLORS["cyan"], 34, 9)
        d.text((selected_x, selected_y), "AI", font=font(92),
               fill=rgb(COLORS["white"]), anchor="mm")
    if cap:
        _sequence_caption(d, cap)
    return image


def shot08(local, cap):
    image, d = _draw_bg("model")
    cycles = [
        (0.00, 0.68, ("can", "will", "might"), 0),
        (0.72, 0.58, ("learn", "help", "work"), 0),
        (1.34, 0.50, ("from", "with", "about"), 0),
        (1.88, 0.42, ("examples", "data", "patterns"), 0),
    ]
    camera = Camera(
        x=lerp(-85, 80, ease_in_out(local / 4.5)),
        y=lerp(20, -25, ease_in_out(local / 4.5)),
        z=lerp(-85, 80, ease_in_out(local / 4.5)),
    )
    _sequence_header(d, "REPEAT, FASTER",
                     "ILLUSTRATIVE SCORES — NOT MODEL OUTPUT", subtitle_y=405)
    current = max(i for i, (start, _, _, _) in enumerate(cycles)
                  if start <= local) if local >= 0 else 0
    completed = [
        cycles[i][2][cycles[i][3]]
        for i, (start, duration, _, _) in enumerate(cycles)
        if local >= start + duration - 0.015
    ]
    answer = ["AI"] + completed
    _draw_answer_rail(d, answer)

    start, duration, choices, selected_index = cycles[current]
    phase = max(0.0, min(1.0, (local - start) / duration))
    selected_word = choices[selected_index]
    row_y = [555, 755, 955]
    entrance = ease_out((local - start) / 0.12)
    if entrance > 0:
        scale = lerp(0.72, 1.0, entrance)
        for index, word in enumerate(choices):
            if phase >= 0.27 and index == selected_index:
                continue
            score = 58 if index == selected_index else (27 if index == (selected_index + 1) % 3 else 15)
            _choice_card(d, camera, word, score,
                         row_y[index], -15 + index * 12,
                         width=900, height=146,
                         selected=index == selected_index and phase < 0.27,
                         scale=scale)

    if 0.27 <= phase < 1:
        flight = ease_in_out((phase - 0.27) / 0.73)
        from_y = row_y[selected_index]
        target_x = _answer_chip_centers(answer + [selected_word])[-1]
        target_y = 1300
        path = cubic_path((540, from_y), (430, from_y + 180),
                          (target_x + 120, target_y - 200),
                          (target_x, target_y), 48)
        point = path[int(flight * 47)]
        depth = lerp(260, 0, flight)
        world_x, world_y = _screen_world(camera, point[0], point[1], depth)
        chip_width = max(130, min(235, int(font(48).getlength(selected_word) + 60)))
        card_width = lerp(900, chip_width, flight)
        card_height = lerp(146, 130, flight)
        token(d, camera, world_x, world_y, depth, selected_word,
              (int(card_width), int(card_height)),
              COLORS["cyan"] if flight > 0.72 else COLORS["violet"],
              yaw=lerp(-0.05, 0, flight), text_size=int(90 - 40 * flight))
    if cap:
        _sequence_caption(d, cap)
    return image


def shot09(local, cap):
    image, d = _draw_bg("answer")
    rounded(d, (48, 360, 1032, 1460), rgb(COLORS["white"]), COLORS["cyan"], 50, 5)
    _label(d, "EXPLAIN AI  /  SIMPLE REPLY", (540, 540), 35, "#3151AC")
    phrases = [("AI", COLORS["ink"]), ("can learn", "#3151AC"),
               ("from", COLORS["ink"]), ("examples.", "#11737B")]
    y = 690
    for i, (phrase, color) in enumerate(phrases):
        visible = ease_out((local - 0.25 - i * 0.38) / 0.6)
        size = int(88 * visible)
        if size:
            d.text((540, y + i * 145), phrase, font=font(size), fill=rgb(color), anchor="mm")
    # Soft focus resolves into stillness for a clean comprehension payoff.
    if local > 2.7:
        _label(d, "GENERATED ONE TOKEN AT A TIME", (540, 1295), 32, COLORS["ink"])
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def shot10(local, cap):
    image, d = _draw_bg("warning")
    cam = Camera(z=lerp(160, -80, ease_in_out(local/4.5)), yaw=0.08*math.sin(local))
    _label(d, "CONFIDENCE IS NOT PROOF", (540, 170), 43, COLORS["white"])
    page = ease_in_out(local / 1.15)
    # The apparent check is a single gold path; a timed fracture turns it into warning.
    pts = [(300, 850), (450, 1010), (790, 640)]
    thickness = max(6, int(38 * (1-page*0.35)))
    if local < 2.4:
        halo = int(165 + 18 * math.sin(local * 2.2))
        d.ellipse((540-halo, 930-halo, 540+halo, 930+halo),
                  outline=rgb(COLORS["gold"]), width=5)
        d.line(pts, fill=rgb(COLORS["gold"]), width=thickness, joint="curve")
        for i, (x, y) in enumerate(pts):
            d.ellipse((x-18,y-18,x+18,y+18), fill=rgb(COLORS["gold"]))
    else:
        # Crack starts at the check apex and branches outward as the camera tilts.
        fracture = ease_out((local - 2.35) / 0.42)
        d.line(pts[:2], fill=rgb(COLORS["gold"]), width=28, joint="curve")
        x, y = pts[1]
        crack = [(x,y),(x+18,y-58),(x-22,y-100),(x+20,y-154),(x+6,y-230)]
        d.line(crack[:max(2, int(2+len(crack)*fracture))], fill=rgb(COLORS["coral"]), width=12)
        alert = ease_in_out((local - 2.75) / 0.5)
        r = int(120 + 230*alert)
        d.polygon([(540, 560-r),(540+r,560+r),(540-r,560+r)],
                  outline=rgb(COLORS["coral"]), fill=None)
        d.text((540, 620), "!", font=font(170), fill=rgb(COLORS["coral"]), anchor="mm")
    _label(d, "CONFIDENT  ≠  CORRECT", (540, 1270), 54,
           COLORS["coral"] if local > 2.5 else COLORS["gold"])
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def shot11(local, cap):
    image, d = _draw_bg("verify")
    cam = Camera(x=lerp(-80, 100, ease_in_out(local/5)), z=50,
                 yaw=0.04*math.sin(local*0.6))
    _label(d, "VERIFY IMPORTANT FACTS", (540, 170), 48, COLORS["ink"])
    stages = [
        ("SOURCE", 230, COLORS["cyan"]),
        ("DATE", 540, COLORS["blue"]),
        ("CROSS-CHECK", 850, COLORS["violet"]),
    ]
    for i, (word, x, color) in enumerate(stages):
        p = ease_out((local - i*1.05) / 0.65)
        if p <= 0:
            continue
        w = int(330*p)
        h = int(260*p)
        rounded(d, (x-w/2, 660-h/2, x+w/2, 660+h/2), rgb(COLORS["white"]), color, 30, 5)
        label_size = 30 if p < .55 else (34 if word == "CROSS-CHECK" else 40)
        _label(d, word, (x, 660), label_size, COLORS["ink"])
        if i == 0:
            # A large magnifier scans document lines.
            scan = lerp(-100, 100, ease_in_out((local-0.65)/1.2))
            d.ellipse((x+60+scan, 690, x+140+scan, 770), outline=rgb(COLORS["cyan"]), width=10)
            d.line((x+125+scan, 755, x+175+scan, 805), fill=rgb(COLORS["cyan"]), width=10)
        elif i == 1:
            _label(d, "2026", (x, 735), 37, COLORS["blue"])
        else:
            d.line((x-45, 680, x-5, 720, x+62, 610), fill=rgb(COLORS["violet"]), width=12)
    if local > 3.5:
        arrow(d, [(185, 1040), (895, 1040)], COLORS["cyan"], 8, 28)
        scan = ease_in_out((local - 3.5) / 1.5)
        scan_x = int(185 + 710 * scan)
        d.ellipse((scan_x-18, 1022, scan_x+18, 1058),
                  fill=rgb(COLORS["white"]), outline=rgb(COLORS["cyan"]), width=5)
        _label(d, "CHECK A RELIABLE SOURCE", (540, 1160), 38, COLORS["ink"])
    if cap:
        from .engine import caption
        caption(d, cap)
    return image


def _draw_recap(local):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cam = Camera(z=lerp(220, -60, ease_in_out(min(local, 2.5) / 2.5)),
                 yaw=0.04 * math.sin(local * 0.5))
    labels = ["PROMPT", "TOKENS", "NEXT", "REPLY"]
    xs = [155, 410, 670, 925]
    focus = min(3, int(local / 0.52))
    for i, (x, label) in enumerate(zip(xs, labels)):
        p = ease_out((local - i*0.28) / 0.5)
        if p <= 0:
            continue
        z = 80 + (80 if i == focus else 0)
        token(d, cam, x, 590, z, label, (220, 135),
              COLORS["cyan"] if i <= focus else COLORS["violet"],
              yaw=(1-p)*(i-1)*0.1, text_size=35)
        if i < 3 and p > .55:
            arrow(d, [(x+88,590),(xs[i+1]-90,590)], COLORS["cyan"], 7, 22)
    verify = ease_out((local - 0.92) / 0.68)
    if verify > 0:
        radius = int(52 + 20 * verify)
        d.ellipse((540-radius, 790-radius, 540+radius, 790+radius),
                  fill=(*rgb(COLORS["navy"]), int(255 * verify)),
                  outline=(*rgb(COLORS["cyan"]), int(255 * verify)), width=7)
        for dx, dy, color in (
                (-30, 0, COLORS["cyan"]), (0, -30, COLORS["blue"]),
                (30, 0, COLORS["violet"]), (0, 30, COLORS["gold"])):
            dot = int(8 + 5 * verify)
            d.ellipse((540+dx-dot, 790+dy-dot, 540+dx+dot, 790+dy+dot),
                      fill=(*rgb(color), int(255 * verify)))
        _label(d, "VERIFY", (540, 900), int(42 * verify), COLORS["gold"])
    return layer


def shot12(local, cap):
    image, _ = _draw_bg("final")
    image = image.convert("RGBA")
    if local < 2.5:
        image.alpha_composite(_draw_recap(local))
    else:
        recap = _draw_recap(2.5)
        fade = 1 - ease_out((local - 2.5) / 0.46)
        alpha = recap.getchannel("A").point(lambda value: int(value * fade))
        recap.putalpha(alpha)
        image.alpha_composite(recap)
        _BRAND_OUTRO.draw(image, local - 2.5, _OUTRO_SOURCES)
    d = ImageDraw.Draw(image)
    if cap:
        from .engine import caption
        caption(d, cap)
    return image.convert("RGB")


SCENES = [shot01, shot02, shot03, shot04, shot05, shot06,
          shot07, shot08, shot09, shot10, shot11, shot12]
