# The rules

Every mod is tried by Sammy before it goes into Folio. The bot checks the first four for you.

1. **Wallpaper colors.** Colors come from the wallpaper: `var(--mod-accent)`, `--mod-on-accent`, `--mod-bg`, `--mod-surface`, `--mod-surface-2`, `--mod-text`, `--mod-muted`, `--mod-line`. Change the wallpaper, the mod changes with it. A few fixed colors are fine for things like a logo. Shadows can stay dark. `--mod-invert` flips a dark logo on dark wallpapers only.
2. **Readable on light and dark** wallpapers.
3. **CSS only.** Nothing loaded from other sites: no `@import`, no web fonts, no outside pictures (small `data:` pictures are fine).
4. **One folder:** `mods/<id>/mod.json` + `mod.css` (+ a README if you like).
5. **Doesn't break the site.** Buttons still work, and nothing hides the site's warnings. (Blocking ads is Folio's ad blocker's job, so mods don't need to.)
6. **Your own work, or you have permission.** Credit everyone whose work or ideas you used. Mods are shared under an open license (MIT unless you pick another).
7. **Only its own sites.** A YouTube mod touches YouTube only.
8. **Looked after.** If a site update breaks a mod and nobody fixes it, it gets switched off until someone does.

Folio mods (ones that restyle Folio itself) also:

- can't hide or fake the address, permission popups or security warnings;
- say which parts they change (`tabs`, `page`, `sidebar`, `toolbar`, `urlbar`, `newtab`, `menus`). Two mods that change the same part can't be on together.

One switch in Folio turns every mod off.
