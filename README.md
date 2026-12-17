Adds a separate 400 kW transformer buildable with correctly oriented MV/LV cable ports and native service controls.

## New in 1.0.3

- Adds a real custom `400 kW` capacity badge after the price using the local DCT ModKit 0.8.4 `badge` field; the display name stays **NOX 400 kW Transformer**.
- Requires the local DCT ModKit 0.8.4 fork in this repository's `Modkit/` folder; upstream ModKit does not yet include the custom `badge` field.
- Sets its build price to 128,000.
- Uses the transformer's native screen, service hatch, repair parts, and reset control.
- Includes the custom model, a rendered build-menu preview marked 400 kW, and aligned MV/LV cable ports.

## Install

1. Install upstream [DCT ModKit 0.8.3](https://github.com/ModworksDCT/DCTModKit/releases/tag/v0.8.3).
2. Back up the installed `ue4ss/Mods/DCTModKit/Scripts/dctmk/` folder. Copy this repository's `Modkit/ue4ss/Mods/DCTModKit/Scripts/dctmk/api.lua` and `buildables.lua` over the matching files in the game installation. This local fork adds the `badge` support required for the 400 kW card tag.
3. [Download BetterTransformers v1.0.3](https://github.com/Oxren/DCT-BetterTransformers/releases/download/BetterTransformers-v1.0.3/BetterTransformers-v1.0.3.zip) and extract `BetterTransformers` into the game's `DCTMods` directory.
4. Start the game.

The buildable appears as **NOX 400 kW Transformer** in the Power category. It provides 400 kW capacity and 2% loss.

## Links

- [All releases](https://github.com/Oxren/DCT-BetterTransformers/releases)
- [Source code](https://github.com/Oxren/DCT-BetterTransformers)
- [Report a bug or request a feature](https://github.com/Oxren/DCT-BetterTransformers/issues)
- [DCT ModKit](https://github.com/ModworksDCT/DCTModKit)

## New releases

Keep this description and install guide stable. For each release, update only the version in the `New in ...` heading and that version's release-specific bullets.
