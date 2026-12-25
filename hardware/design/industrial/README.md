# Industrial design

The outer form of GEMs-v0, first study, 2026-12-25 (plan [ID-2](../../../plan/PLAN.md#id--industrial-and-expressive-design)). **The parts set the size, and the [concept](../concept/README.md) sets the lines** (Plone, 2026-12-25): where a bought part is wider than the concept, the form goes out round it, and no part is moved to suit a picture.

![Front, side and back](media/gems-v0-form.webp)

![Outside, and the parts inside](media/gems-v0-form-inside.webp)

**This is a study of form, not a drawing of the cover.** It is one closed surface in one pose, on paper. The lines show where panels could part; nothing is cut, nothing moves, and nothing has been built.

## How it is made

Two things are joined into one smooth surface: a body drawn as cross-sections after the concept, and a rounded block round every part that the [module layout](../../mechanical/modules/README.md) places. The sections of the arms and legs are widened, in long curves, until they hold their parts. So a change in the layout changes the form when the script is run again.

| Path | What it is |
|---|---|
| [`generate_form.py`](generate_form.py) | The form: sections, parts, lines. It stops if a part comes closer than 5 mm to the surface, or if the surface is not one closed piece |
| [`render_form.py`](render_form.py) | The pictures |
| [`hand_mesh.py`](hand_mesh.py) | The bought hand for the pictures, from its maker's model (Apache-2.0, [`hand/`](../../simulation/hand/README.md)) |

```
python3 hardware/mechanical/modules/generate_modules.py --mesh MESHDIR      # rewrites the STEP files too
python3 hardware/design/industrial/hand_mesh.py HAND.npz                    # needs mujoco
blender -b --factory-startup -P hardware/design/industrial/generate_form.py -- MESHDIR FORM.blend
blender -b FORM.blend -P hardware/design/industrial/render_form.py -- HAND.npz OUTDIR front
```

## What came out

| | Concept, mm | This form, mm |
|---|---|---|
| Shoulders, across both arms | 325 | 545 |
| Ribs, across, 1.20 m | about 195 | 316 |
| Waist, across, at its narrowest | 160 | 255 |
| Hips, across, 0.90 m | 330 | 336 |
| Knee, front to back | 99 | 154 |
| Calf, front to back, 0.27 m | 77 | 155 |
| Ankle, across | 50 | 137 |

- **Kept from the concept:** the waist between ribs and hips, the V of the hips, the kneecaps, the ring at the ankle, the bald head with lit eyes and a pod over each ear, the emblem and the name, glossy white with thin lines.
- **Not kept:** slender limbs, and separate toes, which the body does not have. The chest is one smooth shell; trunk roll's module lies behind it.
- **Every part drawn lies at least 6.2 mm inside**, which leaves room for 1.8 mm of cover and 3.18 of foam. That is not a gap for air over a hot module.

## What it shows, and what is open

- **The skin is larger than the mass loop counts**: 2.04 m² without the hands, against 1.6. At 65% the cover would be 2.8 kg in place of 2.2, and the body 84.5 kg in place of 82.9; over the whole of it 4.3 kg and 88.7. The loop is unchanged until the panels are drawn.
- **The arms cannot hang straight down.** Wrist and hip overlap by about 30 mm at 0°, touch at about 4° out, and are about 7 mm apart at 6°. The form is drawn at 10°.
- **The parts not yet placed are not in it**: the depth camera, the computers, the fans and their ducts, the battery management, the joint locks. They can only make it larger, or fill what is empty.
- **The camera's window over the brow is a proposal.** The camera's face, 124 × 29 mm, does not fit between the eyes. Whether it sees well through a dark, curved window is not known, nor is what the lit eyes under it do to the picture.
- **The foot is 250 mm long with the ankle over its middle**, as the URDF has it, so the heel stands out behind as far as the toes do in front. The concept's does not. Moving it changes how the body balances.
- **The joints.** How the panels slide, close and keep fingers out through the travel of each joint is not drawn (plan ID-3), nor are the slots for air.
- **The face** is a placeholder for ID-5.
