<!--
The text of source.synthpatch.io. Edit this file; the build turns it into the page.

How it reads:
- "# " is the page headline. Each "## " starts a section, in page order. "### " is a block inside a section.
- A line that starts with a label (Anchor:, Layout:, Buttons:, Links:, Note:, Caption:, Image:, Tag:, File:, Link:, Chips:) is a setting, not text.
- Buttons: and Links: take a list of [text](url) on the lines below. The first button is the dark one.
- Layout: says how a section's "### " blocks are laid out: points, formats, stats or cards.
- A line with just --- ends a section's "### " blocks; what follows belongs to the section again.
- Everything else is plain markdown: paragraphs, **bold**, `code`, [links](url), and ``` code blocks.
-->

Title: Synth Patch Source: open file formats for synths and patches
Description: The open file formats behind Synth Patch. A synth is a panel and a list of controls. A patch is what those controls are set to and how they're cabled. Plain JSON and SVG, CC BY 4.0.
Share description: Synths and patches, written down. Open file formats in plain JSON and SVG.

Menu:
- [Formats](#formats)
- [Modules](#modules)
- [Tools](#tools)

# File formats for synths and patches.

The open file formats behind [Synth Patch](https://synthpatch.io) and every synth in its library. A synth is a panel and a list of controls. A patch is what those controls are set to and how they're cabled. Both are plain JSON and SVG.

Buttons:
- [Read the spec](https://github.com/HumanCrafted/synth-patch-source#readme)
- [Open Synth Patch](https://synthpatch.io)

Note: Version 2.0 · CC BY 4.0

Image: examples/synths/example-instruments/demo-one/assets/demo1-thumbnail-2268w.png
Image in dark mode: examples/synths/example-instruments/demo-one/assets/demo1-thumbnail-2268w-dark.png
Image description: The Demo One panel: an oscillator, a filter, a control section and a six-jack patch bay.
Caption: Demo One by Example Instruments isn't a real synth. It was drawn for these docs, and every file in its package is real output.

## A patch is just a file.

Anchor: why
Layout: points

Patch sheets get photocopied, photographed and lost. Patches kept inside an app open in that app. Instead, written down as plain files, a synth and its patches can be read by a person, a script or another app, with no account and no one's permission.

### Named like the panel

A patch stores each control by the name printed on the panel, so you can write one by hand from a patch sheet.

### Plain JSON and SVG

Open them in any editor. No SDK, no API key, nothing to install.

### Versioned

The `format` field carries the version. Every 1.0 file is valid in 2.0, and a change that breaks files gets a new number.

### Open

CC BY 4.0. Use it, adapt it and build on it, including commercially.

## Two formats.

Anchor: formats
Layout: formats

`synthjson/2` describes a synth: every one in the Synth Patch library, from the Moog Matriarch to the Make Noise 0-Coast, is a synth package. `patchjson/2` describes its functions, and how to interact with it.

Image: images/explore-synths-light.webp
Image in dark mode: images/explore-synths-dark.webp
Image description: The Explore page in Synth Patch, showing the synth library as a grid of panels.

Links:
- [Explore the synth library](https://app.synthpatch.io/explore?tab=synths)

### A synth

Tag: synthjson/2

Hardware is **drawn**: panel art, an SVG for every control state, and each control placed by its position on the panel.

A synth can also be **generated**, with rows of controls from a shared parts library and nothing but JSON, like the standard modules in Synth Patch. Either can carry an **engine** that describes how it sounds.

Links:
- [Synth package](https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/synth-package.md)
- [Controls](https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/controls.md)
- [Engine](https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/engine.md)

File: examples/synths/…/demo-one/synth.json (trimmed)

```json
{
  "format": "synthjson/2",
  "slug": "example-instruments-demo-one",
  "manufacturer": "Example Instruments",
  "model": "Demo One",
  "category": "Semi-Modular",
  "frame": "assets/demo1-frame-2268w.svg",
  "thumbnail": "assets/demo1-thumbnail-2268w.png",
  "control_config": {
    "circle_1": {
      "x": 200,
      "y": 330,
      "name": "Oscillator Range",
      "type": "rotary-switch",
      "config": {
        "size": 224,
        "positions": 4,
        "positionNames": ["32'", "16'", "8'", "4'"]
      }
    }
  }
}
```

### A patch

Tag: patchjson/2

Knobs, switches and cables, by the names on the panel. A knob is a number from 0 to 1 (−1 to 1 when its center is zero). A switch is the name of its position.

So a patch sheet for real hardware can be written by hand. Patches for one synth can be bundled into a pack.

Links:
- [Patches](https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/patches.md)

File: plugins/…/examples/matriarch-drone.json (trimmed)

```json
{
  "format": "patchjson/2",
  "synth": "moog-matriarch-692dc8",
  "name": "Matriarch Drone",
  "controls": {
    "rotarySwitches": {
      "Oscillator 2 Octave": "8'",
      "Modulation Waveform": "Smooth Random"
    },
    "knobs": {
      "Filter Cutoff": 0.35,
      "Filter Resonance 1": 0.4,
      "Delay Feedback": 0.6
    },
    "toggles": { "Output VCA Mode": "Drone" },
    "buttons": { "Delay Ping Pong": true }
  },
  "cables": [
    { "from": "Utilities 2 LFO Tri Out", "to": "Delay FB CV In" }
  ]
}
```

### A rig

Tag: patchjson/2

Several synths on a canvas, cabled together from `"instance/Jack Name"` to `"instance/Jack Name"`. Library synths, modules, or both.

A rig names its synths and stores their settings. It never carries the synths themselves.

Links:
- [Rigs](https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/rigs.md)

File: plugins/…/examples/dfam-drives-matriarch.json (trimmed)

```json
{
  "format": "patchjson/2",
  "name": "DFAM Drives Matriarch",
  "instances": [
    {
      "id": "dfam",
      "synth": "moog-dfam-53d6fb",
      "x": 0,
      "y": 0,
      "controls": { "knobs": { "Tempo": 0.5, "Cutoff": 0.55 } }
    },
    { "id": "matriarch", "synth": "moog-matriarch-692dc8", "x": 3740, "y": 0 }
  ],
  "cables": [
    { "from": "dfam/Pitch", "to": "matriarch/Oscillator 1 Pitch In" },
    { "from": "dfam/Trigger Out", "to": "matriarch/EG Filter Trigger In" },
    { "from": "dfam/VCA", "to": "matriarch/Delay 1 In" }
  ]
}
```

## Modules for building rigs.

Anchor: modules
Layout: stats

This standard also includes a set of generated modules to cable between the library synths or use on their own, plus the parts they're drawn from. Each module carries an **engine**, so a rig built from them makes sound.

### 18

Link: https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/modules.md

standard modules, each with an engine

### 43

Link: https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/parts.md

parts: knobs, jacks, switches and more

### 16

Link: https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/controls.md

control types, from knobs to code

---

Chips: Attenuverter, Clock, Code, Delay, Envelope, Filter, Glide, Keyboard, LFO, Mixer, Noise, Oscillator, Quantizer, Random, Reverb, Sequencer, Speaker, VCA

And [Demo One](https://github.com/HumanCrafted/synth-patch-source/blob/main/examples/synths/example-instruments/demo-one/README.md), the drawn example: 17 controls, an engine and three patches, built with the same components and conventions as the synths in the library.

## Tools for writing them.

Anchor: tools
Layout: cards

### Write rigs with an assistant

`synth-patch-rigs` is a skill that teaches a coding assistant to write rigs from a description, like "an acid bassline that plays itself" or "a patch sheet for my Matriarch and DFAM". Its `rig.py` checks a rig the way the app reads it.

```
/plugin marketplace add HumanCrafted/synth-patch-source
/plugin install synth-patch@synth-patch-source
```

Note: Any tool that reads Agent Skills can use the folder as it is.

Links:
- [The skill](https://github.com/HumanCrafted/synth-patch-source/blob/main/plugins/synth-patch/skills/synth-patch-rigs/SKILL.md)

### Draw a synth in Figma

This Figma template is the file Demo One was built in: the panel, a component set for each control type, and the color styles. Duplicate it to see how a drawn synth goes together, or to draw your own.

Drew a synth you'd like in the Synth Patch library? Email [hello@synthpatch.io](mailto:hello@synthpatch.io).

Image: docs/images/figma-template-demo-one.png
Image description: The Demo One section of the Figma template.

Links:
- [Figma Community](https://www.figma.com/community/file/1696621078668432467)
- [Template notes](https://github.com/HumanCrafted/synth-patch-source/blob/main/docs/figma-template.md)

## Open, and staying that way.

Anchor: open

The docs, specs, examples, modules and parts are [CC BY 4.0](https://github.com/HumanCrafted/synth-patch-source/blob/main/LICENSE): credit Synth Patch by Human Crafted LLC. The code is [MIT](https://github.com/HumanCrafted/synth-patch-source/blob/main/LICENSE-CODE). Neither covers the Synth Patch name or logo.

Synth Patch Source is a signer of [interoperable.md](https://interoperable.md/signers/): open formats you own, readable without anyone's permission.

Buttons:
- [View on GitHub](https://github.com/HumanCrafted/synth-patch-source)
- [Changelog](https://github.com/HumanCrafted/synth-patch-source/blob/main/CHANGELOG.md)
