Adds a separate 400 kW transformer buildable with correctly oriented MV/LV cable ports and native service controls.

## New in 1.0.4

- Keeps the buildable title explicit as **NOX Transformer 400 kW**; no custom card-badge extension is required.
- Requires DCT [ModKit 0.8.4](https://github.com/ModworksDCT/DCTModKit/releases/tag/v0.8.4) or newer.
- Allows the transformer outside normal build zones, with placement limited to configured yard bounds using `DCT.on_can_place`.
- Sets its build price to 128,000.
- Uses the transformer's native screen, service hatch, repair parts, and reset control.
- Includes the custom model, a rendered build-menu preview marked 400 kW, and aligned MV/LV cable ports.

## Install

1. Install DCT [ModKit 0.8.4](https://github.com/ModworksDCT/DCTModKit/releases/tag/v0.8.4) or newer.
2. [Download BetterTransformers v1.0.4](https://github.com/Oxren/DCT-BetterTransformers/releases/download/BetterTransformers-v1.0.4/BetterTransformers-v1.0.4.zip) and extract `BetterTransformers` into the game's `DCTMods` directory.
3. Set the actual yard X/Y coordinate bounds in `BetterTransformers/config.json` (world centimeters). The starter bounds are intentionally invalid, so placement is denied until configured.
4. Start the game.

The buildable appears as **NOX Transformer 400 kW** in the Power category. It provides 400 kW capacity and 2% loss.

## Links

- [All releases](https://github.com/Oxren/DCT-BetterTransformers/releases)
- [Source code](https://github.com/Oxren/DCT-BetterTransformers)
- [Report a bug or request a feature](https://github.com/Oxren/DCT-BetterTransformers/issues)
- [DCT ModKit](https://github.com/ModworksDCT/DCTModKit)

## New releases

Keep this description and install guide stable. For each release, update only the version in the `New in ...` heading and that version's release-specific bullets.
