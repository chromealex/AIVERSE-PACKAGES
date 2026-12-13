# aiverse.package.json

```json
{
  "schema": 2,
  "id": "terrain-pbr",
  "version": "1.0.0",
  "kind": "content",
  "category": "materials",
  "title": "Terrain PBR materials",
  "title-ru": "PBR-материалы ландшафта",
  "summary": "Up to 240 characters — the catalog card.",
  "summary-ru": "До 240 символов — карточка каталога.",
  "description": "Longer text on the website (optional).",
  "description-ru": "…",
  "license": "MIT",
  "minEngine": "2.2.0",
  "authors": ["AIVERSE"],
  "homepage": "https://…",
  "tags": ["terrain", "pbr"],
  "provides": { "materials": ["terrain_grass", "terrain_rock"] },
  "dependencies": { "other-package": "^1.0" },
  "install": {
    "mount": "materials/terrain",
    "mergeJson": [{ "from": "materials.json", "into": "materials.json" }]
  },
  "previews": ["preview.jpg", "preview-2.jpg"],
  "archive": { "url": "https://…/terrain-pbr-1.0.0.zip", "sha256": "…", "size": 82000000 }
}
```

| Field | Meaning |
|---|---|
| `id` | unique, equals the folder name; lowercase letters, digits, `-` |
| `version` | `MAJOR.MINOR.PATCH`; a published version is immutable |
| `kind` | how the engine treats it: `content` (copied into a project), `template` (a new project is created from it), `source` (authoring sources, only fetched into the cache), `script`, `plugin`, `tool` |
| `category` | catalog section, equals the parent folder: `templates`, `materials`, `textures`, `models`, `characters`, `scenes`, `audio`, `vfx`, `ui`, `scripts`, `plugins`, `tools` |
| `title`, `summary`, `description` | texts of the website card in **English**; translations are `<key>-<lang>`: `title-ru`, `summary-zh-CN`, … with lang one of `ru`, `zh-CN`, `ja`, `ko`, `es`, `pt-BR`, `de`, `fr` (a missing translation shows the English text) |
| `license` | SPDX id from the allowed list |
| `minEngine` | oldest engine version the package works with |
| `official` | `true`: made by the AIVERSE authors (`authors` must be `["AIVERSE"]`; only the catalog owner's pull requests may set it). The index repeats the flag, and the editor's start screen lists official templates without opening every package |
| `provides` | what it adds (material ids, type ids, template ids…): agents and `aiverse_pkg.py search` find packages by these |
| `dependencies` | other packages and version ranges (`^1.2`, `~1.2.3`, `>=1.0.0`, exact) |
| `install.mount` | folder inside the project where the payload is copied (`content`) |
| `install.mergeJson` | JSON objects from the payload merged into project files; existing ids are never overwritten |
| `previews` | preview images in the package folder (default: every `preview*.jpg/png/webp`) |
| `archive` | payload hosted over https instead of `files/`; `accept` writes it for packages that came with `files/` (their files are released as the archive and never enter main) |
| `viewer` | web 3D preview: `{"kind": "materials", "library": "materials.json", "items": [{"id": "terrain_grass", "title": "Grass", "title-ru": "Трава", "repeat": 2}], "repeat": 2}` or `{"kind": "models", "items": [{"model": "a.gltf", "title": "A", "title-ru": "А"}]}` (paths inside the payload; files a `.gltf` names outside it, e.g. textures of a dependency, are taken from that dependency); the `pages` workflow builds `view/<id>/<version>/` (files as published, textures at full size) and the site's **3D preview** opens it |

The archive (`<id>-<version>.zip`) holds `aiverse.package.json` at its root and the payload files;
`tools/catalog.py` builds it reproducibly (fixed timestamps, sorted entries).

## Asset packs (characters, scenes)

An asset pack is a `content` package in the category `characters` (VIVID digital humans: looks, built
characters, wardrobe) or `scenes` (ready scenes, prefabs, environments). It is installed as a **read-only
library**: `install.mount` must be `content/packs/<id>`, it never merges JSON into project files, and Studio
lists its items next to the project's own. Editing an item makes a local copy with a free name (a look goes to
`human-looks/`, a character to `content/Characters/`, a scene to `maps/` and `game.json`); the pack itself stays
as published, so `aiverse_pkg.py verify` and updates keep working. Paths inside pack documents are project
relative (`content/packs/<id>/…`, or the mount of a dependency such as `materials/terrain/…`).

`provides` is typed; every entry is `{"id", "title", "title-<lang>"…}` (`id`: `a-z0-9_-`), plus the fields below.
With `files/` in a pull request, `catalog.py check` requires each item's files:

| provides | Files in the payload | Extra fields |
|---|---|---|
| `looks` | `looks/<id>.json` (VIVID look preset, ≤ 512 KB), optional `looks/<id>.png` | `thumbnail` |
| `characters` | `characters/<id>/model.glb`, `appearance.json`, optional `source.json` | `look` (an id in `looks`) |
| `wardrobe` | `wardrobe/<id>/item.json` (`asset`, `slot`, bone or socket, masks) + its glb | `slot` |
| `scenes` | `scenes/<id>/map.json` (`size`, `entities`, …), optional `thumb.jpg` | `thumbnail` |
| `prefabs` | `prefabs/<id>.json` (an entity type: components, `view.model`) | |
| `environments` | `environments/<id>.json` (sky, light, fog, post, water settings) | |
| `models`, `materials` | as in other packages | |

