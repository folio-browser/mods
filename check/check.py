#!/usr/bin/env python3
"""Checks Folio mods against the rules. Same rules as Folio's own engine (FolioMods.sys.mjs), so a mod that passes here installs there.
Usage: check.py mods/<id> [...]   -> prints a report (Markdown), exit 1 if any mod breaks a rule."""
import json, re, sys, os
import tinycss2

ID = re.compile(r"^[a-z0-9][a-z0-9-]{1,40}$")
HOST = re.compile(r"^(?!-)[a-z0-9-]{1,63}(\.[a-z0-9-]{1,63})+$")
PARTS = ["tabs", "page", "sidebar", "toolbar", "urlbar", "newtab", "menus"]
MAX = 512 * 1024
SET_ID = re.compile(r"^[a-z][a-z0-9-]{0,23}$")
SET_VALUE = re.compile(r"^-?[a-z0-9][a-z0-9.%-]{0,23}$", re.I)
SET_UNITS = {"", "px", "em", "rem", "ch", "%", "vw", "vh", "ms", "s", "deg"}
OK_URL = re.compile(r"^(data:image/(png|jpeg|webp|gif|avif|svg\+xml)[;,]|#)", re.I)
BAD_AT = {"import", "namespace", "charset", "font-face", "-moz-document"}
BAD_FN = {"src", "image", "element", "-moz-element", "expression"}
COLOR = re.compile(r"#[0-9a-f]{3,8}$|^(rgb|rgba|hsl|hsla|hwb|lab|lch|oklab|oklch)$", re.I)
NAMED = {"white", "black", "red", "blue", "green", "gray", "grey", "orange", "purple", "yellow", "pink", "navy", "teal", "silver", "maroon", "olive", "lime", "aqua", "fuchsia"}

def meta_problems(m, folder):
    p = []
    if not isinstance(m, dict): return ["mod.json is not an object"]
    if not ID.match(str(m.get("id", ""))): p.append("`id`: small letters, numbers and dashes")
    elif m["id"] != folder: p.append(f"`id` must match the folder name (`{folder}`)")
    if not isinstance(m.get("name"), str) or not m["name"].strip() or len(m["name"]) > 25: p.append("`name`: 1-25 characters")
    if not re.match(r"^\d+(\.\d+){0,2}$", str(m.get("version", ""))): p.append("`version`: like 1.0")
    t = m.get("target")
    if t not in ("site", "folio"): p.append("`target`: `site` or `folio`")
    if t == "site":
        s = m.get("sites")
        if not isinstance(s, list) or not 1 <= len(s) <= 20 or not all(isinstance(x, str) and HOST.match(x) for x in s): p.append("`sites`: 1-20 site names like `youtube.com`")
    if t == "folio":
        c = m.get("changes")
        if not isinstance(c, list) or not c or not all(x in PARTS for x in c): p.append("`changes`: what it restyles, from " + ", ".join(PARTS))
    pv = m.get("preview")
    if pv is not None and (t != "site" or not isinstance(pv, str) or not re.match(r"^https://[^\s/]+(/\S*)?$", pv) or not any(pv.split("/")[2].lower().removeprefix("www.") == x or pv.split("/")[2].lower().endswith("." + x) for x in (m.get("sites") or []))):
        p.append("`preview`: a https page on one of your sites, shown in the before/after pictures")
    if not str(m.get("author", "")).strip(): p.append("`author`: your name")
    if not str(m.get("desc", "")).strip(): p.append("`desc`: one short line about what it does")
    elif len(str(m["desc"])) > 100: p.append("`desc`: 100 characters at most")
    d = m.get("does", [])
    if not isinstance(d, list) or len(d) > 5 or not all(isinstance(x, str) and 0 < len(x.strip()) <= 90 for x in d): p.append("`does`: up to five short points, 90 characters each")
    pg = m.get("pages")
    if pg is not None and (t != "site" or not isinstance(pg, list) or not 1 <= len(pg) <= 3 or not all(on_site(x, m) for x in pg)): p.append("`pages`: 1-3 https pages on your sites where the mod is tested")
    p += setting_problems(m)
    if not str(m.get("license", "")).strip(): p.append("`license`: an open license, like MIT")
    return p

def on_site(u, m):
    if not isinstance(u, str) or not re.match(r"^https://[^\s/]+(/\S*)?$", u): return False
    h = u.split("/")[2].lower(); return any(h == x or h.endswith("." + x) for x in (m.get("sites") or []) if isinstance(x, str))

