# fire-smoke-flipbooks

Full-resolution fire and smoke flipbooks for SpectraFX sprite particles.

| File | Size | Frames |
|---|---|---|
| `flame_tall_full_16x4.png` | 2048×1024 | 16×4 |
| `fireball_full_8x8.png` | 1024×1024 | 8×8 |
| `smoke_full_8x8.png` | 1024×1024 | 8×8 |

Install into a project:

```sh
python3 tools/pkg/aiverse_pkg.py add fire-smoke-flipbooks --project <project>
```

The sheets go to `<project>/fx/flipbooks`. Name one in a SpectraFX `SpriteOutput` by its project path,
for example `"texture": "fx/flipbooks/smoke_full_8x8.png", "frames": [8, 8]`.

The engine keeps the half-resolution sheets with the same frame grids (`engine/fx/physis/flame_tall_16x4.png`,
`fireball_8x8.png`, `smoke_8x8.png`), which the built-in PHYSIS fire and smoke effects use. These full-resolution
versions were in the engine (`engine/fx/physis/*_full_*`, engines 3.1.0 and 3.2.0) until December 2026. A project
that named those paths installs this package and names `fx/flipbooks/<file>` instead, or drops `_full` to use the
engine's sheet.

## Licence and origin

CC0 1.0 (public domain dedication). Source: Unity Technologies, "Free VFX image sequences and flipbooks"
(FireBall01, WispySmoke01, Flame02), converted from TGA at source resolution. Each frame's alpha fades out near
its edges so cut flames show no hard quad edges; FireBall01 has no source alpha, so luminance supplies it.
Details: `LICENSE-fx.txt` in the package.

---

Атласы огня и дыма в полном разрешении для спрайтовых частиц SpectraFX. Установка:
`python3 tools/pkg/aiverse_pkg.py add fire-smoke-flipbooks --project <проект>`; файлы попадают в
`<проект>/fx/flipbooks`, в `SpriteOutput` лист называется `fx/flipbooks/<файл>`. Лицензия CC0 1.0.