No executables or scripts in a pack. Characters must come from redistributable sources (for example the
MakeHuman CC0 assets or your own models); exports of MetaHuman characters are not accepted, their licence
forbids redistribution outside Unreal Engine. `index.json` repeats the item counts of a pack in `counts`
(`{"looks": 12, "characters": 4}`) so cards need no manifest download.

```json
"category": "characters",
"license": "CC0-1.0",
"provides": {
  "looks": [{"id": "office-woman-30", "title": "Office worker", "title-ru": "Офисная сотрудница"}],
  "characters": [{"id": "office-woman-30", "title": "Office worker", "look": "office-woman-30"}]
},
"dependencies": {"vivid-base-body": "^1.0"},
"install": {"mount": "content/packs/vivid-starter-cast"}
```

## index.json and versions.json

Both are written by the `publish` workflow; never edit them by hand.

- `index.json` (repository root) is short: `schema` 2, `repo`, `pages`, `languages`, `categories`
  (`{id, title, title-ru, …}`) and `packages` → `{id, category, path}` of every published package
  (plus `official: true` for official ones).
- `<category>/<id>/versions.json` next to the manifest: `latest`, `versions` →
  `{url, sha256, size, files, unpackedSize, minEngine}`, absolute `previews` URLs, `readme` and the
  `viewer` URL of the 3D preview.

Consumers (the engine's `aiverse_pkg.py`, the website's Catalog page) read `index.json` from
`https://raw.githubusercontent.com/chromealex/AIVERSE-PACKAGES/main/index.json`, then
`<path>/aiverse.package.json` and `<path>/versions.json` of the packages they need.

## Project templates

A `template` package holds a whole project in its payload (`game.json` at the root). The engine's
`aiverse_pkg.py create <id> <folder>` and AIVERSE Studio's start screen create a new project from it.
`provides.engineTemplate` names the engine folder the template came from (`templates/<id>`), `provides.maps`
its map titles. Official templates are on the start screen; the others are found by search there.

## Dependencies between content packages

A package may use files of a package it depends on instead of carrying copies (rule "every texture
once"): a model pack refers to the textures of the material package with a relative path from its
mount, e.g. `../../../materials/terrain/textures/rock_basecolor_repeat.png` from `models/terraweave/rocks`.
`aiverse_pkg.py add` installs content dependencies into the project first (engine 3.1.0+).

## Studio plugins (plugin.json)

Native Studio plugins live in their own repositories; `plugins/<id>/plugin.json` holds only the
catalog listing (steps: [plugins/README.md](../plugins/README.md)). `index.json` repeats every listing in
its `plugins` array, with `preview` turned into an absolute URL and `url`/`release` added to each build.

| Field | Meaning |
|---|---|
| `schema`, `id` | `1`; `id` equals the folder name |
| `title` | plugin name, kept in its original capitalisation |
| `repository` | `https://github.com/<owner>/<repo>` — the plugin's source repository and its GitHub Releases |
| `status`, `builds` | `development` with `[]`, or `released` with `{target, platform, version, archive, size, sha256}` per build |
| `summary`, `note` | `{"en": …, "ru": …, …}`; `en` is required, `note` is optional |
| `credit` | optional attribution line |
| `preview` | optional `preview.png/jpg/webp` in the listing folder (≤ 1 MB) |
| `logo` | optional plugin symbol for light backgrounds: an `https://raw.githubusercontent.com/<owner>/<repo>/<ref>/<path>.svg` or `.png` URL in the **same repository** as `repository`. Pin `<ref>` to a release tag or a commit (it is one path segment, so a branch with `/` is not accepted). No query string, fragment or `.`/`..` segments |
| `logo-dark` | optional variant of `logo` for dark backgrounds, same rules; only together with `logo` |
| `requires` | IDs of other plugins it needs; a released plugin may only require released ones |

**Author signatures.** `plugins/<id>/signatures.json` (optional) holds the author's Ed25519 signature of each
build: `{"schema": 1, "builds": [{"version", "target", "sha256", "size", "signature"}]}`. The index generation
copies a signature into the build with the same version, target, sha256 and size, so regenerating `index.json`
keeps it, and a new archive gets none until it is signed again. Do not put `signature` into `plugin.json`. Studio
checks the signature against the author keys it ships (AIVERSE `tools/studio-plugins/verified-authors.json`); once
those keys are listed, plugins with full access install only with a valid signature. The author writes the file with
AIVERSE `tools/studio-plugins/sign.py builds index.json <github account> --into plugins --key <private key file>`
after `index.json` lists the new build, and commits only `signatures.json` (never the private key).

The logo is the plugin **symbol** from the AIVERSE brand pack (`AIVERSE/Plugins/`, brand guide
pp. 6–7): the square SVG canvas of the plugin templates (`viewBox="-7 -43 86 86"`, the symbol fills
about 80 % of it, e.g. `docs/brand/icon-on-light.svg` / `icon-on-dark.svg` of the plugin repository).
The website's plugin card shows it left of the plugin name at 1.7 cap heights of the name; a card
without `logo` is unchanged. Do not put the full signature (symbol + name) here: the card already prints the name.

```json
"logo": "https://raw.githubusercontent.com/chromealex/AIVERSE-SDK-Medical/v1.5.3/docs/brand/icon-on-light.svg",
"logo-dark": "https://raw.githubusercontent.com/chromealex/AIVERSE-SDK-Medical/v1.5.3/docs/brand/icon-on-dark.svg"
```
