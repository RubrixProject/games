# Games status

## Works today

Tideball and Regatta build as SDK games. The public Studio operations build two 100,000-visual scenes. On Windows the two-team game passed solo scoring, 16-client loopback, delayed and lossy networking, MCP editing, Studio undo, signed export, reinstall and offline restart. See [measurements](compare/README.md).

## In progress

Phase 8 developer preview. Report gameplay and creation issues with the game release number and the exact engine revision.

## Next

Collect real input feedback, 16 human players, a physical LAN, independent creators and comparative measurements. The Luau script has not run. Correction cost misses the 4 ms target.

Standalone builds preserve development line tables for game diagnostics and apply the same dependency profile to nested Cargo runs. The standalone formatter checks all local workspace members without following other repositories’ test dependencies.
