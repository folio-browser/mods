#!/usr/bin/env python3
"""Turns a "New mod" form (GitHub issue) into mods/<id>/ files. The issue text is untrusted: it is only parsed here, never run.
Usage: from_issue.py <event.json> <out dir>  -> writes <out>/<id>/mod.json + mod.css, prints the id (or 'ERROR: why')."""
import json, re, sys, os

def sections(body):
    out, cur = {}, None
    for line in body.replace("\r\n", "\n").split("\n"):
        m = re.match(r"^### (.+)$", line)
        if m: cur = m.group(1).strip(); out[cur] = []; continue
        if cur: out[cur].append(line)
    return {k: "\n".join(v).strip() for k, v in out.items()}

def main(ev, outdir):
    e = json.load(open(ev)); issue = e["issue"]; s = sections(issue.get("body") or "")
    name = s.get("Mod name", "").strip()[:80]
    css = s.get("CSS", "")
    css = re.sub(r"^```[a-z]*\n|\n```$", "", css.strip())
    if css in ("", "_No response_"):
        g = re.search(r"gist\.github\.com/(?:[A-Za-z0-9-]+/)?([0-9a-f]{20,40})", s.get("Gist link", ""))
        if not g: print("ERROR: paste your CSS in the CSS box, or a gist link"); return
        import subprocess  # gh api: the gist is read as data only
        files = json.loads(subprocess.run(["gh", "api", "gists/" + g.group(1), "-q", ".files"], capture_output=True, text=True, check=True).stdout)
        cssf = [f for f in files.values() if f["filename"].lower().endswith(".css")]
        if len(cssf) != 1: print("ERROR: the gist needs exactly one .css file"); return
        f = cssf[0]
        css = f["content"] if not f.get("truncated") else subprocess.run(["gh", "api", f["raw_url"]], capture_output=True, text=True, check=True).stdout
    where = s.get("What does it restyle?", "")
    sites = [x.strip().lower().removeprefix("https://").removeprefix("http://").removeprefix("www.").split("/")[0] for x in re.split(r"[,\s]+", s.get("Websites", "")) if x.strip()] if s.get("Websites", "").strip() != "_No response_" else []
    ok = lambda k: "- [x]" in s.get(k, "").lower()
    if not (ok("Permission")): print("ERROR: please tick the permission box"); return
    mid = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")[:40] or "mod"
    m = {"id": mid, "name": name, "version": s.get("Version", "").replace("_No response_", "").strip()[:12] or "1.0", "desc": s.get("One line about it", "").strip()[:200], "author": issue["user"]["login"], "license": "MIT",
         "credits": s.get("Credits", "").replace("_No response_", "").strip()[:200], "partOfFolio": ok("Part of Folio")}
    does = [re.sub(r"^[-*•]\s*", "", x.strip()) for x in s.get("What it changes", "").replace("_No response_", "").split("\n") if x.strip()]
    if does: m["does"] = does[:8]
    st = re.sub(r"^```[a-z]*\n|\n```$", "", s.get("Settings", "").replace("_No response_", "").strip()).strip()
    if st:
        try: m["settings"] = json.loads(st)
        except ValueError as x: print(f"ERROR: the settings box isn't valid JSON ({x})"); return
    if where.startswith("Folio"):
        m["target"] = "folio"; m["changes"] = [p for p in ["tabs", "page", "sidebar", "toolbar", "urlbar", "newtab", "menus"] if p in s.get("Which parts of Folio?", "").lower()]
    else:
        m["target"] = "site"; m["sites"] = sites; m["replaces"] = True
        pv = s.get("Page to show it on", "").strip()
        if pv and pv != "_No response_": m["preview"] = pv if pv.startswith("https://") else "https://" + pv.removeprefix("http://")
    os.makedirs(os.path.join(outdir, mid), exist_ok=True)
    t = re.search(r"https://github\.com/user-attachments/assets/[0-9a-f-]{36}|https://(?:private-)?user-images\.githubusercontent\.com/\S+?\.(?:png|jpe?g|gif|webp)", s.get("Thumbnail", ""))
    if t:
        import urllib.request
        data = urllib.request.urlopen(urllib.request.Request(t.group(0), headers={"User-Agent": "folio-mods-bot"}), timeout=30).read(2 * 1024 * 1024 + 1)
        kind = {b"\x89PNG": "png", b"\xff\xd8\xff": "jpg", b"GIF8": "gif", b"RIFF": "webp"}
        ext = next((v for k, v in kind.items() if data.startswith(k)), "bin")
        open(os.path.join(outdir, mid, "thumb." + ext), "wb").write(data)
    json.dump(m, open(os.path.join(outdir, mid, "mod.json"), "w"), indent=1)
    open(os.path.join(outdir, mid, "mod.css"), "w").write(css + "\n")
    print(mid)

if __name__ == "__main__": main(*sys.argv[1:])
