# Folio Mods

Mods restyle websites and Folio itself. They follow your wallpaper's colors, so they always match. Everything here is open source, and anyone can make one.

Find them in Folio: **Settings › Mods**.

## Send in a mod

**Easiest:** [fill in the form](../../issues/new?template=new-mod.yml) and paste your CSS. The bot checks it right away and tells you what to fix, if anything.

**With git:** add `mods/<id>/mod.json` and `mod.css` (copy [`template/`](template/)) and open a pull request.

Then Sammy tries it out. Approved mods show up in Folio with the next mods update, with your name on them. Loved ones can come with Folio itself (switched off until people turn them on), always with your name.

**Thumbnail:** every mod needs one: wide like a YouTube thumbnail (16:9), at least 640 wide, under 2 MB, GIFs are fine. Zoom in on the one thing your mod changes; arrows, before/after and a few words all welcome. It's your mod's cover in Folio's Mods page.

Read [the rules](RULES.md) first. The main one: **colors come from the wallpaper.**

## Colors you can use

| | |
|---|---|
| `--mod-accent` | the wallpaper's main color |
| `--mod-on-accent` | text on top of the accent |
| `--mod-bg` | background |
| `--mod-surface`, `--mod-surface-2` | cards and panels |
| `--mod-text`, `--mod-muted` | text, quieter text |
| `--mod-line` | borders |
| `--mod-invert` | a `filter` that flips dark logos on dark wallpapers only |

## Trying yours

Folio can't open a mod from your own computer yet. For now, send it in: the bot checks it, and Sammy tries it out in Folio.

## Questions

Ask on the [Folio Discord](https://discord.gg/NCdM68y3Xa).
