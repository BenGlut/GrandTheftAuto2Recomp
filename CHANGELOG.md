# Changelog

Newest first. Versions follow `0.MINOR.PATCH`: MINOR for something new for the player, PATCH for corrections only.

## 0.4.0 (2027-01-02)

- DualPass HD works in the second district: its graphics file was read 96 bytes too early, so nothing there was replaced.
- Newer engine.
- The kits no longer carry the memory cards of the engine's own tests.

## 0.3.0 (2026-12-29)

- Cars, people and objects no longer change size as they move. The game computes their corners with fractions of a dot and then cuts them
  off; the picture now keeps the fractions (at 4x the cars jumped by up to 8 pixels in width).
- DualPass HD: the cars, their damaged parts and the roads now get the AI's second pass too, where it stays close to the original. The pack is
  made again at the first start with the HD textures on, which takes about 3 and a half minutes on a Mac mini M6.
- Newer engine.

## 0.2.0 (2026-12-29)

- DualPass HD textures, made on your computer from your own disc: the streets, the people, the cars, the letters and the menus. Off until you
  turn it on in the launcher's Mods page. It needs OpenGL.
- The loading screens, the legal texts and the films stay as they are on the disc.
- A new kit unzipped over an older folder now asks for Generate & rebuild; the older game would have started without a word.

## 0.1.0

First version, for the European disc (SLES-01404).

- The game runs as a native program from your own disc: title, menus, the five languages of the disc, the streets.
- Saving in the church and loading again after a restart.
- No BIOS file needed: the free OpenBIOS is in the kit.
- Played by a script, 20 minutes on foot and in cars: full speed, no sound underrun.
- DualPass HD textures are not in this version.