num = lambda v: isinstance(v, (int, float)) and not isinstance(v, bool)

def setting_problems(m):
    """Same rules as checkSettings in FolioMods.sys.mjs: switches, choices and numbers, never free text."""
    s = m.get("settings")
    if s is None: return []
    if not isinstance(s, list) or len(s) > 12: return ["`settings`: a list of up to 12"]
    p, seen = [], set()
    for x in s:
        if not isinstance(x, dict) or not SET_ID.match(str(x.get("id", ""))): p.append("`settings`: every setting needs an `id` (small letters, numbers, dashes, 24 at most)"); continue
        i = x["id"]; at = f"setting `{i}`: "
        if i in seen: p.append(at + "there are two with this id")
        seen.add(i)
        if not isinstance(x.get("label"), str) or not 0 < len(x["label"].strip()) <= 40: p.append(at + "`label` is 1-40 characters")
        t, d = x.get("type"), x.get("default")
        if t == "switch":
            if d not in ("on", "off"): p.append(at + '`default` is "on" or "off"')
        elif t == "choice":
            o = x.get("options")
            if not isinstance(o, list) or not 2 <= len(o) <= 6 or not all(isinstance(y, dict) and isinstance(y.get("value"), str) and SET_VALUE.match(y["value"]) and isinstance(y.get("label"), str) and 0 < len(y["label"].strip()) <= 24 for y in o): p.append(at + "2-6 `options`, each with a simple `value` and a `label` of 1-24 characters")
            elif d not in [y["value"] for y in o]: p.append(at + "`default` is one of its values")
        elif t == "number":
            if not all(num(x.get(k)) for k in ("min", "max", "step", "default")) or not x["min"] <= d <= x["max"] or x["min"] >= x["max"] or x["step"] <= 0: p.append(at + "needs numbers for `min`, `max`, `step` and a `default` between them")
            if x.get("unit", "") not in SET_UNITS: p.append(at + "`unit` is one of " + ", ".join(sorted(u for u in SET_UNITS if u)))
        else: p.append(at + "`type` is switch, choice or number")
    return p

def setting_defaults(rules, out):
    """--opt-* values declared in the CSS itself, outside any condition."""
    for r in rules:
        if r.type == "qualified-rule" and tinycss2.serialize(r.prelude).strip() == ":root":
            for d in tinycss2.parse_blocks_contents(r.content, skip_comments=True, skip_whitespace=True):
                if d.type == "declaration" and d.name.startswith("--opt-"): out[d.name] = tinycss2.serialize(d.value).strip()

def walk(tokens, out, colors, mods, fns=()):
    for t in tokens:
        if len(out) >= 20: return
        at = f" (line {t.source_line})"
        ty = t.type
        if ty == "error": out.append("broken text or url" + at)
        elif ty == "url":
            if not OK_URL.match(t.value.strip()): out.append("loads a file from outside" + at)
        elif ty == "at-keyword" and t.lower_value in BAD_AT: out.append(f"@{t.lower_value} is not allowed" + at)
        elif ty == "ident" and t.lower_value == "-moz-binding": out.append("-moz-binding is not allowed" + at)
        elif ty == "ident" and t.lower_value.startswith("--mod-"): mods.add(t.lower_value)
        elif ty == "string" and any(f == "url" or f.endswith("image-set") for f in fns) and fns[-1:] != ("type",):
            if not OK_URL.match(t.value.strip()): out.append("loads a file from outside" + at)
        if ty == "function":
            n = t.lower_name
            if n in BAD_FN: out.append(f"{n}() is not allowed" + at)
            walk(t.arguments, out, colors, mods, fns + (n,))
        elif ty in ("{} block", "[] block", "() block"):
            walk(t.content, out, colors, mods, fns + ("",) if ty == "() block" else fns)

def value_colors(tokens, colors):
    for t in tokens:
        if t.type == "hash" and re.fullmatch(r"[0-9a-fA-F]{3,8}", t.value): colors.append(t.source_line)
        elif t.type == "ident" and t.lower_value in NAMED: colors.append(t.source_line)
        elif t.type == "function":
            if t.lower_name == "var": continue
            if COLOR.match(t.lower_name) and not any(a.type == "function" and a.lower_name == "var" for a in t.arguments): colors.append(t.source_line)
            else: value_colors(t.arguments, colors)

