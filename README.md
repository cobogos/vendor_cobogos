# vendor_cobogos

What turns a [LineageOS](https://lineageos.org) source tree into CobogOS: the product, the resource overlays, the typeface, the boot animation, and the apps of CobogOS, already compiled. It lives at `vendor/cobogos` in the tree and changes no file of LineageOS.

The code of the apps, the design, and the documentation of the whole system are in [cobogos](https://github.com/cobogos/cobogos). How the repositories connect is in [its map](https://github.com/cobogos/cobogos/blob/main/docs/repositories.md).

## How it works

```mermaid
flowchart LR
    cobogos["cobogos<br/>repository"] -->|"tools/assemble.py"| generated["The APKs, permissions,<br/>colors, corners, typeface,<br/>boot animation"]
    generated --> common["config/common.mk<br/>what every product has"]
    hand["Defaults written here"] --> common
    common --> product["products/<br/>one file per product"]
    lineage["The LineageOS product"] --> product
    product -->|"m"| image["Image"]
```

A product here inherits one of LineageOS whole, then `config/common.mk`, which adds what makes it CobogOS. Four mechanisms do all of it:

| Mechanism | For | Where |
|---|---|---|
| A package that replaces another | Home, Clock, and Phone, in place of the upstream ones | `home/Android.bp`, `clock/Android.bp`, and `phone/Android.bp`, in `overrides` |
| An overlay applied on the phone | Colors, corners, type, defaults. The ones of a user's choice are off until Home turns them on. | `overlay/`, except `static/` |
| An overlay applied when the image is built | What no overlay on the phone may reach | `overlay/static/` |
| An option of Android set to another value | What LineageOS keeps behind an option, such as the cards of Settings | `release/` |

## Where things are

| Path | What it is | Written by |
|---|---|---|
| `AndroidProducts.mk` | The list of products | Hand |
| `products/` | One file per product | Hand |
| `config/common.mk` | What every product includes | Hand |
| `config/overlays.mk` | The list of generated overlays | `assemble.py` |
| `home/`, `clock/`, `phone/` | One app each: `Android.bp`, by hand; the APK, its commit, and its permission lists | `assemble.py`, for the apps in its `APPS`. The APK and `COMMIT` are not in Git. |
| `overlay/CobogosDefaultsOverlay/` | Type and defaults of the whole system: dark theme, three buttons, Home as multitasking | Hand |
| `overlay/CobogosPrivacyOverlay/` | Turns off the sending of usage data to the servers of LineageOS, which LineageOS has on. `assemble.py` takes the option out of the setup wizard and of Settings. | Hand |
| `overlay/framework/`, `systemui/`, `settings/`, `permissions/` | `factory/` is the look the system starts with. Each other directory is one Accent or Corner Style. | `assemble.py` |
| `overlay/static/` | Resources changed when the image is built: the Quick Controls, the look of Settings, the brand in the setup wizard, the motion between screens, the band of what arrives, the lock screen that stays after a face is recognized, and the names by which Android finds Phone | Hand, except the tokens, the icons, and `brise_title.xml` and `brise_lock_title.xml` of Settings, the motions, the pages of LineageOS without usage data, and the drawings of the wizard, by `assemble.py` |
| `brise/` | The Brise Tokens and the icons as an Android library, `BriseResources`, for the apps of Android that CobogOS changes | `res/` by `assemble.py`, the rest by hand |
| `systemui/` | The permission SystemUI has from the first start on, to show the next event on the lock screen | Hand |
| `release/` | Options of Android with a value of ours. The build finds it by its place. | Hand |
| `wallpapers/` | The wallpapers, as a package the picker of Android reads. The first of the list is the default. | The pictures and the list by `assemble.py`, the rest by hand |
| `bootanimation/` | The boot animation | Copied by `assemble.py` |
| `fonts/` | Source Sans 3, under the SIL Open Font License, and the list that gives it to every family Android's apps ask for | `assemble.py`, except `Android.bp` |
| `replaced.find-ignore` | The manifest copies it into the directory of a LineageOS module that one of ours replaces, so that the build does not read that directory | Hand |
| `tools/` | `assemble.py` and the tests; `sensors.sh`, which gives the emulator a fingerprint or a face; in `build/`, the scripts that build and start an image | Hand |

## What is changed, surface by surface

All of it is in `overlay/static/`, written by `tools/assemble.py`. The second column is the name there.

| Surface | Made by | What it does |
|---|---|---|
| Buttons of every dialog | `DIALOGS`, `dialog_buttons` | The confirming one is filled, the others are outlined, side by side and of the same width. Three layouts of Android draw them, and each is replaced. |
| Toggles | `TOGGLES`, `toggle` | The toggle of Brise in Android and in the apps listed. Apps built apart from the platform cannot follow the Corner Style, and have the one of the factory. |
| Status bar icons | `status_icons`, `STATUS_ICONS` | Each drawing of Android is replaced by the one of Brise with its meaning, in SystemUI and in SettingsLib. The battery and the clock are code, in the fork of `frameworks/base`. |
| Volume | `VOLUME_ICONS` | The icons. The slider is code, in the same fork. |
| Power menu | `power_menu.xml` and its two layouts, by hand | Its actions as Tiles |
| Keyboard | `KEYBOARD_ICONS`; `brise_keyboard.xml`, `brise_keyboard_colors.xml`, and two drawables, by hand | The look of [Brise](https://github.com/cobogos/cobogos/blob/main/docs/brise/keyboard.md), and no other to choose |
| Preview on the theme page of the setup | `theme_preview_wallpaper.jpg`, by hand, from the light copies of the wallpapers | The wallpaper of each theme |
| First-run setup | `WIZARD_TITLES`, `WIZARD_MOTIONS`, `welcome`, `picture` | The titles, the motion between pages, the mark, and the drawing of the theme page. `page.xml`, by hand, keeps the title below the back button. |
| Pages of Settings made for Google's expressive design | `brise_expressive.xml` of Settings, by hand | The image has that design off. The page of languages asks for its styles all the same, and closed Settings without them. |
| Settings that send usage data | `without_statistics` | They are cut out of the pages of LineageOS, and assembling fails if the text to cut is no longer there |
| Wallpapers | `WALLPAPERS`, `wallpaper_list` | A package with no code, `CobogosWallpapers`, which the picker of Android finds by its receiver. The default is also copied as a file, and `ro.config.wallpaper` points to it. |

## Building

First, bring everything that comes from `cobogos`. It needs a JDK 21 and an Android SDK, to compile Home.

```sh
python3 tools/assemble.py <cobogos checkout>
```

Then, at the root of the source tree:

```sh
source build/envsetup.sh
lunch lineage_sdk_cobogos_x86_64-cp2a-userdebug
m emu_img_zip
```

An image built with them started on the emulator. The [full guide](https://github.com/cobogos/cobogos/blob/main/docs/building.md) says what the machine needs, how to build one part, and how to start the image. It uses the scripts of `tools/build/`, each of which says on its first lines what it does:

| Script | For |
|---|---|
| `build.sh` | A build that stops itself before it takes all the memory or the disk |
| `slim.sh`, `blueprint-memory.patch` | Building for the emulator with 32 GB of memory |
| `hidden.sh`, `missing.sh` | What `slim.sh` leaves out that the image needs |
| `boot.sh` | Starting an image on the emulator |

## How to change something

| To change | Do |
|---|---|
| A color, a corner, or the typeface | Change it in `cobogos`, then run `assemble.py`. Never edit a generated file: it says so on its second line. |
| Which packages the image has | `config/common.mk` |
| A default of Android | `overlay/CobogosDefaultsOverlay/res/values/config.xml`. Check that the resource exists in `frameworks/base/core/res`: a name that does not exist fails the build. |
| A resource of another app, in every image | An overlay beside the others. If the app only allows some resources to be changed while running, use `overlay/static/`. |
| An option of Android (`aconfig`) | A directory in `release/aconfig/cp2a/` named after the package of the option, like the one there |
| The motion between two screens or two apps | Its duration, angle, and easing are Brise Tokens in `cobogos`. Which motions of Android take it: `SCREENS` in `tools/assemble.py`. |
| A wallpaper | The files in `brand/wallpapers/` of `cobogos`, and `WALLPAPERS` in `tools/assemble.py`. The first of the list is the first the picker shows; the default is the file `config/common.mk` copies. |
| An icon of the status bar | The drawing, in `cobogos`. Which of theirs it replaces: `STATUS_ICONS` in `tools/assemble.py`. |
| An icon of the first screen of Settings | `SETTINGS_ICONS` in `tools/assemble.py`, which gives each of theirs a Brise icon |
| A file that LineageOS already installs | Give our module the same name, and hide theirs through the manifest, as `fonts/` does. Two modules may not install one file. |

**Adding a product.** Copy a file of `products/`, inherit the LineageOS product of that target and then `config/common.mk`, and add it to `AndroidProducts.mk`. Two rules about its name: it starts with `lineage_`, because LineageOS applies its base only to those; and one for the emulator starts with `lineage_sdk_`, because only those get their image packed.

**When assembling fails with "does not declare".** Home asks for a permission that only the system gives, and `home/permissions.json` in `cobogos` does not list it. Add it there with the reason. Without it, the phone would not start.

**When an overlay does nothing.** `adb shell cmd overlay list` marks it with `---` when Android refused it. An app that declares an `<overlayable>` in its resources only takes overlays that name it: write that name as `overlayable`, beside `package`, in `brise/platform/roles.json` of `cobogos`.

**When it fails with "in the wrong list".** The permission is under `signature` and its protection level in `frameworks/base/core/res/AndroidManifest.xml` has `privileged`, or the other way round. Move it. The level can change between versions of Android.

## Tests

```sh
python3 -m unittest discover tools
```

They check the permission lists, the font families, and that each overlay has the name Home looks for, and that this page names every path.

## A fingerprint or a face in the emulator

The image for the emulator has the sensors that Android makes for tests, turned off. They are in a build for development only. With the emulator on:

```sh
tools/sensors.sh fingerprint
tools/sensors.sh face
```

It takes about 40 seconds, changes the PIN to 1234, and lasts until the emulator restarts. Then, with the screen locked and on:

| To see | Run |
|---|---|
| The finger that is known | `adb shell setprop vendor.fingerprint.virtual.enrollment_hit 1`, then `adb shell cmd fingerprint fingerdown` |
| Another finger | The same, with 7 in place of 1 |
| The face that is known, or another | `adb shell setprop vendor.face.virtual.enrollment_hit 1`, or 7, then turn the screen off and on |

## Contributing

The rules are those of [cobogos](https://github.com/cobogos/cobogos/blob/main/CONTRIBUTING.md), and so are the ones for [documentation](https://github.com/cobogos/cobogos/blob/main/docs/documentation.md) and for [reporting a security problem](https://github.com/cobogos/cobogos/blob/main/SECURITY.md).

## License

[Apache 2.0](./LICENSE), except the typeface, whose license is in [`fonts/LICENSE.md`](./fonts/LICENSE.md).
