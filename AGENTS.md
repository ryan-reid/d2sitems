# Repository Guidelines

## Project Structure & Module Organization

- Root C# files implement the .NET 10 CLI and save engine: `Program.cs`, `SaveInspectorEngine.cs`, `ItemTransferManager.cs`, `MuleGenerator.cs`, and related helpers.
- `web_ui.py` serves the local static UI and WebAssembly engine (matching GitHub Pages); `find_items.py`, `fetch.py`, and `mule.py` provide command-line utilities.
- `web/` contains HTML, CSS, JavaScript, and item artwork in `web/assets/`. Treat `web/_framework/` as generated WebAssembly output.
- `src/D2SWasm/` links shared root C# engine files and embeds game data for browser execution. Keep shared logic compatible with both targets.
- `tests/` contains browser checks, a snapshot harness, the C# inspector, and save fixtures under `tests/fixtures/`.

## Build, Test, and Development Commands

Run commands from the repository root with the .NET 10 SDK and Python installed.
Initialize `git submodule update --init --recursive` and enable `git config core.hooksPath .githooks`.
BK source data lives only under `mods/BKDiablo`; never mirror it into this repository.
`python scripts/build_web_assets.py` builds ignored browser artifacts directly from the submodule.

- `dotnet build d2sitems.csproj` — compile the CLI.
- `dotnet run -- "path/to/saves"` — parse saves and generate searchable JSON; configure game data paths first.
- `python web_ui.py --no-browser` — serve the 100% client-side explorer at `http://localhost:5000` (matching GitHub Pages); `run_ui.bat` also opens a browser.
- `dotnet publish src/D2SWasm/D2SWasm.csproj -c Release -o web/wasm` — publish the browser engine. Copy `web/wasm/wwwroot/_framework` into `web/` for local use, matching `.github/workflows/deploy-pages.yml`.
- `python tests/snapshot_harness.py --help` — list snapshot capture and byte-diff commands.

## Coding Style & Naming Conventions

Match surrounding code: four-space indentation for C# and Python, two spaces for JavaScript. Use PascalCase for C# types and public members, snake_case for Python functions, and camelCase for JavaScript variables and functions. Preserve C# nullable annotations. No repository-wide formatter or linter is configured; avoid unrelated reformatting.

## Testing Guidelines

Run `powershell -File scripts/run_all_qa.ps1` for the full 4-tier matrix (SaveSafety, EngineRegressions, Python unit tests, and browser WASM regressions). Alternatively, run `dotnet run --project tests/save_safety/SaveSafety.csproj` for crash recovery, `dotnet run --project tests/engine_regressions/EngineRegressions.csproj` for fixture/parsing checks, and `python -m unittest tests/test_catalog.py tests/test_api.py tests/test_edit_workspace.py tests/test_server.py tests/test_release_monitor.py` for server/catalog checks. Serve the repository root and open `tests/browser_regressions.html` for WASM checks. No coverage threshold is configured. Use disposable copies and byte diffs for mutations; preserve golden fixtures.


## Commit & Pull Request Guidelines

History mixes imperative subjects with `feat(scope):` and `fix(scope):`; use concise, action-oriented messages. PRs should explain behavior changes, reference relevant issues, list validation performed, and include screenshots for UI changes.

## Save Safety & Configuration

Configure `d2sitems.conf` for local save and extracted game-data paths. Preserve backup and transactional safeguards when changing save-writing code. Use disposable copies for mutation tests; never overwrite golden fixtures casually.

## BKDiablo Data Priority

Use BKDiablo definitions, layouts, and artwork first; use retail only for missing matches. Record provenance and keep `docs/REPAIR_CHECKLIST.md` current.

Follow the BT-BKDiff data conventions (canonical rules in `E:/Games/GeminiDiff/BT-BKDiff/AGENTS.md`, implementation in its `scripts/d2lib`):

- Derive gameplay values and user-facing names from the source tables and their enUS localization, following the file relationships the game uses. Do not introduce hardcoded affix names, class/skill-tab names, item-type labels, roll ranges, socket counts, or parallel rename tables.
- Read modifier values from their min, max, and parameter fields according to the property definition; preserve the property's add-or-replace behavior.
- For Diablo II engine/UI logic, formulas, breakpoints, or bit-shifts, audit against PhrozenKeep (d2mods.info guides and the `ThePhrozenKeep/D2MOO` decompilation) before guessing or hardcoding. D2MOO targets 1.10f; confirm D2R-specific behavior against the DataGuide where they diverge.
- A UI-only naming override is permitted solely for a verified internal-name vs display-name mismatch. Investigate the source records and localization keys first, document the mismatch, and keep source identifiers for grouping/matching while using localized labels to distinguish similarly named effects.
- Cover data-resolution changes with regression tests that include new records, missing localization, and similarly named properties.

## Character Gear and Farming Reviews

For character/item rescans, owned-gear recommendations, MF/FCR optimization, partial/full set comparisons, or farming-loadout reviews, read `.agents/skills/d2-gear-advisor/SKILL.md`. Use fresh snapshots and actual saved rolls; previous reports are comparison baselines, not current inventory. The skill includes a snapshot helper and the BK-specific calculation lessons from Holy's reviews. A review does not authorize equipping, transferring, crafting, socketing, or rewriting saves.

## Live Tracker, Overlays and Loot Alerts

For `scripts/mob_tracker*.py` development, live memory/item inspection, missing
alerts, native overlays, counters/XP, high-end rules or upstream BK affix reviews,
read `.agents/skills/d2-tracker-maintainer/SKILL.md`. It contains validated layouts,
failure cases, diagnostic helpers and the history-preserving restart workflow.
Inspect current process/data/rule state; never reuse old PIDs or assume a proposed
rule is enabled. Keep tracker alerts separate from the game's actual filter.
Preserve strict expensive-base preferences and Worldstone-shard/crafting-tablet
exclusions unless the user changes them. Retain verified-property gating and
independent charm-family conditions: large-charm standalone pierce does not
require mastery.
