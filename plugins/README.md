# Studio plugins

[Medical SDK](https://github.com/chromealex/AIVERSE-SDK-Medical) · [Hospital SDK](https://github.com/chromealex/AIVERSE-SDK-Hospital) · [Vision SDK](https://github.com/chromealex/AIVERSE-Vision-SDK) · [Simulation SDK](https://github.com/chromealex/AIVERSE-Simulation-SDK) · [Website](https://chromealex.github.io/AIVERSE/plugins.html)

Each plugin has its own source repository and GitHub Releases. Store only its listing and optional preview here. Native Studio extensions are separate from packages mounted into project content.

1. Create `plugins/<id>/plugin.json` following the examples. Use a unique ID, a GitHub repository, English summary and optional translations. List dependency IDs in `requires`. Optionally set `logo` (and `logo-dark`) to the plugin symbol SVG/PNG in its own repository on raw.githubusercontent.com, pinned to a tag or commit; fields: [docs/manifest.md](../docs/manifest.md#studio-plugins-pluginjson). For an unreleased project use `development` and empty builds.
2. Publish the ZIP in the plugin repository under `v<version>`. For each build set target, platform, version, archive basename, exact size and SHA-256. Use `released` once builds are available. Never replace a published ZIP.
3. Run `python3 tools/catalog.py check`, `python3 tools/test_catalog.py` and `python3 tools/catalog.py index`. Review the generated `plugins` array in index.json. The publish workflow also regenerates it on main. The website reads it at page load.

## Vision SDK

Start with one camera and add more views as needed. Compare recordings, check frame rates and dropped frames, match objects across views and annotate datasets.

Import timestamped detections for any category as JSON. Draw outlines on photos, create classes and export annotations. The built-in detector covers parcels. The traffic example uses an external model.

[Download 0.7.39](https://github.com/chromealex/AIVERSE-Vision-SDK/releases/download/v0.7.39/Vision-SDK-0.7.39.zip) · Studio aiverse-panel-1

[Motorway A40](https://commons.wikimedia.org/wiki/File:Motorway_A40_-_on_bridge_above_the_traffic.webm) · Kathinka Engels, Sounds of Changes · [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) · resized frames with vehicle detections and English labels.

[SLAM machine](https://commons.wikimedia.org/wiki/File:SLAM_machine_in_BRS2_Amazon_fulfilment_centre_in_Swindon_01.webm) · Marc Auledas Noguera (Auledas) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) · resized frame with parcel annotations.
