<!-- sha256: b2d6a503460a6d2e7c26fe480e8fd33c469d533c885245d42cb0a74bf7a05c1f -->
# Generated executable contract

Do not edit. Run `python3 scripts/skill_contract.py`.

```json
{
  "arguments": [
    {
      "choices": [
        "tuck-box",
        "miura-ori",
        "hex-petal",
        "diamond-box",
        "zero-glue-tray",
        "gable-box",
        "pillow-box",
        "crash-lock-box",
        "fefco-0201",
        "fefco-0427",
        "sleeve-tray",
        "food-box",
        "euro-shopping-bag",
        "rigid-2piece-box",
        "origami-envelope",
        "tuck-123-bottom",
        "deer-base"
      ],
      "default": "tuck-box",
      "flags": [
        "--type"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--width"
      ],
      "type": "float"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--depth"
      ],
      "type": "float"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--height"
      ],
      "type": "float"
    },
    {
      "choices": null,
      "default": 40.0,
      "flags": [
        "--radius"
      ],
      "type": "float"
    },
    {
      "choices": null,
      "default": 0.5,
      "flags": [
        "--thickness"
      ],
      "type": "float"
    },
    {
      "choices": [
        "heuristic_045t",
        "neutral_axis_arc"
      ],
      "default": "heuristic_045t",
      "flags": [
        "--allowance-mode"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--substrate"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": false,
      "flags": [
        "--studio-obj"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": "./output",
      "flags": [
        "--output-dir"
      ],
      "type": "str"
    },
    {
      "choices": [
        "presentation",
        "printer"
      ],
      "default": "presentation",
      "flags": [
        "--profile"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": 3.0,
      "flags": [
        "--bleed-mm"
      ],
      "type": "float"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--spot-cut"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--spot-crease"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--spot-perforation"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--spot-bleed"
      ],
      "type": "str"
    },
    {
      "choices": null,
      "default": null,
      "flags": [
        "--spot-glue"
      ],
      "type": "str"
    }
  ],
  "bleed_mm": 3.0,
  "limits": [
    "Sampled source-derived continuity is not continuous-time or physical fit proof.",
    "Printer PDF: five spots, 1 pt; DXF: mm/y-up. Recipient import unverified.",
    "Allowance heuristic_045t (0.45*t at 90 deg) default preserved; neutral_axis_arc (+57.1% at t=0.5) opt-in via --allowance-mode."
  ],
  "output_names": {
    "presentation": [
      "{name}.svg",
      "{name}.dxf",
      "{name}_viewer.html"
    ],
    "printer": [
      "{name}_printer.pdf",
      "{name}_printer.dxf"
    ]
  },
  "parameters": {
    "crash-lock-box": {
      "depth": 60.0,
      "height": 100.0,
      "thickness": 0.5,
      "width": 80.0
    },
    "deer-base": {
      "width": 200.0
    },
    "diamond-box": {
      "height": 80.0,
      "thickness": 0.5,
      "width": 50.0
    },
    "euro-shopping-bag": {
      "depth": 100.0,
      "height": 280.0,
      "thickness": 0.5,
      "width": 220.0
    },
    "fefco-0201": {
      "depth": 150.0,
      "height": 120.0,
      "thickness": 0.5,
      "width": 200.0
    },
    "fefco-0427": {
      "depth": 150.0,
      "height": 60.0,
      "thickness": 0.5,
      "width": 200.0
    },
    "food-box": {
      "depth": 120.0,
      "height": 70.0,
      "thickness": 0.5,
      "width": 160.0
    },
    "gable-box": {
      "depth": 110.0,
      "height": 110.0,
      "thickness": 0.5,
      "width": 160.0
    },
    "hex-petal": {
      "height": 55.0,
      "radius": 40.0,
      "thickness": 0.5
    },
    "miura-ori": {},
    "origami-envelope": {
      "height": 75.0,
      "thickness": 0.5,
      "width": 110.0
    },
    "pillow-box": {
      "depth": 40.0,
      "height": 110.0,
      "thickness": 0.5,
      "width": 90.0
    },
    "rigid-2piece-box": {
      "depth": 80.0,
      "height": 50.0,
      "thickness": 0.5,
      "width": 100.0
    },
    "sleeve-tray": {
      "depth": 80.0,
      "height": 35.0,
      "thickness": 0.5,
      "width": 120.0
    },
    "tuck-123-bottom": {
      "depth": 60.0,
      "height": 110.0,
      "thickness": 0.5,
      "width": 80.0
    },
    "tuck-box": {
      "depth": 50.0,
      "height": 120.0,
      "thickness": 0.5,
      "width": 80.0
    },
    "zero-glue-tray": {
      "depth": 70.0,
      "height": 30.0,
      "thickness": 0.5,
      "width": 100.0
    }
  },
  "profiles": [
    "presentation",
    "printer"
  ],
  "schema_version": 1,
  "source_hash": "fae8c4139f27d3947210b48ff4089332995dd04b83e84070e06b77bfaae04dac",
  "spots": {
    "bleed": "Bleed",
    "crease": "CreaseLine",
    "cut": "CutContour",
    "glue": "GlueArea",
    "perforation": "Perforation"
  },
  "workflow_profile_limits": {
    "deer-base": [
      "presentation"
    ],
    "miura-ori": [
      "presentation"
    ]
  }
}
```
