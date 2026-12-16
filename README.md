# Better Transformers

Add a separate **400 kW** transformer to **DataCenter Tycoon**, based on the vanilla 160 kW Transformer Large. The 800 kW tier and **U**-key upgrade path remain future work.

> **Development status: in-game test build.** This version uses ModKit 0.8.1's buildable `set` to assign `CapacityKW: 400` only to `NOX400_AlignmentTest` and `model.move` to put the native monitor on the model's front panel. It does not change vanilla transformers. The socket windows have inset dark-grey backing panels intended to block the through-view while leaving the ports exposed. Monitor placement/readout and socket clearance still need verification. The model keeps the transformer's native `ServiceKit` and repair parts, removes duplicate modeled internals, adds transformer-blue surrounds around the hatch and start button, and has only its custom `service_door` follow the native `SvcHatch`. ModKit hides overlapping `SvcBay` and `SvcStartButton` rendering while retaining their interaction behavior; the model supplies the button appearance. Verify cover fit, clipping, animation, and repairs in-game before relying on it. Back up saves and test carefully.

Unofficial community project. Not affiliated with or endorsed by the developer of DataCenter Tycoon.

## Planned features

- Upgrade an existing 160 kW transformer to 400 kW, then 800 kW.
- Use **U** as the upgrade key (subject to key-binding support and conflict testing).
- Keep upgrades integrated with the game's build/shop experience where the available ModKit APIs allow it.
- Optionally provide distinct transformer models/icons for the higher tiers.

## Requirements

- DataCenter Tycoon.
- [DCT ModKit](https://github.com/ModworksDCT/DCTModKit) **0.8.2 or newer** (required for buildable `set`, model `move`, and current socket placement support).
- UE4SS **4.0.0 or newer**, installed as required by the ModKit.

## Install (when a release is available)

1. Install DCT ModKit using its [installation guide](https://github.com/MajinBarx/DCTModKit#installation).
2. Download the versioned `BetterTransformers-vX.Y.Z.zip` from this repository's **Releases** page.
3. Extract it into `DataCenter Tycoon\DCTMods\` so the folder contains `DCTMods\BetterTransformers\mod.json`.
4. Start the game and check the UE4SS/ModKit log for the mod status.

The next ModKit 0.8.2 service-hatch test package is `BetterTransformers-v0.1.19`, with transformer-blue surrounds and a model-mounted button visual; native button interaction remains enabled. The recorder never sells items by itself.

## Controls (planned)

| Key | Action |
| --- | --- |
| **U** | Not implemented yet; the 400 kW transformer is a separate shop item for now |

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

The diagnostic recorder identified `CapacityKW` on the `TransformerLarge` actor (160.0 on vanilla). The custom buildable now uses ModKit 0.8.1's `set: { "CapacityKW": 400 }`, limited to `NOX400_AlignmentTest`, so vanilla transformers remain unchanged. Verify saved values and power calculation in-game.

ModKit custom buildables can copy an existing buildable and appear beside it in the shop, with their own name, price, description, icon, and optionally an OBJ model. This repository defines `NOX400_AlignmentTest` based on `TransformerLarge`; the buildable's ModKit `set` field applies 400 kW only to this custom ID.

### Try the visual alignment test

1. Install the versioned ZIP into `DataCenter Tycoon\DCTMods\` (or copy this repository's mod files into `DCTMods\BetterTransformers\`).
2. Restart the game, then find **NOX 400 kW Transformer** in the Power build menu and place it in a disposable test save.
3. Plug each cable type into the matching labeled surround (MV into MV, LV into LV); send front/rear screenshots if either surround is still offset or the cable prompts disagree.

The model turns the information/front panel toward the LV ports and the radiator toward the MV side. `tools/orient_nox400_sockets.py` rotates the Y-up model +90 degrees, opens two 14.6 × 16.4 cm clearance windows, and adds inset SocketBacking panels at the ports. The original `NOX400.obj` stays unchanged. The static model screen is omitted; `model.move` positions the native monitor and places the native `ServiceKit` at `[10.5, 63, 40]`, matching the ModKit 0.8.1 NOX hinge example. `model.follow: { "service_door": "SvcHatch" }` makes only the custom door track the game's hatch; custom breaker/fuse/button geometry is removed so the transformer's native service parts remain in use. The fixed `service_frame` and button panel use the transformer Shell color; `SvcBay` and native `SvcStartButton` visuals are hidden to avoid white/overlapping parts, while ModKit keeps their interactions active. The custom button meshes are visual substitutes only. Verify cover fit, button targeting, monitor placement/live readout, hatch animation, repair targeting, and socket clearance in-game. The vanilla actor and footprint remain unchanged.

## Custom transformer models

Yes—ModKit supports an optional `.obj` model on a custom buildable. Models can be added later under the mod folder and referenced by the buildable definition. See the ModKit's [own 3D models guide](https://github.com/ModworksDCT/DCTModKit/blob/main/docs/models.md). A model changes appearance only; electrical capacity still needs a separate data/runtime implementation. Make sure any model and textures are your own or properly licensed.

## Save and multiplayer cautions

- Back up saves before testing. ModKit custom buildables are stored in saves; removing the mod can make placed custom buildables (and attached cables) disappear. Keep the same mod installed when loading saves that contain its custom items.
- Custom buildables require compatible mod files on every machine in a co-op session. Co-op behavior has not been verified for this project.
- Do not use this scaffold in a valuable save until a tested release is available.

## Source and releases

All implementation source and release assets should be published from this repository. Releases should follow the versioned ZIP style used by [Multi Move](https://github.com/Oxren/DCT-MultiMove/releases): for example, `BetterTransformers-v1.0.0.zip`, containing the installable mod folder. Source remains available in the repository at each release tag; no compiled binary is required for the planned Lua/JSON implementation.

## Development checklist

- [ ] Verify the custom transformer reaches 400 kW in-game and the native screen shows capacity and current load.
- [ ] Verify vanilla 50/160 kW transformers remain unchanged.
- [ ] Implement the 800 kW tier and U-key upgrades later.
- [ ] Add a safe U-key targeting/upgrade interaction and prevent repeated or invalid upgrades.
- [ ] Confirm whether the upgrade is saved correctly and whether a shop-tier alternative is more reliable.
- [ ] Test single-player, save/reload, key conflicts, and co-op policy.
- [ ] Package, document, and publish a versioned release ZIP.

## Issues

When reporting a problem, include the game version, ModKit version, what you expected and what happened, plus relevant log lines from the UE4SS log. Remove personal information before sharing logs.
