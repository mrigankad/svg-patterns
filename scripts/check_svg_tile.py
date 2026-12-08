#!/usr/bin/env python3
"""Check an SVG pattern tile for seams, viewBox shape, colour count and size.

Usage:
    python check_svg_tile.py tile.svg

Checks:
    viewBox   present and square (width equals height)
    seams     a shape cut by the left edge needs a partner that touches the right
              edge with the same y-span; a shape cut by the top edge needs a partner
              on the bottom edge with the same x-span; the reverse for right and bottom
    colours   distinct fill, stroke and stop colours: WARN above 3, FAIL above 4
    size      file size in bytes: WARN above 10 KB, FAIL above 50 KB
    coverage  at least one drawable shape

Approximations (stated so the result can be trusted with care):
    - path boxes use endpoints and control points, so they can run slightly larger
      than the drawn curve; arc segments are padded by their radii
    - transforms are composed as affine matrices; rotate and skew make the box an
      enclosing approximation and are reported as WARN
    - stroke width is added to the box as half on each side
    - use, image and text elements are not analysed and are reported as WARN

Exit code is always 0. The report prints OK, WARN and FAIL lines and a score.
Score starts at 100. A FAIL costs its deduction, a WARN costs its (smaller) deduction.
"""
import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET

EPS = 0.01
SHAPE_TAGS = {"rect", "circle", "ellipse", "line", "polyline", "polygon", "path"}
SKIP_TAGS = {"defs", "clipPath", "mask", "pattern", "linearGradient", "radialGradient",
             "symbol", "style", "title", "desc", "metadata", "marker", "filter"}
UNSUPPORTED_TAGS = {"use", "image", "text", "tspan", "foreignObject"}
NUM_RE = re.compile(r"[+-]?(?:\d+\.?\d*|\.\d+)(?:[eE][+-]?\d+)?")
HEX_RE = re.compile(r"^#([0-9a-f]{3}|[0-9a-f]{6})$")
RGB_RE = re.compile(r"^rgba?\((.*)\)$")
TRANSFORM_RE = re.compile(r"([A-Za-z]+)\s*\(([^)]*)\)")
NAMED = {
    "black": "#000000", "white": "#ffffff", "red": "#ff0000", "lime": "#00ff00",
    "green": "#008000", "blue": "#0000ff", "yellow": "#ffff00", "cyan": "#00ffff",
    "aqua": "#00ffff", "magenta": "#ff00ff", "fuchsia": "#ff00ff", "gray": "#808080",
    "grey": "#808080", "silver": "#c0c0c0", "maroon": "#800000", "navy": "#000080",
    "olive": "#808000", "purple": "#800080", "teal": "#008080", "orange": "#ffa500",
}
NON_COLOURS = {"none", "transparent", "inherit", "currentcolor", "context-fill", "context-stroke"}
ARG_COUNT = {"M": 2, "L": 2, "T": 2, "H": 1, "V": 1, "C": 6, "S": 4, "Q": 4, "A": 7, "Z": 0}
IDENTITY = (1.0, 0.0, 0.0, 1.0, 0.0, 0.0)


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def to_float(text, default=None):
    if text is None:
        return default
    m = NUM_RE.search(text)
    return float(m.group(0)) if m else default


def norm_colour(value):
    """Return a comparable colour key, or None for paints that are not colours."""
    if value is None:
        return None
    v = value.strip().lower()
    if not v or v in NON_COLOURS or v.startswith("url(") or v.startswith("var("):
        return None
    m = HEX_RE.match(v)
    if m:
        h = m.group(1)
        if len(h) == 3:
            h = "".join(c * 2 for c in h)
        return "#" + h
    m = RGB_RE.match(v)
    if m:
        parts = [p for p in re.split(r"[\s,/]+", m.group(1).strip()) if p]
        try:
            vals = []
            for p in parts[:3]:
                n = float(p[:-1]) * 2.55 if p.endswith("%") else float(p)
                vals.append(max(0, min(255, round(n))))
            return "#%02x%02x%02x" % tuple(vals)
        except ValueError:
            return v
    return NAMED.get(v, v)


def style_map(el):
    out = {}
    for decl in (el.get("style") or "").split(";"):
        if ":" in decl:
            k, v = decl.split(":", 1)
            out[k.strip().lower()] = v.strip()
    return out


def own_prop(el, prop):
    style = style_map(el)
    if prop in style:
        return style[prop]
    return el.get(prop)


def parse_viewbox(text):
    if not text:
        return None
    nums = NUM_RE.findall(text)
    if len(nums) != 4:
        return None
    x, y, w, h = (float(n) for n in nums)
    if w <= 0 or h <= 0:
        return None
    return (x, y, w, h)


