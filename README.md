# vendor_cobogos

What turns a LineageOS tree into CobogOS: the product, the resource overlays, the fonts, and Home, already compiled. It lives at `vendor/cobogos` in the tree.

## Assembling

```sh
python3 tools/assemble.py <cobogos checkout>
```

It builds Home with the build of the [cobogos](https://github.com/cobogos/cobogos) repository and writes here everything that comes from there: the APK, the permission allowlists, the colors, the shapes, and the fonts. Generated files say so on their second line and are never edited.

Then, in the LineageOS tree:

```sh
source build/envsetup.sh
lunch lineage_sdk_cobogos_x86_64-cp2a-userdebug
m emu_img_zip
```

## Contents

| Path | What it is |
|---|---|
| `products/` | One file per product |
| `config/common.mk` | What every product includes |
| `home/` | Home, which replaces the upstream launcher, and its permissions |
| `overlay/CobogosDefaultsOverlay/` | Type and defaults of the whole system, written by hand |
| `overlay/framework/`, `systemui/`, `settings/`, `permissions/` | Generated. `factory/` is the look the system starts with, and the others are one overlay per other Accent and Corner Style, turned on by Home |
| `overlay/static/` | Resources changed when the image is built |
| `bootanimation/` | The boot animation, rendered in the cobogos repository |
| `fonts/` | Source Sans 3, under the SIL Open Font License |
| `replaced.find-ignore` | Copied by the manifest into the directory of a LineageOS module that one of ours replaces, so that the build does not read it |

## Tests

```sh
python3 -m unittest discover tools
```
