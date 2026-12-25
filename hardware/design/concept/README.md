# Concept art

The author's concept art for the GEMs body: the original visual idea, before any industrial design. The images are **AI-generated with Google Gemini** under the author's direction.

**They are a reference, not a blueprint.** They carry no dimensions and were not drawn to any measurement; nothing may be scaled or measured from them. If the final design can look like this, good; where the specification forces it elsewhere, the specification wins and the difference is recorded below rather than hidden.

| File | View |
|---|---|
| [`gems-concept-front.png`](gems-concept-front.png) | Front, full figure |
| [`gems-concept-turnaround.png`](gems-concept-turnaround.png) | Turnaround: front, side profile, back |

![Front](gems-concept-front.png)

![Turnaround](gems-concept-turnaround.png)

## What the concept establishes

A slender gynoid form of human proportion; a smooth, high-gloss white shell with visible panel lines; a bald head with glowing blue eyes and a pod over each ear; a glowing circular emblem at the sternum with the marking "P's Gem" above it; articulated five-finger hands; ankle rings and separate toes.

These are inputs to the design brief (ID-1) and to colour, material and finish (ID-4).

## Where it meets the specification

Read against GEMs-v1 at the declared operating point — 1.65 m, ~102 kg, 2 h with a dock, 65% armour coverage (D-8, 2026-09-26; ~102 kg since 2026-11-24, with 12 W/kg and a catalogue cell, ~107 kg earlier that day, when static holds entered the check, ~106 kg from 2026-11-23, when walking's RMS and the hip's frontal plane entered the module check, ~98 kg earlier that day when a bought module was declared at each joint, ~82 kg before that, ~96 kg before; 1.75 m, 129.5 kg and 4 h when the concept was first compared). None of these is a verdict on the concept; each is a point ID-2 and the packaging study M-2 must resolve, by changing the form or by choosing a different operating point (D-8).

