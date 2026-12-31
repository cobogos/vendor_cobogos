# SPDX-FileCopyrightText: The CobogOS contributors
# SPDX-License-Identifier: Apache-2.0
import pathlib
import sys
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

    def test_a_permission_left_undeclared_is_found(self):
        self.assertEqual(assemble.undeclared(HOME, ["P", "X", "INTERNET"], ["P", "S", "X"]), ["X"])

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

    def test_the_factory_look_is_always_on(self):
        manifest = xml.fromstring(assemble.overlay("settings", "com.android.settings")["AndroidManifest.xml"].encode())
        self.assertEqual(manifest.get("package"), "org.cobogos.overlay.settings")
        self.assertEqual(manifest[0].get("{http://schemas.android.com/apk/res/android}isStatic"), "true")


if __name__ == "__main__":
    unittest.main()
