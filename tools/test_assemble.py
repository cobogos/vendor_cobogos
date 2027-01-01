# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
import io
import os
import pathlib
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as xml

sys.path.insert(0, str(pathlib.Path(__file__).parent))
import assemble  # noqa: E402

HOME = {"package": "org.example", "privileged": {"P": "why"}, "signature": {"S": "why"}, "granted": {"G": "why"}}


class Assemble(unittest.TestCase):
    def test_each_kind_of_permission_goes_to_its_own_list(self):
        tree = xml.fromstring(assemble.allowlist(HOME).encode())
        self.assertEqual({group.tag: [p.get("name") for p in group] for group in tree}, {"privapp-permissions": ["P"], "signature-permissions": ["S"]})
        grants = xml.fromstring(assemble.default_grants(HOME).encode())
        self.assertEqual([p.get("name") for p in grants.iter("permission")], ["G"])

    def test_an_app_that_asks_for_nothing_of_the_system_has_no_allowlist(self):
        self.assertEqual(set(assemble.permission_files("home", HOME)), {"home/default-permissions.xml", "home/privapp-permissions.xml"})
        self.assertEqual(set(assemble.permission_files("clock", {"package": "c", "granted": {"G": "why"}})), {"clock/default-permissions.xml"})

    def test_every_app_is_in_the_image_and_takes_the_place_of_one(self):
        packages = (assemble.HERE / "config/common.mk").read_text(encoding="utf-8")
        for app in assemble.APPS:
            module = (assemble.HERE / app / "Android.bp").read_text(encoding="utf-8")
            self.assertIn(f'name: "Cobogos{app.capitalize()}"', module)
            self.assertIn("overrides:", module)
            self.assertIn(f"    Cobogos{app.capitalize()} ", packages)

    def test_a_permission_left_undeclared_is_found(self):
        self.assertEqual(assemble.undeclared(HOME, ["P", "X", "INTERNET"], ["P", "S", "X"]), ["X"])

    def test_a_permission_for_an_older_android_is_not_one_of_the_image(self):
        manifest = io.StringIO('<manifest xmlns:android="http://schemas.android.com/apk/res/android">'
                               '<uses-permission android:name="A" /><uses-permission android:name="B" android:maxSdkVersion="32" /></manifest>')
        self.assertEqual(assemble.requested(manifest), ["A"])

    def test_a_class_android_looks_for_by_name_is_in_the_app(self):
        manifest = '<activity android:name=".Main" /><service android:name="org.a.call.Calls" />'
        self.assertEqual(assemble.nowhere("org.a", manifest, ["<string>org.a.Main</string><string>org.a.call.Calls</string><string>org.a</string>"]), [])
        self.assertEqual(assemble.nowhere("org.a", manifest, ["<string>org.a.Dialer</string>", "<string>org.b.Other</string>"]), ["org.a.Dialer"])

    def test_a_permission_in_the_wrong_list_is_found(self):
        levels = {"P": ["signature", "privileged"], "S": ["signature", "recents"]}
        self.assertEqual(assemble.misfiled(HOME, levels), [])
        self.assertEqual(assemble.misfiled({**HOME, "privileged": {"S": "why"}, "signature": {"P": "why"}}, levels), ["P", "S"])

    def test_no_font_family_is_named_twice_and_every_one_is_brise(self):
        families = list(xml.fromstring(assemble.fonts().encode()))
        names = [family.get("name") for family in families]
        self.assertEqual(len(names), len(set(names)))
        self.assertTrue(all(font.text.startswith("SourceSans3-") for family in families for font in family))

    def test_the_package_of_an_overlay_is_the_one_home_turns_on(self):
        files = assemble.overlay("systemui", "com.android.systemui", "corner_soft")
        manifest = xml.fromstring(files["AndroidManifest.xml"].encode())
        self.assertEqual(manifest.get("package"), "org.cobogos.overlay.systemui.corner_soft")
        self.assertIsNone(manifest[0].get("{http://schemas.android.com/apk/res/android}isStatic"))
        self.assertIn('name: "CobogosOverlaySystemuiCornerSoft"', files["Android.bp"])

    def test_an_overlay_names_the_group_of_resources_its_app_opens(self):
        name = "{http://schemas.android.com/apk/res/android}targetName"
        for choice in ("", "corner_soft"):
            manifest = xml.fromstring(assemble.overlay("permissions", "com.example", choice, "Styles")["AndroidManifest.xml"].encode())
            self.assertEqual(manifest[0].get(name), "Styles")
        self.assertIsNone(xml.fromstring(assemble.overlay("settings", "com.example")["AndroidManifest.xml"].encode())[0].get(name))

    def test_the_title_of_settings_is_in_lower_case_in_every_language(self):
        with tempfile.TemporaryDirectory() as folder:
            for language, name in {"values": "Settings", "values-pt-rBR": '"Configurações"', "values-xx": None}.items():
                path = pathlib.Path(folder, "res", language, "strings.xml")
                path.parent.mkdir(parents=True)
                path.write_text(f'<resources><string name="settings_label" msgid="1">{name}</string></resources>' if name else "<resources/>")
            files = assemble.titles(pathlib.Path(folder), ["settings_label"], {"settings_label": "brise_settings_title"})
        found = {name: xml.fromstring(content.encode())[0].text for name, content in files.items()}
        self.assertEqual(found, {"values/brise_title.xml": "settings", "values-pt-rBR/brise_title.xml": "configurações"})

    def test_a_title_keeps_what_is_written_in_capitals(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "res/values/strings.xml")
            path.parent.mkdir(parents=True)
            path.write_text('<resources><string name="sim">SIM card Missing</string><string name="other">Other</string></resources>')
            files = assemble.titles(pathlib.Path(folder), ["sim"])
        self.assertEqual([item.text for item in xml.fromstring(files["values/brise_title.xml"].encode())], ["SIM card missing"])

    def test_a_title_keeps_capitals_joined_to_another_word(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "res/values-de/strings.xml")
            path.parent.mkdir(parents=True)
            path.write_text('<resources><string name="pin">PIN-Code Festlegen, %1$s</string></resources>')
            files = assemble.titles(pathlib.Path(folder), ["pin"], file="brise_lock_title.xml")
        self.assertEqual([item.text for item in xml.fromstring(files["values-de/brise_lock_title.xml"].encode())], ["PIN-code festlegen, %1$s"])

    def test_a_screen_arrives_as_the_other_leaves(self):
        name = "{http://schemas.android.com/apk/res/android}"
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "res/values/brise_tokens.xml")
            path.parent.mkdir(parents=True)
            path.write_text('<resources><integer name="brise_motion_duration_turnstile">320</integer><item name="brise_motion_turnstile_angle">60</item></resources>')
            arriving, leaving = [xml.fromstring(assemble.turnstile(pathlib.Path(folder), arrives).encode())[0] for arrives in (True, False)]
        self.assertEqual([arriving.get(f"{name}{end}XScale") for end in ("from", "to")], ["0.500", "1"])
        self.assertEqual([leaving.get(f"{name}{end}XScale") for end in ("from", "to")], ["1", "0.500"])
        self.assertEqual(arriving.get(f"{name}duration"), "320")

    def test_an_icon_of_settings_takes_the_color_of_its_text(self):
        drawing = '<vector xmlns:android="http://schemas.android.com/apk/res/android"\n    android:viewportHeight="24">\n</vector>'
        tint = xml.fromstring(assemble.in_text_color(drawing)).get("{http://schemas.android.com/apk/res/android}tint")
        self.assertEqual(tint, "?android:attr/textColorPrimary")

    def test_every_level_of_a_signal_has_an_icon_and_the_strongest_is_whole(self):
        icons = assemble.status_icons()
        library = "frameworks/base/packages/SettingsLib/res/drawable"
        self.assertEqual([icons[f"{library}/ic_mobile_{level}_5_bar"][0] for level in range(6)],
                         ["signal0", "signal1", "signal2", "signal3", "signal4", "signal4"])
        self.assertEqual(icons[f"{library}/ic_wifi_3"], ("wifi3", 16))
        self.assertEqual(icons["frameworks/base/core/res/res/drawable/ic_wifi_signal_4"], ("wifi3", 24))

    def test_nothing_asks_to_send_usage_data(self):
        pages = {
            "LineageParts/res/xml/trust_preferences.xml": '<a><keep />\n<lineageos.preference.LineagePartsPreference\n android:key="lineagestats" /></a>',
            "LineageParts/res/xml/parts_catalog.xml": '<a><part android:key="keep" />\n<part android:key="lineagestats"\n android:title="x" /></a>',
        }
        script = ('<a><WizardAction\n id="before" >\n<result wizard:action="lineage_settings" />\n</WizardAction>'
                  '<WizardAction\n id="lineage_settings"\n>\n<result wizard:action="after" />\n</WizardAction><WizardAction id="after" /></a>')
        pages |= {f"SetupWizard/app/src/main/res/raw/{name}": script for name in ("lineage_wizard_script.xml", "wizard_script.xml")}
        with tempfile.TemporaryDirectory() as folder:
            for name, content in pages.items():
                path = pathlib.Path(folder, "packages/apps", name)
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text('<?xml version="1.0"?>\n' + content)
            files = assemble.without_statistics(pathlib.Path(folder))
            path.write_text("<a/>")
            with self.assertRaises(ValueError):
                assemble.without_statistics(pathlib.Path(folder))
        self.assertEqual(len(files), 4)
        for name, content in files.items():
            self.assertNotIn("lineagestats", content)
            self.assertNotIn("lineage_settings", content)
            self.assertIn('wizard:action="after"' if "wizard" in name else "keep", content)

    def test_the_confirming_action_of_every_dialog_is_the_filled_one(self):
        name = "{http://schemas.android.com/apk/res/android}"
        values = ["space_2", "space_3", "space_5", "size_touch_target", "border_width", "motion_duration_tilt", "motion_press_scale_control"]
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "res/values/brise_tokens.xml")
            path.parent.mkdir(parents=True)
            path.write_text("<resources>" + "".join(f'<item name="brise_{value}">1</item>' for value in values) + "</resources>")
            for dialog in assemble.DIALOGS.values():
                files = assemble.dialog_buttons(pathlib.Path(folder), *dialog)
                trees = {file: xml.fromstring(content.encode()) for file, content in files.items()}
                looks = {b.get(f"{name}id")[-1]: b.get(f"{name}background").split("_")[-1] for b in trees[f"layout/{dialog[0]}.xml"].iter("Button")}
                self.assertEqual(looks, {"1": "filled", "2": "outlined", "3": "outlined"})

    def test_a_toggle_in_the_accent_is_one_that_is_on(self):
        name = "{http://schemas.android.com/apk/res/android}"
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder, "res/values/brise_tokens.xml")
            path.parent.mkdir(parents=True)
            path.write_text("<resources>" + "".join(f'<item name="brise_{value}">1dp</item>' for value in ("size_toggle_track_width", "size_toggle_track_height", "size_toggle_thumb", "space_1", "radius_control", "radius_inner")) + "</resources>")
            files = {file: xml.fromstring(content.encode()) for file, content in assemble.toggle(pathlib.Path(folder)).items()}
            apart = "".join(assemble.toggle(pathlib.Path(folder), with_platform=False).values())
        # The number of a private resource changes between versions of Android.
        self.assertNotIn("@*android", apart)
        for file in ("color/mtrl_switch_track_tint.xml", "color-v36/settingslib_expressive_color_switch_track.xml"):
            for item in files[file]:
                self.assertEqual("primary_container" in item.get(f"{name}color"), item.get(f"{name}state_checked") == "true")

    def test_an_app_is_given_every_part_of_brise_it_names(self):
        static = assemble.HERE / "overlay/static"
        named, given = {}, {}
        for path in static.rglob("*.xml"):
            app, kind = path.parent.parent.relative_to(static), path.parent.name.split("-")[0]
            # SystemUI has all of Brise, from the fork.
            if "SystemUI" in app.parts:
                continue
            text = path.read_text(encoding="utf-8")
            named.setdefault(app, set()).update(re.findall(r"[\">]@(\w+)/(brise_\w+)", text))
            given.setdefault(app, set()).add((kind, path.stem))
            if kind == "values":
                given[app] |= {(item.get("type", item.tag), item.get("name")) for item in xml.fromstring(text.encode()) if item.get("name")}
        self.assertEqual({str(app): missing for app, names in named.items() if (missing := names - given[app])}, {})

    def test_settings_has_the_styles_its_pages_ask_for_with_the_expressive_design_off(self):
        # Without them the page of languages closed Settings.
        path = assemble.HERE / "overlay/static/packages/apps/Settings/res/values/brise_expressive.xml"
        theme = xml.parse(path).getroot().find("style[@name='SettingsPreferenceTheme']")
        named = {item.get("name") for item in theme}
        parts = ("IconFrame", "Icon", "TextFrame", "TextFrameTitle", "TextFrameSummary")
        self.assertLessEqual({f"expressivePreference{part}Style" for part in parts}, named)
        self.assertLessEqual({"cardPreferenceStyle", "slicePreferenceStyle", "seekBarPreferenceStyle", "preferenceFragmentCompatStyle"}, named)

    def test_a_row_of_settings_keeps_its_margin(self):
        # The list reads the margin from the background, and the rows of the Internet page of setup touched the edges.
        folder = assemble.HERE / "overlay/static/packages/apps/Settings/res/drawable-v36"
        rows = sorted(folder.glob("settingslib_round_background*.xml"))
        self.assertEqual(len(rows), 4)
        for row in rows:
            for side in ("Start", "End"):
                self.assertEqual(xml.parse(row).getroot().get("{http://schemas.android.com/apk/res/android}padding" + side), "@dimen/brise_space_6", row.name)

    def test_the_pages_of_setup_fill_a_button_with_the_accent_and_ask_for_no_typeface_of_google(self):
        # The library ignores the color a page gives to a button, and "Next" was pale and in another typeface.
        root = xml.fromstring(assemble.material(assemble.HERE / "brise").encode())
        styles = {style.get("name"): {item.get("name"): item.text for item in style} for style in root.iter("style")}
        # The outlined button of the library comes from the text button, and was still a pill.
        for button in ("Widget.Material3.Button", "Widget.Material3.Button.TextButton"):
            self.assertEqual("@*android:dimen/config_buttonCornerRadius", styles[button]["cornerRadius"])
        button = {item.get("name"): item.text for item in root.find("style[@name='ThemeOverlay.Material3.Button']")}
        self.assertEqual(button["colorContainer"], "@*android:color/system_primary_container_dark")
        self.assertEqual(button["colorOnContainer"], "@*android:color/system_on_primary_container_dark")
        self.assertEqual({item.text for item in root.iter("string")}, {"source-sans-3"})
        # The library looks for this one by its name, and without it draws Next and Skip in the typeface of Android.
        self.assertIsNotNone(root.find("string[@name='setup_compat_footer_button_font_family']"))

    def test_the_picture_of_the_theme_page_lets_the_wallpaper_show(self):
        name = "overlay/static/packages/apps/SetupWizard/app/src/main/res/drawable/theme_preview_qs.xml"
        drawing = xml.parse(assemble.HERE / name).getroot()
        tiles = [path for path in drawing.findall("path")]
        self.assertEqual(len(tiles), len(assemble.PICTURE), "nothing but the Tiles is drawn on it")

    def test_a_file_that_says_the_same_is_not_written_again(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            same, other, old = root / "a/same", root / "a/other", root / "a/old"
            for path in (same, other, old):
                assemble.keep(path, b"one")
                os.utime(path, (1, 1))
            assemble.keep(same, b"one")
            assemble.keep(other, b"two")
            self.assertEqual((same.stat().st_mtime, other.read_bytes()), (1, b"two"))
            self.assertNotEqual(other.stat().st_mtime, 1)
            assemble.leave_only(root, {same, other})
            self.assertEqual({path for path in root.rglob("*") if path.is_file()}, {same, other})

    def test_the_navigation_is_drawn_on_the_screen(self):
        # Buttons are the default, and without this the emulator drew none.
        path = assemble.HERE / "overlay/static/frameworks/base/core/res/res/values/navigation.xml"
        self.assertEqual(xml.parse(path).getroot().find("bool[@name='config_showNavigationBar']").text, "true")

    def test_the_home_button_is_the_mark_and_takes_the_color_of_the_bar(self):
        for name, drawing in assemble.NAVIGATION.items():
            self.assertIn("?attr/singleToneColor", assemble.navigation(*drawing, mirrored=False), name)
        self.assertEqual(assemble.NAVIGATION["ic_sysbar_home"], assemble.NAVIGATION["ic_sysbar_home_quick_step"])
        self.assertIn("M0,0h96v44H0z", assemble.NAVIGATION["ic_sysbar_home"][1])

    def test_the_factory_look_is_always_on(self):
        manifest = xml.fromstring(assemble.overlay("settings", "com.android.settings")["AndroidManifest.xml"].encode())
        self.assertEqual(manifest.get("package"), "org.cobogos.overlay.settings")
        self.assertEqual(manifest[0].get("{http://schemas.android.com/apk/res/android}isStatic"), "true")


if __name__ == "__main__":
    unittest.main()
