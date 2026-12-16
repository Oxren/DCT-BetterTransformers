# Better Transformers

Increase the power capacity of transformers in **DataCenter Tycoon**. The planned upgrade path is **160 kW → 400 kW → 800 kW**, using the game's existing transformer as the starting point and the **U** key for upgrading.

> **Development status: visual alignment test only.** A separate custom buildable now copies the verified `TransformerLarge` buildable and references the screenshot-oriented `models/NOX400_SocketMapTest.obj` model at the ModKit's metre-based scale (`100`). The custom buildable still uses the vanilla 160 kW behavior: the 400 kW capacity and U-key upgrade are not implemented. Do not treat this as a functional 400 kW transformer or use it in important saves.

Unofficial community project. Not affiliated with or endorsed by the developer of DataCenter Tycoon.

## Planned features

- Upgrade an existing 160 kW transformer to 400 kW, then 800 kW.
- Use **U** as the upgrade key (subject to key-binding support and conflict testing).
- Keep upgrades integrated with the game's build/shop experience where the available ModKit APIs allow it.
- Optionally provide distinct transformer models/icons for the higher tiers.

## Requirements

- DataCenter Tycoon.
- [DCT ModKit](https://github.com/MajinBarx/DCTModKit) **0.6.0 or newer** for custom buildables; use a newer compatible release when available.
- UE4SS **4.0.0 or newer**, installed as required by the ModKit.

## Install (when a release is available)

1. Install DCT ModKit using its [installation guide](https://github.com/MajinBarx/DCTModKit#installation).
2. Download the versioned `BetterTransformers-vX.Y.Z.zip` from this repository's **Releases** page.
3. Extract it into `DataCenter Tycoon\DCTMods\` so the folder contains `DCTMods\BetterTransformers\mod.json`.
4. Start the game and check the UE4SS/ModKit log for the mod status.

The latest release is a diagnostic visual-test build. It still behaves as the vanilla 160 kW transformer; the recorder does not alter capacity or sell items by itself.

## Controls (planned)

| Key | Action |
| --- | --- |
| **U** | Upgrade a targeted 160 kW transformer to 400 kW, or a 400 kW transformer to 800 kW |

The exact interaction (whether U acts on a looked-at transformer, opens a confirmation, or is configurable) will be finalized after in-game testing. Key conflicts with the base game and other mods must be checked before release.

## Build from source

The source is the contents of this repository. A distributable ZIP should contain the `BetterTransformers/` mod folder, not the Git repository metadata:

```text
DCTMods/
└── BetterTransformers/
    ├── mod.json
    ├── main.lua
    ├── recorder.lua
    ├── buildables/
    │   └── transformers.json # NOX 400 visual alignment test buildable
    └── models/
        ├── NOX400.obj                       # supplied source model
        ├── NOX400_SocketMapTest.obj      # rotated visual-test model
        └── NOX400.mtl
```

During development, copy this repository's mod files into `DCTMods\BetterTransformers\`. Restart the game after changing `mod.json` or `buildables/*.json`; the ModKit creates buildables at game start. Runtime Lua changes may be reloadable with the ModKit's reload command, depending on what is changed.

## Diagnostic recorder

The recorder is for collecting runtime properties and sale/removal calls; it does not modify transformer values and never sells an item by itself. It writes `sell_report.txt` in the BetterTransformers mod folder.

- **Read transformer values:** look at the NOX test transformer and press **Shift+J** to start, then press **Shift+J** again immediately to stop. No sale is needed. Send the `VALUE` lines from `sell_report.txt`.
- **Trace sale behavior:** look at a cheap, disposable item, press **Shift+J**, sell that item normally, then press **Shift+J** again (or wait 90 seconds). Do not use the transformer for this test; selling it would remove it.

The report is capped at 700 lines and records relevant power/load/capacity/output/usage properties from the aimed actor and its components.

## Finding the correct transformer data

Do not guess the buildable ID or power-property name. With ModKit installed, use **Ctrl+F8** in-game to write the data dump under `DCTMods\_dump\`, then inspect `assets.json` and the settings dump for the existing 160 kW transformer. **Ctrl+F6** can search tweakable values. Record the exact buildable base and the relevant capacity/throughput property before implementing the tiers.

ModKit custom buildables can copy an existing buildable and appear beside it in the shop, with their own name, price, description, icon, and optionally an OBJ model. This repository now defines `NOX400_AlignmentTest`, based on the verified `TransformerLarge` ID. It is deliberately labeled as a visual test: a copied buildable places the same underlying 160 kW object, so this entry does **not** increase transformer capacity. The capacity property or runtime upgrade mechanism must still be implemented and tested.

### Try the visual alignment test

1. Install the versioned ZIP into `DataCenter Tycoon\DCTMods\` (or copy this repository's mod files into `DCTMods\BetterTransformers\`).
2. Restart the game, then find **NOX 400 kW Transformer (visual test)** in the Power build menu and place it in a disposable test save.
3. Plug each cable type into the matching labeled surround (MV into MV, LV into LV); send front/rear screenshots if either surround is still offset or the cable prompts disagree.

The latest model turns the information/front panel toward the LV ports and the rear radiator toward the MV ports. `tools/orient_nox400_sockets.py` rotates the Y-up model +90 degrees and opens two 14.6 × 16.4 cm clearance windows through the tank panels at the cable-node centers. The original `NOX400.obj` stays unchanged; other geometry, materials, and face indices are retained apart from the four local tank faces replaced by window borders. The custom static screen mesh is omitted, and `model.keep: ["Screen"]` asks ModKit to preserve the original actor's screen component so its live readout can be tested. The buildable still inherits 160 kW behavior until the real capacity property is identified and changed; the 400 kW value and live usage are not yet verified. The vanilla footprint, collision, sockets, and actor remain unchanged.

## Custom transformer models

Yes—ModKit supports an optional `.obj` model on a custom buildable. Models can be added later under the mod folder and referenced by the buildable definition. See the ModKit's [own 3D models guide](https://github.com/ModworksDCT/DCTModKit/blob/main/docs/models.md). A model changes appearance only; electrical capacity still needs a separate data/runtime implementation. Make sure any model and textures are your own or properly licensed.

## Save and multiplayer cautions

- Back up saves before testing. ModKit custom buildables are stored in saves; removing the mod can make placed custom buildables (and attached cables) disappear. Keep the same mod installed when loading saves that contain its custom items.
- Custom buildables require compatible mod files on every machine in a co-op session. Co-op behavior has not been verified for this project.
- Do not use this scaffold in a valuable save until a tested release is available.

## Source and releases

All implementation source and release assets should be published from this repository. Releases should follow the versioned ZIP style used by [Multi Move](https://github.com/Oxren/DCT-MultiMove/releases): for example, `BetterTransformers-v1.0.0.zip`, containing the installable mod folder. Source remains available in the repository at each release tag; no compiled binary is required for the planned Lua/JSON implementation.

## Development checklist

- [ ] Confirm exact 160 kW transformer buildable ID and its capacity property in a current ModKit dump.
- [ ] Implement and verify 400 kW and 800 kW values without changing unrelated transformers.
- [ ] Add a safe U-key targeting/upgrade interaction and prevent repeated or invalid upgrades.
- [ ] Confirm whether the upgrade is saved correctly and whether a shop-tier alternative is more reliable.
- [ ] Test single-player, save/reload, key conflicts, and co-op policy.
- [ ] Package, document, and publish a versioned release ZIP.

## Issues

When reporting a problem, include the game version, ModKit version, what you expected and what happened, plus relevant log lines from the UE4SS log. Remove personal information before sharing logs.
