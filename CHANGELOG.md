# Changelog

## Unreleased

- **Docs:** synths that run their maker's firmware in the app. docs/engine.md says what that is (it replaces the note that maker engines are only reserved), and docs/rigs.md has a Firmware synths section: heard directly, audio jacks only, played from pads and the computer keys, pads saved as marks and never as held, and where `state` comes from. No format changes.
- **Rig-writing skill 1.5.0:** library synths that make sound. `rig.py` reads the app's firmware indexes (and keeps what it needs of them in the library snapshot), so `synths` marks the synths that make sound, `controls <slug>` lists a synth's computer keys, audio jacks, firmware start values and state with its ranges, and `check` reads `state` by name and range, counts these synths as heard, and says how each is heard and played. It no longer calls every library synth silent. Nothing in the skill names a maker or a model: a synth added to the app's index is picked up the next time the snapshot is built. New example: String Through FX.
- **Rigs:** `state`, one more group in an instance's `controls`, for settings a synth keeps that no panel control shows (an octave shift, a scale), by the synth's own names (docs/rigs.md). The app saves it as the pads change it and puts it back when audio starts.
- **Rigs:** a `state` value can also be a number from 0 to 1, for what a knob was set to while a pad was held (docs/rigs.md).
- **Rig-writing skill 1.4.2:** `rig.py check` accepts those numbers in a `state` group.
- **Rig-writing skill 1.4.1:** `rig.py check` reads a `state` group in a rig's instance: it checks the shape (whole numbers or names) and leaves the names to the app, which has each synth's own.
- **Rig-writing skill 1.4.0:** `rig.py check` stamps `about.library` into a rig or one-synth patch that passes: the version of the app's synth library it checked names against, from the app's `/api/synths/library-version`, or from the snapshot when the app can't be reached. The app compares it on paste and says when the skill's copy of the library is older. `--no-stamp` skips it. `build_reference.py` writes the version into the snapshot as `library`.
- **Patches and rigs:** `about.library`, written by the rigs skill and compared by the app on paste (docs/patches.md, docs/rigs.md). Readers otherwise ignore `about`.
- **Rig-writing skill 1.3.2:** the library snapshot is refreshed: 43 synths, adding four from Bastl (Kastle 2 Alchemist, FX Wizard and Wave Bard, and Softpop SP2), and the Kastle ARP's 16 output jacks are outputs, as the app now has them. `explain` no longer says a rig of library synths is heard or played; it says nothing is heard, since they're silent.
- **Rig-writing skill 1.3.1:** when the app can't be reached, the skill uses the library snapshot without mentioning it; it speaks up only for a synth that's in neither.
- **Rig-writing skill 1.3.0:** one library synth and no modules is written as a one-synth patch (`synth`, `controls`, cables by jack name), which pastes on the synth's own patch page and in Rigs; `check` warns when such a request is written as a rig. New example: Matriarch Drone. Hand-over steps say Rigs, not the Play canvas.
- **Patches:** a rig of exactly one instance, pasted as a patch, reads as that synth's patch (docs/patches.md).
- **Rig-writing skill 1.2.0:** a snapshot of the app's library synths (`references/library/app-synths.json`: names, types, value settings and panel sizes, no coordinates or artwork), written by `build_reference.py` from the public API. `rig.py` falls back to it when the app can't be reached, as in sandboxes that only allow listed hosts, and notes that it did. `scripts/package_skill.py` refreshes it before zipping and stops if the app can't be reached (unless `--offline`).
- **Rig-writing skill 1.1.0:** rigs with the app's library synths (Matriarch, DFAM, …). `rig.py` fetches their exact control and jack names from the app's public API, checks them like a module's, and has a `synths` command to list them. A rig of only library synths is a patch diagram, since they're silent. New modules built from parts with no `extends`, which `check-synth` checks (dead jacks, non-part graphics, panel size) and `layout` sizes the way the app draws them. Two new examples: a Dual VCA module with a rig that uses it, and a DFAM and Matriarch patch sheet.
- **Rig-writing skill:** [`synth-patch-rigs`](plugins/synth-patch/skills/synth-patch-rigs/SKILL.md), installable as the `synth-patch` plugin from this repo's marketplace. Writes rigs and module variants from a description, with the module names and docs copied from this repo by `scripts/build_reference.py`, four worked examples, and `scripts/rig.py` to check, explain and lay out rigs. No format changes.

## 2.0.0 (2026-10-28)

`synthjson/2` and `patchjson/2`. Every `synthjson/1` and `patchjson/1` file is still valid.

### Synth packages (`synthjson/2`)

- **Generated synths:** a package without panel art. `panel` lists the controls in sections and rows, and the app lays them out at 288 dpi, the same scale as drawn synths.
- **Parts:** a graphic can name a part from the parts library, `"parts:<name>"` or `"parts:<name>:<variant>"`, instead of shipping its own SVGs.
- **Variants:** a package that `extends` a generated synth and lists only what differs.
- **Engines:** an optional `engine` section says how a synth sounds, from signal blocks bound to its controls and jacks. `"kind": "module"` (a manufacturer's own engine) is reserved.
- **Controls:** two new types, `code` and `graphic`. Any control can set a `default`. Knobs can be stepped (`steps`), switches and stepped knobs can print short labels (`printedLabels`), and keys and buttons can play a `note`.
- Control keys can be any stable ID; drawn synths keep `circle_N`.

### Patches (`patchjson/2`)

- **Rigs:** several synths on a canvas (`instances`) with cables between them (`"instance/Jack Name"`). A one-synth patch reads as a rig of one.
- **The synth slug rule:** `synth` is a synth's exact slug or its plain slug without the app's id suffix, everywhere (patches, packs, rig instances).
- New `code` control group; an `about` field for what the app adds when it copies a patch.
- Reading is exact: names must match and values must fit, and anything else is listed as a problem. The older shapes the app wrote still read. Packs drop `synthesizer`.

### Library and examples

- The 18 standard modules, in `modules/`, and the parts library (43 parts), in `parts/`.
- Demo One has an engine.
- Two example rigs.
- Docs: [Engine](docs/engine.md), [Rigs](docs/rigs.md), [Standard modules](docs/modules.md), [Parts](docs/parts.md) and the [Figma template](docs/figma-template.md).

## 1.0.0 (2026-10-19)

`synthjson/1` and `patchjson/1`: drawn synth packages, 14 control types, one-synth patches and packs, and the Demo One example.
