# Local ModKit fork provenance

- Upstream: [ModworksDCT/DCTModKit](https://github.com/ModworksDCT/DCTModKit)
- Base version: `v0.8.3` (MIT License; upstream copyright and license retained in `LICENSE`)
- Local API version: `0.8.4` (private fork; not an upstream release)
- Local change: support an optional `badge` string in buildable JSON and render it beside the price on build cards, with an inline-text fallback for incompatible card layouts.
- Main implementation: `ue4ss/Mods/DCTModKit/Scripts/dctmk/buildables.lua`
- Runtime compatibility version: `ue4ss/Mods/DCTModKit/Scripts/dctmk/api.lua`

This folder contains the complete v0.8.3 source snapshot, including the upstream native source and included runtime binaries, plus the local badge change. The badge feature is Lua/UMG-only and does not alter or rebuild the native components. Back up the installed ModKit before copying the two modified Lua files into the game.