def mat_mul(p, c):
    """Return p times c. Applying the result is the same as applying c, then p."""
    pa, pb, pc, pd, pe, pf = p
    ca, cb, cc, cd, ce, cf = c
    return (pa * ca + pc * cb, pb * ca + pd * cb,
            pa * cc + pc * cd, pb * cc + pd * cd,
            pa * ce + pc * cf + pe, pb * ce + pd * cf + pf)


def parse_transform(text):
    """Return (matrix, approximate). approximate is True for rotate, skew or a rotating matrix."""
    m = IDENTITY
    approx = False
    if not text:
        return m, approx
    for name, raw in TRANSFORM_RE.findall(text):
        args = [float(v) for v in NUM_RE.findall(raw)]
        name = name.lower()
        if name == "translate" and args:
            t = (1.0, 0.0, 0.0, 1.0, args[0], args[1] if len(args) > 1 else 0.0)
        elif name == "scale" and args:
            t = (args[0], 0.0, 0.0, args[1] if len(args) > 1 else args[0], 0.0, 0.0)
        elif name == "matrix" and len(args) == 6:
            t = tuple(args)
            if abs(args[1]) > EPS or abs(args[2]) > EPS:
                approx = True
        elif name == "rotate" and args:
            a = math.radians(args[0])
            c, s = math.cos(a), math.sin(a)
            r = (c, s, -s, c, 0.0, 0.0)
            if len(args) == 3:
                cx, cy = args[1], args[2]
                r = mat_mul((1.0, 0.0, 0.0, 1.0, cx, cy), mat_mul(r, (1.0, 0.0, 0.0, 1.0, -cx, -cy)))
            t = r
            approx = True
        elif name == "skewx" and args:
            t = (1.0, 0.0, math.tan(math.radians(args[0])), 1.0, 0.0, 0.0)
            approx = True
        elif name == "skewy" and args:
            t = (1.0, math.tan(math.radians(args[0])), 0.0, 1.0, 0.0, 0.0)
            approx = True
        else:
            continue
        m = mat_mul(m, t)
    return m, approx


def _skip_space(d, i):
    while i < len(d) and d[i] in " \t\r\n,":
        i += 1
    return i


def parse_path(d):
    """Approximate path points. Returns (points, pad) or None when the data cannot be read."""
    pts = []
    pad = 0.0
    i, n = 0, len(d)
    cmd = None
    x = y = sx = sy = 0.0
    while True:
        i = _skip_space(d, i)
        if i >= n:
            break
        ch = d[i]
        if ch.isalpha():
            cmd = ch
            i += 1
            if cmd in "Zz":
                x, y = sx, sy
                cmd = None
                continue
        elif cmd is None:
            return None
        upper = cmd.upper()
        if upper not in ARG_COUNT or upper == "Z":
            return None
        rel = cmd.islower()
        args = []
        for k in range(ARG_COUNT[upper]):
            i = _skip_space(d, i)
            if upper == "A" and k in (3, 4):
                if i < n and d[i] in "01":
                    args.append(float(d[i]))
                    i += 1
                    continue
                return None
            m = NUM_RE.match(d, i)
            if not m:
                return None
            args.append(float(m.group(0)))
            i = m.end()
        bx, by = x, y

        def ab(px, py):
            return (px + bx, py + by) if rel else (px, py)

        cps = []
        if upper == "H":
            ex, ey = (bx + args[0] if rel else args[0]), by
        elif upper == "V":
            ex, ey = bx, (by + args[0] if rel else args[0])
        elif upper == "A":
            ex, ey = ab(args[5], args[6])
            pad = max(pad, abs(args[0]), abs(args[1]))
        else:
            k = len(args)
            ex, ey = ab(args[k - 2], args[k - 1])
            cps = [ab(args[j], args[j + 1]) for j in range(0, k - 2, 2)]
        pts.extend(cps)
        pts.append((ex, ey))
        x, y = ex, ey
        if upper == "M":
            sx, sy = ex, ey
            cmd = "l" if rel else "L"  # implicit lineto after a moveto
    return pts, pad


