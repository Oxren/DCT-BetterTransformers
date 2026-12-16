Adds a custom 400 kW transformer with correctly oriented MV/LV cable ports and native service controls.

## New in 1.0.0

- Requires DCT ModKit 0.8.2 or newer.
- Adds the NOX 400 kW transformer as a separate buildable; vanilla transformers are unchanged.
- Includes matched MV and LV cable-port placement, a live native screen, and the transformer's native service hatch, repair parts, and reset control.
- Positions the service-hatch surround and reset control for the custom model.

## Install

1. Download `TransformersPlus-v1.0.0.zip` from the GitHub release.
2. Extract the `TransformersPlus` folder into the game's Mods directory.
3. Start the game with DCT ModKit 0.8.2 or newer enabled.

The buildable is listed as **NOX 400 kW Transformer** in the Power category. It provides 400 kW capacity and 2% loss.

## Project files

- `mod.json`, `main.lua`, and `recorder.lua` — mod metadata and Lua code.
- `buildables/transformers.json` — buildable definition and model/component placement.
- `models/` — transformer OBJ and material files.
- `tools/orient_nox400_sockets.py` — source-model orientation and socket-window generator.

## New releases

Each release keeps this description and install guide stable. Only the version in the `New in ...` heading and its release-specific bullet list should change.
