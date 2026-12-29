# The rules

I try every mod myself before it goes into Folio. The bot checks what it can and tells you right away.

**Your mod**

1. **Wallpaper colors.** Colors come from the wallpaper: `var(--mod-accent)`, `--mod-on-accent`, `--mod-bg`, `--mod-surface`, `--mod-surface-2`, `--mod-text`, `--mod-muted`, `--mod-line`. Change the wallpaper, the mod changes with it. A few fixed colors are fine for things like a logo. Shadows can stay dark. `--mod-invert` flips a dark logo on dark wallpapers only.
2. **Readable everywhere.** All text, on light and dark wallpapers. Look at buttons too: accent text on an accent button can't be read.
3. **Doesn't break the site.** Buttons still work, nothing is covered, the page doesn't slide sideways, and the site's warnings stay visible. (Blocking ads is Folio's ad blocker's job, so mods don't need to.)
4. **Only its own sites.** A YouTube mod touches YouTube only.
5. **CSS only.** Nothing loaded from other sites: no `@import`, no web fonts, no outside pictures (small `data:` pictures are fine).
6. **Your own work, or you have permission.** Credit everyone whose work or ideas you used. Mods are shared under an open license (MIT unless you pick another).

**Its page**

7. **A real before/after thumbnail.** Take a screenshot of the site without your mod and one with it, the same page both times, and put them side by side. No title cards, no logos on a background, no made-up pictures. 16:9, at least 640 wide, under 2 MB. A GIF that goes from before to after is fine too.
8. **A short name and one clear line.** The name is 25 characters at most, the line 100. Then up to five points about what it changes.

**After it's in**

9. **It has to work in every Folio version that has mods.** Mods are tested on the real site and in all those versions before they're approved, and again before every Folio release.
10. **Looked after.** If a site update breaks a mod, it's switched off for everyone until it's fixed, then it comes back on its own.

Folio mods (ones that restyle Folio itself) also:

- can't hide or fake the address, permission popups or security warnings;
- say which parts they change (`tabs`, `page`, `sidebar`, `toolbar`, `urlbar`, `newtab`, `menus`). Two mods that change the same part can't be on together.

Following the rules doesn't mean a mod gets in. I pick the ones that make a site clearly better, and I can say no to a mod or take one out if it doesn't fit Folio.

One switch in Folio turns every mod off.