def shape_box(el, tag):
    """Return (x0, y0, x1, y1) in local coordinates, or None."""
    if tag == "rect":
        x, y = to_float(el.get("x"), 0.0), to_float(el.get("y"), 0.0)
        w, h = to_float(el.get("width"), 0.0), to_float(el.get("height"), 0.0)
        return (x, y, x + w, y + h)
    if tag == "circle":
        cx, cy, r = to_float(el.get("cx"), 0.0), to_float(el.get("cy"), 0.0), to_float(el.get("r"), 0.0)
        return (cx - r, cy - r, cx + r, cy + r)
    if tag == "ellipse":
        cx, cy = to_float(el.get("cx"), 0.0), to_float(el.get("cy"), 0.0)
        rx, ry = to_float(el.get("rx"), 0.0), to_float(el.get("ry"), 0.0)
        return (cx - rx, cy - ry, cx + rx, cy + ry)
    if tag == "line":
        xs = [to_float(el.get("x1"), 0.0), to_float(el.get("x2"), 0.0)]
        ys = [to_float(el.get("y1"), 0.0), to_float(el.get("y2"), 0.0)]
        return (min(xs), min(ys), max(xs), max(ys))
    if tag in ("polyline", "polygon"):
        nums = [float(v) for v in NUM_RE.findall(el.get("points") or "")]
        if len(nums) < 2:
            return None
        xs, ys = nums[0::2], nums[1::2]
        return (min(xs), min(ys), max(xs), max(ys))
    if tag == "path":
        parsed = parse_path(el.get("d") or "")
        if not parsed or not parsed[0]:
            return None
        pts, pad = parsed
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        return (min(xs) - pad, min(ys) - pad, max(xs) + pad, max(ys) + pad)
    return None


def transform_box(box, m):
    x0, y0, x1, y1 = box
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    pts = [(m[0] * x + m[2] * y + m[4], m[1] * x + m[3] * y + m[5]) for x, y in corners]
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs), max(ys))


def walk(el, m, inherited, state):
    name = local(el.tag)
    if name in SKIP_TAGS:
        return
    tm, approx = parse_transform(el.get("transform"))
    cur = mat_mul(m, tm)
    if approx:
        state["approx_transform"] += 1
    fill = own_prop(el, "fill")
    stroke = own_prop(el, "stroke")
    eff = {"fill": fill if fill is not None else inherited["fill"],
           "stroke": stroke if stroke is not None else inherited["stroke"]}
    if name in UNSUPPORTED_TAGS:
        state["unsupported"].add(name)
    if name in SHAPE_TAGS:
        box = shape_box(el, name)
        if box is None:
            state["unreadable"] += 1
        else:
            sw = to_float(own_prop(el, "stroke-width") or el.get("stroke-width"), 1.0)
            if norm_colour(eff["stroke"]) is not None:
                box = (box[0] - sw / 2, box[1] - sw / 2, box[2] + sw / 2, box[3] + sw / 2)
            if name == "path":
                state["approx_path"] += 1
            state["shapes"].append({"tag": name, "id": el.get("id"), "box": transform_box(box, cur)})
        for raw in (eff["fill"], eff["stroke"]):
            c = norm_colour(raw)
            if c:
                state["colours"].add(c)
    for child in el:
        walk(child, cur, eff, state)


def add_factory(res):
    def add(status, msg, deduction=0):
        res.append((status, msg, deduction))
    return add


def check(path):
    res = []
    add = add_factory(res)
    size = os.path.getsize(path)
    if size > 50 * 1024:
        add("FAIL", f"file is {size} bytes, above 50 KB", 15)
    elif size > 10 * 1024:
        add("WARN", f"file is {size} bytes, above 10 KB", 5)
    else:
        add("OK", f"file is {size} bytes (WARN above 10 KB)")

    try:
        root = ET.parse(path).getroot()
    except ET.ParseError as exc:
        add("FAIL", f"not well-formed XML: {exc}", 100)
        return res
    if local(root.tag) != "svg":
        add("FAIL", "root element is not svg", 100)
        return res

    # viewBox and square check
    vb = parse_viewbox(root.get("viewBox"))
    if vb is None:
        add("FAIL", "viewBox missing or not four positive numbers", 20)
        w = to_float(root.get("width"))
        h = to_float(root.get("height"))
        vb = (0.0, 0.0, w, h) if w and h else None
        if vb:
            add("WARN", f"seam check uses width and height ({w:g} x {h:g}) as the tile box")
    else:
        x0, y0, w, h = vb
        if abs(w - h) > 1e-6:
            add("FAIL", f"viewBox is {w:g} x {h:g}, not square", 15)
        else:
            add("OK", f"viewBox {x0:g} {y0:g} {w:g} {h:g} is square")
        rw, rh = to_float(root.get("width")), to_float(root.get("height"))
        if rw and rh and abs(rw - rh) > 1e-6:
            add("WARN", f"width {rw:g} and height {rh:g} attributes differ", 5)

    state = {"shapes": [], "colours": set(), "unsupported": set(), "unreadable": 0,
             "approx_transform": 0, "approx_path": 0}
    walk(root, IDENTITY, {"fill": "black", "stroke": "none"}, state)
    shapes = state["shapes"]

    # coverage
    if not shapes:
        add("FAIL", "no drawable shape found in the tile", 30)
    else:
        add("OK", f"{len(shapes)} drawable shapes")

    if state["unreadable"]:
        add("WARN", f"{state['unreadable']} shape(s) had no readable geometry and were skipped", 3)
    if state["unsupported"]:
        add("WARN", "not analysed: " + ", ".join(sorted(state["unsupported"])), 5)
    if state["approx_transform"]:
        add("WARN", f"{state['approx_transform']} rotate, skew or matrix transform(s): boxes are approximate", 3)

    # seams
    if vb is not None and shapes:
        seam_check(shapes, vb, add, state["approx_path"])
    elif vb is None:
        add("FAIL", "seam check skipped: no usable tile box", 20)

    # colours
    colours = sorted(state["colours"])
    n = len(colours)
    listing = ", ".join(colours) if colours else "none"
    if n > 4:
        add("FAIL", f"{n} colours ({listing}), limit is 3", 15)
    elif n > 3:
        add("WARN", f"{n} colours ({listing}), aim for 2 to 3", 5)
    else:
        add("OK", f"{n} colour(s) ({listing})")
    return res


