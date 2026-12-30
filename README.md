# Russian language pack for Arcanum Renaissance

The pack translates the interface and the Arcanum campaign, including the tutorial and Woodland House. Voices stay in English; Russian subtitles cover the cinematics and ending slides.

## Install

1. Use the English edition with UAP 2.0.2 and Hotfixes 1.2.0 installed through Renaissance.
2. Open **Game language → Manage languages… → Refresh**. Choose **Русский · Download & select** in **Game language**. The launcher sets UTF-8 automatically.
3. For offline installation, download the ZIP matching your launcher catalogue from [Releases](../../releases). Place it in `modern-ui/language-packs/`, open **Manage languages…** and choose **Import**. On Renaissance 2.6.0 use **Languages**.

With Renaissance 2.6.0 and 2.6.1, use the Modern UI for Cyrillic. If text becomes unreadable after F9, press F9 again.

## Build version 1.0.11

The launcher allows this pack on Renaissance **2.7.4–2.9.9** (inclusive). Earlier testing covered **2.6.0 and 2.6.1**. For the **2.6.3** candidate, Adraenor reported a local build covering all 1,187 exported interface keys, and the project architect reviewed the added strings. No in-game testing is claimed for 1.0.4.

For 1.0.5, the independent source review confirmed that all 48 added interface keys from [#11](../../pull/11) are present in the 1,235-key export of [engine commit `281f3b4c`](https://github.com/adraenor/arcanum-modern/commit/281f3b4c524659d568e9fcc7621db0e8c6e62080). Adraenor reported checking all 48 lookups and keyboard settings at 100% and 150% text size on macOS before the version bump. This is not independent in-game acceptance of 1.0.5.

For 1.0.6, [#14](../../pull/14) adds 47 genuinely new HD-files window labels, and [#18](../../pull/18) applies 106 independently reviewed dialogue and message display-field corrections across 17 files. The source build was checked against the exact published 1.0.5 pack; the corrected fields preserve record IDs and scripts, and other translations and original notices are unchanged. This is AI-assisted proofreading, not a claim of full native-speaker or campaign acceptance.

For 1.0.7, [#22](../../pull/22) and [#23](../../pull/23) add the HD media and party key labels, [#24](../../pull/24) the current map conversion, and [#26](../../pull/26) party switching and the controller prompts. Six more labels cover the renamed map preparation and button size settings, and the tutorial hint about them no longer names the setting. Older keys stay for older game versions. The pack covers all 1,248 interface keys exported from the engine at this point. This was checked by key comparison, not in the game.

For 1.0.8, [#29](../../pull/29) by xojltoh adds Russian subtitles for the cinematics and ending slides (52 files, 263 cues), [#31](../../pull/31) the shorter combat buttons, [#32](../../pull/32) the item menu, equipment requirements and gamepad tutorial, and [#21](../../pull/21) the skill rank labels. The pack covers all 1,265 interface keys exported from the engine on 2026-12-29. It needs Renaissance 2.7.4 or later, because older launchers reject packs with subtitles; they keep offering 1.0.7.

For 1.0.9, [#34](../../pull/34) adds the two messages shown when the HD download service is overloaded. The pack covers all 1,320 interface keys exported from the engine on 2026-12-30. This was checked by key comparison.

For 1.0.10, the texts of the second page of Options > Graphics are added, from [#28](../../pull/28). Its other rows belong to test builds; released versions ignore them. The pack covers all 1,322 interface keys exported from the engine on 2026-12-30, after that page was added. This was checked by key comparison.

For 1.0.11, the second page of Options > Graphics gets the names "HD textures" and "HD world", from the rest of [#28](../../pull/28). No released engine uses them yet. All interface keys exported from the engine on 2026-12-30 are still covered. This was checked by key comparison.

Use Python 3.10 or later, the original [1.0.1 ZIP](../../releases/download/v1.0.1/arcanum-ru-1.0.1.zip) and a checkout of [Arcanum Renaissance](https://github.com/adraenor/arcanum-modern).

```sh
python3 build.py arcanum-ru-1.0.1.zip ../arcanum-modern
```

The script checks the original ZIP against its pinned SHA-256, applies `translations/` in a temporary directory and runs the official pack builder. It preserves the original notices. The proofreading layer updates only the dialogue and message display fields listed in `translations/proofread.json`, with exact before/after file hashes and exact before-field hashes; it fails rather than silently overwrite changed input. Existing interface rows and HD-files additions are unchanged.

Subtitles are UTF-8 SubRip files in `translations/module/movies/` and `translations/module/sound/speech/slide/`, named after the media they caption.

Run `python3 -B test_proofread.py` for the replacement checks. After exact review and acceptance, publish `dist/arcanum-ru-1.0.11.zip` and `dist/SHA256SUMS.txt` as a new immutable 1.0.11 release, then update the Renaissance catalogue separately. **Do not replace a published ZIP or its checksum.**

## Credits

Translation base: Double G / Gentle_Giant and eml78 (Grand Fix 1.3); Thorn (Mini Fix GG2). See the ZIP credits for source links and component notices. Arcanum Renaissance contributors adapted the text and checked it against the English original, with AI-assisted review. This is not a claim of full native-speaker proofreading.
