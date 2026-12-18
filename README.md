Adds a separate 400 kW transformer buildable with correctly oriented MV/LV cable ports and native service controls.

## New in 1.0.6

- Keeps the buildable title explicit as **NOX Transformer 400 kW**; no custom card-badge extension is required.
- Requires DCT [ModKit 0.8.4](https://github.com/ModworksDCT/DCTModKit/releases/tag/v0.8.4) or newer.
- Allows the transformer to be built anywhere outside the game's normal build zones (`outside: true`); no custom location restriction is applied.
- Uses the model bounds as the build footprint and hides the base transformer's redundant service bay, while preserving the working service controls.
- Sets its build price to 128,000.
- Uses the transformer's native screen, service hatch, repair parts, and reset control.
- Includes the custom model, a rendered build-menu preview marked 400 kW, and aligned MV/LV cable ports.

## Install

1. Install DCT [ModKit 0.8.4](https://github.com/ModworksDCT/DCTModKit/releases/tag/v0.8.4) or newer.
2. [Download BetterTransformers v1.0.6](https://github.com/Oxren/DCT-BetterTransformers/releases/download/BetterTransformers-v1.0.6/BetterTransformers-v1.0.6.zip) and extract `BetterTransformers` into the game's `DCTMods` directory.
3. Start the game.

The buildable appears as **NOX Transformer 400 kW** in the Power category. It provides 400 kW capacity and 2% loss.

## Model notes

I reviewed the model approaches in the linked mods and the ModKit model guide. OfficeCat generates a custom triangle mesh procedurally; Area Extension builds scenery from blocks and basic shapes; PosterMod and the shelf mods mainly reuse game models. BetterTransformers already uses a custom Wavefront OBJ/MTL, which is the ModKit path for a fully custom buildable model. Its OBJ has 16,551 triangles across 17 named groups, with flat MTL material colours and no texture maps. The named groups let the ModKit animate the service door with the base hatch. The latest model metadata uses the model's extent for the build footprint and hides the base `SvcBay` mesh to avoid a duplicate service bay, while retaining the functioning service kit.

The model's appearance does not replace the base object's collision or cable socket positions; those remain properties of `TransformerLarge`. In-game visual, footprint, repair, and cable-alignment checks are still needed after the metadata changes.

## Links

- [All releases](https://github.com/Oxren/DCT-BetterTransformers/releases)
- [Source code](https://github.com/Oxren/DCT-BetterTransformers)
- [Report a bug or request a feature](https://github.com/Oxren/DCT-BetterTransformers/issues)
- [DCT ModKit](https://github.com/ModworksDCT/DCTModKit)

## New releases

Keep this description and install guide stable. For each release, update only the version in the `New in ...` heading and that version's release-specific bullets.