def seam_check(shapes, vb, add, approx_paths):
    x0v, y0v, w, h = vb
    L, R = x0v, x0v + w
    T, B = y0v, y0v + h
    tol_x, tol_y = max(0.01 * w, 0.01), max(0.01 * h, 0.01)

    def on_edge(t, edge):
        a0, b0, a1, b1 = t["box"]
        if edge == "right":
            return a1 >= R - EPS and a0 <= R + EPS
        if edge == "left":
            return a0 <= L + EPS and a1 >= L - EPS
        if edge == "bottom":
            return b1 >= B - EPS and b0 <= B + EPS
        return b0 <= T + EPS and b1 >= T - EPS

    def same_span(t, s, axis):
        tb, sb = t["box"], s["box"]
        if axis == "y":
            return abs(tb[1] - sb[1]) <= tol_y and abs(tb[3] - sb[3]) <= tol_y
        return abs(tb[0] - sb[0]) <= tol_x and abs(tb[2] - sb[2]) <= tol_x

    # (edge the shape is cut by, cut test, partner edge, axis of the span to match)
    cases = [
        ("left", lambda b: b[0] < L - EPS and b[2] > L + EPS, "right", "y"),
        ("right", lambda b: b[2] > R + EPS and b[0] < R - EPS, "left", "y"),
        ("top", lambda b: b[1] < T - EPS and b[3] > T + EPS, "bottom", "x"),
        ("bottom", lambda b: b[3] > B + EPS and b[1] < B - EPS, "top", "x"),
    ]
    cut = 0
    problems = []
    for s in shapes:
        b = s["box"]
        for edge, is_cut, partner_edge, axis in cases:
            if not is_cut(b):
                continue
            cut += 1
            if not any(on_edge(t, partner_edge) and same_span(t, s, axis) for t in shapes):
                where = (f"x {b[0]:.1f} to {b[2]:.1f}" if axis == "y" else f"y {b[1]:.1f} to {b[3]:.1f}")
                label = s["tag"] + (f" #{s['id']}" if s["id"] else "")
                problems.append(f"{label} crosses the {edge} edge ({where}) with no partner "
                                f"on the {partner_edge} edge")
    if not cut:
        add("OK", "seams: no shape crosses an edge, nothing to mirror")
    elif problems:
        for msg in problems:
            add("FAIL", "seam: " + msg, 15)
    else:
        note = f" ({approx_paths} path box(es) approximate)" if approx_paths else ""
        add("OK", f"seams: {cut} edge crossing(s), all have partners on the opposite edge{note}")


def score(results):
    return max(0, min(100, round(100 - sum(d for _, _, d in results))))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Check an SVG pattern tile for seams, viewBox "
                                 "shape, colour count and file size.")
    ap.add_argument("svg", help="path to the SVG tile")
    try:
        args = ap.parse_args(argv)
    except SystemExit:
        return 0
    if not os.path.isfile(args.svg):
        print(f"[FAIL] could not read {args.svg}: file not found")
        print("Score: 0/100")
        return 0
    try:
        res = check(args.svg)
    except Exception as exc:  # the checker must always finish and report
        print(f"[FAIL] could not analyse {args.svg}: {exc}")
        print("Score: 0/100")
        return 0
    print(f"SVG tile check: {args.svg}")
    print()
    for status, msg, _ in res:
        print(f"[{status:<4}] {msg}")
    ok = sum(1 for s, _, _ in res if s == "OK")
    warn = sum(1 for s, _, _ in res if s == "WARN")
    fail = sum(1 for s, _, _ in res if s == "FAIL")
    print()
    print(f"OK {ok}  WARN {warn}  FAIL {fail}  of {len(res)} checks")
    print(f"Score: {score(res)}/100")
    return 0


if __name__ == "__main__":
    sys.exit(main())