def rule_colors(rules, colors):
    """Colors written in declaration values (selectors like #menu are not colors)."""
    for r in rules:
        if r.type not in ("qualified-rule", "at-rule") or r.content is None: continue
        for d in tinycss2.parse_blocks_contents(r.content, skip_comments=True, skip_whitespace=True):
            if d.type == "declaration":
                if not d.name.startswith("--mod-") and not d.lower_name.endswith("shadow"): value_colors(d.value, colors)  # shadows are dark on every wallpaper
            elif d.type in ("qualified-rule", "at-rule"): rule_colors([d], colors)

def thumb_problems(f):
    from PIL import Image
    if os.path.getsize(f) > 2 * 1024 * 1024: return ["the thumbnail is over 2 MB"]
    try:
        with Image.open(f) as im:
            fmt, (w, h) = im.format, im.size
            im.verify()
    except Exception: return ["the thumbnail isn't a picture Folio can open"]
    ext = os.path.splitext(f)[1][1:].lower().replace("jpg", "jpeg")
    if (fmt or "").lower() != ext: return [f"the thumbnail is really a {fmt} file: name it thumb.{(fmt or 'png').lower().replace('jpeg', 'jpg')}"]
    if w < 640: return [f"the thumbnail is too small ({w}x{h}): make it at least 640 wide"]
    if abs(w / h - 16 / 9) > 0.06: return [f"the thumbnail should be wide like a YouTube thumbnail (16:9), this one is {w}x{h}"]
    return []

def check(path):
    folder = os.path.basename(os.path.normpath(path)); bad, notes = [], []
    try: m = json.load(open(os.path.join(path, "mod.json"), encoding="utf-8"))
    except Exception as e: return folder, [f"mod.json can't be read: {e}"], notes, {}
    bad += meta_problems(m, folder)
    try: css = open(os.path.join(path, "mod.css"), encoding="utf-8").read()
    except Exception as e: return folder, bad + [f"mod.css can't be read: {e}"], notes, m
    if len(css.encode()) > MAX: return folder, bad + ["mod.css is over 512 KB"], notes, m
    files = set(os.listdir(path)); thumbs = sorted(f for f in files if re.fullmatch(r"thumb\.(png|jpg|jpeg|webp|gif)", f))
    extra = files - {"mod.json", "mod.css", "README.md"} - set(thumbs)
    if extra: bad.append("only mod.json, mod.css, a thumbnail and README.md go in the folder (found " + ", ".join(sorted(extra)) + ")")
    if len(thumbs) != 1: bad.append("add one thumbnail: `thumb.png` (or .jpg, .webp, .gif), wide like a YouTube thumbnail (16:9)")
    else: bad += thumb_problems(os.path.join(path, thumbs[0]))
    out, colors, mods = [], [], set()
    walk(tinycss2.parse_component_value_list(css, skip_comments=True), out, colors, mods)
    bad += out
    rule_colors(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True), colors)
    want = {}
    if isinstance(m.get("settings"), list) and not setting_problems(m): want = {f"--opt-{folder}-{x['id']}": f"{x['default']}{x.get('unit', '') if x['type'] == 'number' else ''}" for x in m["settings"]}
    have = {}; setting_defaults(tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True), have)
    for k, v in want.items():
        if have.get(k) != v: bad.append(f"put the setting's default in your CSS, so the mod also works in Folio versions without settings: `:root {{ {k}: {v}; }}`")
        elif len(re.findall(re.escape(k) + r"(?![a-z0-9-])", css)) < 2: bad.append(f"the setting `{k}` isn't used in your CSS")
    for k in sorted(set(re.findall(r"--opt-[a-z0-9-]+", css)) - set(want)): bad.append(f"`{k}` is used in the CSS but isn't one of the mod's settings")
    if colors and not mods: bad.append("doesn't use the wallpaper colors: use `var(--mod-accent)`, `var(--mod-bg)` and the others instead of fixed colors")
    elif colors:
        lines = sorted(set(colors))[:12]
        notes.append(f"{len(colors)} fixed color(s) stay the same on every wallpaper (lines {', '.join(map(str, lines))}{'…' if len(lines) == 12 else ''}). Fine for things like a logo; anything else should use a `--mod-*` color.")
    return folder, bad, notes, m

def main(paths):
    rep, fail = [], False
    for p in paths:
        folder, bad, notes, m = check(p)
        fail |= bool(bad)
        rep.append(f"### {'❌' if bad else '✅'} {m.get('name', folder) if isinstance(m, dict) else folder}")
        rep += [f"- {b}" for b in bad] or ["Follows the rules. Sammy will try it and approve it."]
        rep += [f"- note: {n}" for n in notes]
    print("\n".join(rep)); return 1 if fail else 0

if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
