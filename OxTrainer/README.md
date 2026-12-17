# OxTrainer (private testing)

A private, opt-in DataCenter Tycoon test menu. **Disabled by default** so it does not load for other players unless they deliberately enable it.

## Enable

1. Install DCT ModKit 0.8.3 or newer.
2. Place the `OxTrainer` folder in `DCTMods`.
3. Set `"enabled": true` in `OxTrainer/mod.json` (or enable it in the ModKit launcher if offered).
4. Load a save and press **Shift+F7**. The ModKit UI handles mouse input and Esc to close.

## Current controls

- View current company money and add/remove money in a configurable amount. Uses the ModKit host-only money API, so this requires an active save and host authority.
- Request a ModKit data reload.
- Write current level, money, and host status to `UE4SS.log`.

The screenshot-inspired token, XP, level, movement, HUD, maintenance, cable-damage, viral-launch, and team-morale controls are not wired yet. Those require confirmed game APIs; OxTrainer deliberately does not guess at internal fields or invoke unknown console commands. The menu is opened by Shift+F7 for now; it is not inserted into the game's pause/settings screen.
