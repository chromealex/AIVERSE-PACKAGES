# nature-scenes

Three ready nature maps, 96×96 cells each, on TerraWeave terrain:

| Scene | What | Environment | Objects |
|---|---|---|---|
| `alpine-meadow` | open rolling meadow with rock fields and conifer groves at the edges | day | 219 |
| `pine-forest` | dense pine, spruce and fir forest with a rocky clearing in the middle | dusk | 478 |
| `rocky-lake` | a lake in a basin (water cells `~`), boulders along the shore, mixed trees | overcast | 162 |

The pack also includes 18 prefabs (one entity type for each tree and rock model the scenes use) and three
environments (`day`, `dusk`, `overcast`).

Install into a project (Studio: Catalog, Scenes; or from the command line). The dependencies `terrain-pbr`,
`terraweave-rocks` and `terraweave-trees` are installed too:

```sh
python3 tools/pkg/aiverse_pkg.py add nature-scenes --project <project>
python3 tools/pkg/aiverse_pkg.py assets --project <project> --pack nature-scenes
python3 tools/pkg/aiverse_pkg.py copy nature-scenes/scenes/pine-forest --project <project>
python3 tools/pkg/aiverse_pkg.py copy nature-scenes/environments/dusk --project <project> --map maps/<map>.json
```

MCP: `scene_add_from_pack {pack: "nature-scenes", scene: "pine-forest"}` adds the scene as a new map. It writes
`maps/<name>.json`, adds an entry to `game.json` `maps` and puts the prefabs the scene uses into the project's
rules `types`. `pack_copy {pack: "nature-scenes", type: "environments", item: "dusk", map: "maps/<map>.json"}`
sets the lighting and the physical sky of an existing map.

The pack is a read-only library in `content/packs/nature-scenes`:

| Path | What |
|---|---|
| `scenes/<id>/map.json` | the map: TerraWeave heightfield (`terrain.corners`, recipe in `terraweave`), entities, `lighting`, `postfx.physicalSky` |
| `scenes/<id>/thumb.jpg` | engine frame of the scene |
| `prefabs/tw-<tree>.json`, `prefabs/tw-rock-<n>.json` | entity types: `view.model` on `models/terraweave/trees/…` and `models/terraweave/rocks/…` |
| `environments/<id>.json` | map environment keys only: `lighting`, `postfx` (with `physicalSky`) |

The scenes are scenery: the two player slots have no start objects. A game adds its own starts, or uses the
scene as a backdrop. Entities are neutral (`owner` 0). Each one keeps the yaw and scale the scatter brush chose
(`components.Transform`).

## How it was made

Built with the engine's MCP operations. `map_new` creates the map and `terraweave_generate` bakes the terrain
(seeds 4101, 4202, 4303). On the lake map, `terrain_sculpt` and `terrain_paint` make the basin and the water.
`terrain_scatter` places the trees and rocks. The frames were taken with the game client
(`AIVERSE_SCREENSHOT`, fixed frame 240).

## Licence

MIT, like the engine. The models come from the `terraweave-trees` and `terraweave-rocks` packages (MIT) and are
not copied into this pack.
