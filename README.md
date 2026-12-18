Adds separate 400 kW and 800 kW transformer buildables with native service controls.

## New in 1.0.8

- Adds an 800 kW NOX transformer using the uploaded `NOX800.obj`/`NOX800.mtl` model and `CapacityKW: 800`.
- The 800 kW buildable keeps the 400 kW unit's price, outside placement, model footprint, working service controls, and service-hatch setup.
- Keeps the original 400 kW buildable unchanged.
- Requires DCT [ModKit 0.8.4](https://github.com/ModworksDCT/DCTModKit/releases/tag/v0.8.4) or newer.

## Install

1. Install DCT [ModKit 0.8.4](https://github.com/ModworksDCT/DCTModKit/releases/tag/v0.8.4) or newer.
2. [Download BetterTransformers v1.0.8](https://github.com/Oxren/DCT-BetterTransformers/releases/download/BetterTransformers-v1.0.8/BetterTransformers-v1.0.8.zip) and extract `BetterTransformers` into the game's `DCTMods` directory.
3. Start the game.

The buildables appear as **NOX Transformer 400 kW** and **NOX Transformer 800 kW** in the Power category. They provide their named capacities and use the same 2% loss setting.

## Model notes

I reviewed the model approaches in the linked mods and the ModKit model guide. OfficeCat generates a custom triangle mesh procedurally; Area Extension builds scenery from blocks and basic shapes; PosterMod and the shelf mods mainly reuse game models. BetterTransformers uses custom Wavefront OBJ/MTL models, the ModKit path for fully custom buildables. NOX400 has 16,551 triangles across 17 named groups; NOX800 has 31,813 triangles across 43 named groups. Both use flat MTL material colours and no texture maps. The shared `service_door` group follows the base hatch; both models use the same service-kit positioning and keep the base `SvcBay` visible. Both reserve placement using their model bounds.

The model's appearance does not replace the base object's collision or cable socket positions; those remain properties of `TransformerLarge`. In-game visual, footprint, repair, and cable-alignment checks are still needed after the metadata changes.

## Links

- [All releases](https://github.com/Oxren/DCT-BetterTransformers/releases)
- [Source code](https://github.com/Oxren/DCT-BetterTransformers)
- [Report a bug or request a feature](https://github.com/Oxren/DCT-BetterTransformers/issues)
- [DCT ModKit](https://github.com/ModworksDCT/DCTModKit)

## New releases

Keep this description and install guide stable. For each release, update only the version in the `New in ...` heading and that version's release-specific bullets.