| Concept | Specification | Tension |
|---|---|---|
| Very narrow waist and slender torso | The torso carries ~7.3 kg of cells (3.3 kWh), the compute and the spine actuators, 143 Nm in trunk pitch | The largest volume in the body sits where the concept is narrowest |
| Slim knees and ankles | GEMs-v0: the knee needs 147 Nm peak and ankle pitch 116, and both take a module of Φ124 × 85 mm, 2.2 kg ([spec 02.6](../../../spec/02-structure-and-motion.md#26-actuation-and-manipulation)). GEMs-v1: the knee needs ~274 Nm peak, sized to running, hip pitch ~174 Nm and ankle pitch ~203 Nm; the knee's declared module, ENCOS EC-A13715-P1-12.67, is Φ170 × 73 mm and 2.7 kg, the ankle's RMD-X12-P20-320 Φ124 × 85 mm, since 2026-12-24 in the calf with a linkage 101 mm wide at the ankle ([spec 02.6](../../../versions/v1/spec/02-structure-and-motion.md#the-basis-matters-as-much-as-the-number)) | Joint housings of that torque are wider than the concept's joints; see the actuator finding in [`../../bom/`](../../bom/README.md#what-building-it-turned-up) |
| Glossy hard shell with panel lines | GEMs-v0: a moulded 1.8 mm plastic cover is the outermost surface and follows the concept (Plone, 2026-12-25, plan D-21). GEMs-v1: the form is carried by a moulded armour shell per segment, UHMWPE with aramid spike plies; over it lie a tactile skin and a textile cover, and at the joints the shell stops and the textile carries on (spec 04.2, 04.3) | The concept draws hard gloss continuously over knees, elbows, shoulders and hips. In GEMs-v0 the panels then have to close the joints by themselves; GEMs-v1's outer surface is textile everywhere. Whether gloss and panel lines carry through a textile, or the joints read differently from the segments, is for ID-2 and ID-4 |
| Articulated five-finger hands | GEMs-v0's hand is a bought one, the Linker Hand O6: five fingers, six actuated joints, no spreading (D-6) | The drawn hands look closer to the moderate or anthropomorphic tier |
| Separate toes | The kinematics has no toe joints | Toes would be sculpted, not actuated, unless the kinematics changes |
| Glowing eyes; ear pods | GEMs-v0: a depth camera 124 mm wide and 29 high, a reading camera, four microphones on a circle and a loudspeaker need apertures in the head ([spec 05.3](../../../spec/05-sensing.md#53-channels), plan M-9). GEMs-v1: stereo 4K cameras, thermal IR, LiDAR and a 16-channel microphone array | The eyes suit GEMs-v1's stereo pair; GEMs-v0's depth camera is one bar, wider than the space between two eyes; the pods are candidate housings for the rest |
| Glowing sternum emblem | No illuminated element is specified | An addition to decide in ID-4 — decorative, or a status indicator |

## Measured against GEMs-v0

The outer form of GEMs-v0 follows the concept (Plone, 2026-12-25, plan D-21). This is how far its bought parts let it. The concept was measured in pixels on the turnaround image, scaled so that crown to sole is 1.65 m; the images are drawn in perspective, so read it to about 5 mm. The other column is what the parts span in the [module layout](../../mechanical/modules/README.md) and its [pack](../../mechanical/modules/pack.csv), plus 10 mm for the cover and its foam on both sides. No air gap over a hot module is counted, nor any structure outside the modules, so the real need is larger.

| Place, height above the floor | Concept | GEMs-v0 needs | What sets it |
|---|---|---|---|
| Shoulders, across both arms, 1.35 m | 325 mm | 514 | the shoulder roll modules, Φ124, on joints 380 apart |
| Upper trunk, front to back, 1.2–1.3 m | 185–200 | 244 | the pack behind, trunk roll's module in front |
| Waist, across, 1.14–1.22 m | 160–195 | 296 | the lower box of the pack, 16 cells |
| Hips, across, 0.87 m | 330 | 305 | fits |
| Knee, front to back, 0.47 m | 99 | 134 | the knee module, Φ124 |
| Calf, front to back, 0.27 m | 77 | 134 | the ankle pitch module, Φ124 |
| Ankle, across, 0.1–0.2 m | 50 | 111 | the ankle's linkage |
| Wrist, across, 0.86 m | 43 | 89 | the wrist pitch module, 78.5 long |
| Neck, across, 1.45 m | 67 | 89 | the neck pitch module, 78.5 long |

The hips fit, and the head's width of about 140 mm takes the 124 mm depth camera. **The concept's proportions are to be kept; the size of the cover may change** (Plone, 2026-12-25). Size alone does not close the gap. Were the whole figure enlarged until each place held its parts as they lie today, the body would have to be this tall:

| Place | Enlarged by | Height of the body |
|---|---|---|
| Upper trunk, front to back | 1.25 | 2.1 m |
| Neck | 1.33 | 2.2 m |
| Knee | 1.35 | 2.2 m |
| Shoulders | 1.58 | 2.6 m |
| Waist | 1.64 | 2.7 m |
| Calf | 1.74 | 2.9 m |
| Wrist | 2.07 | 3.4 m |
| Ankle | 2.22 | 3.7 m |

So the frame has to be laid out inside the concept's outline: parts placed elsewhere, or slimmer ones chosen. That belongs to the packaging study (plan M-2), which comes before the cover.

## Provenance and rights

Generated with Google Gemini from the author's direction, 2026. The four-pointed mark in the bottom-right corner of each image is Gemini's visible watermark; the images may also carry an invisible SynthID watermark. Both are left as generated.

- **Google's terms.** The Gemini API terms state that Google will not claim ownership of generated content, and note that the same or similar content may be generated for others ([Gemini API additional terms](https://ai.google.dev/gemini-api/terms)). The Gemini Apps terms were not read directly for this note.
- **Copyright.** Material wholly generated by an AI model is not protected by copyright in the United States, and prompts alone do not make the prompter its author ([U.S. Copyright Office, *Copyright and Artificial Intelligence, Part 2*, 2025](https://www.copyright.gov/ai/Copyright-and-Artificial-Intelligence-Part-2-Copyrightability-Report.pdf)). The repository's `CC-BY-4.0` therefore applies to these images only to the extent any rights in them exist — the design ideas they illustrate are recorded in words above, where they are the author's.
