# Studio plugins

[Medical SDK](https://github.com/chromealex/AIVERSE-SDK-Medical) · [Hospital SDK](https://github.com/chromealex/AIVERSE-SDK-Hospital) · [Vision SDK](https://github.com/chromealex/AIVERSE-Vision-SDK) · [Simulation SDK](https://github.com/chromealex/AIVERSE-Simulation-SDK) · [GENESIS SDK](https://github.com/chromealex/AIVERSE-SDK-GENESIS) · [Human Creator](https://github.com/chromealex/AIVERSE-SDK-HumanCreator) · [Website](https://chromealex.github.io/AIVERSE/plugins.html)

Each plugin has its own source repository and GitHub Releases. Store only its listing and optional preview here. Native Studio extensions are separate from packages mounted into project content.

1. Create `plugins/<id>/plugin.json` following the examples. Use a unique ID, a GitHub repository, English summary and optional translations. List dependency IDs in `requires`. Optionally set `logo` (and `logo-dark`) to the plugin symbol SVG/PNG in its own repository on raw.githubusercontent.com, pinned to a tag or commit; fields: [docs/manifest.md](../docs/manifest.md#studio-plugins-pluginjson). For an unreleased project use `development` and empty builds.
2. Publish the ZIP in the plugin repository under `v<version>`. For each build set target, platform, version, archive basename, exact size and SHA-256. Use `released` once builds are available. Never replace a published ZIP.
3. Optional, needed for full access once Studio ships author keys: sign the builds with AIVERSE `tools/studio-plugins/sign.py builds index.json <github account> --into plugins --key <private key file>` after the index lists them, and commit `plugins/<id>/signatures.json` ([format](../docs/manifest.md#studio-plugins-pluginjson)).
4. Run `python3 tools/catalog.py check`, `python3 tools/test_catalog.py` and `python3 tools/catalog.py index`. Review the generated `plugins` array in index.json. The publish workflow also regenerates it on main. The website reads it at page load.
