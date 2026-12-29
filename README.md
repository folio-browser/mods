# Folio Mods

Mods restyle websites and Folio itself. They follow your wallpaper's colors, so they always match. Everything here is open source, and anyone can make one.

Find them in Folio: **Settings › Mods**.

## Send in a mod

**Easiest:** [fill in the form](../../issues/new?template=new-mod.yml) and paste your CSS. The bot checks it right away and tells you what to fix, if anything.

**With git:** add `mods/<id>/mod.json` and `mod.css` (copy [`template/`](template/)) and open a pull request.

Then it's tested on the real site and in every Folio version that has mods, and Sammy tries it out. Approved mods show up in Folio with the next mods update, with your name on them. Loved ones can come with Folio itself (switched off until people turn them on), always with your name.

**Thumbnail:** a real before and after. Screenshot the site without your mod and with it, the same page, and put them side by side: 16:9, at least 640 wide, under 2 MB. A GIF that goes from before to after works too. It's your mod's cover in Folio, and it's how people decide.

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

## Settings

**Coming in the next Folio release.** A mod can have switches, choices and sliders. People find them on the mod's page in Folio, and the site changes while they move them.

In `mod.json` (or the Settings box of the form):

```json
[
 { "id": "shorts", "label": "Show Shorts", "type": "switch", "default": "off" },
 { "id": "look", "label": "Look", "type": "choice", "default": "calm", "options": [ { "value": "calm", "label": "Calm" }, { "value": "bold", "label": "Bold" } ] },
 { "id": "width", "label": "Page width", "type": "number", "min": 600, "max": 1000, "step": 20, "unit": "px", "default": 720 }
]
```

In `mod.css` each one is `--opt-<mod id>-<setting id>`. Write the defaults yourself, in a `:root` of their own, so the mod also works in Folio versions from before settings:

```css
:root {
  --opt-my-mod-shorts: off;
  --opt-my-mod-look: calm;
  --opt-my-mod-width: 720px;
}
main { max-width: var(--opt-my-mod-width) !important; }
@container style(--opt-my-mod-shorts: off) {
  .shorts { display: none !important; }
}
```

The mod id is the name in small letters with dashes: "My Mod" is `my-mod`. Up to 12 settings.

## Trying yours

Folio can't open a mod from your own computer yet. For now, send it in: the bot checks it, and Sammy tries it out in Folio.

## Questions

Ask on the [Folio Discord](https://discord.gg/NCdM68y3Xa).
