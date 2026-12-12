# Google AI Studio Video Prompt Playbook (Veo)

Use this guide whenever writing or refining **promotional video, Reels/Shorts, product B-roll, or Image-to-Video prompts** for **Veo** inside Google AI Studio (`aistudio.google.com`).

---

## 1. The 2-Step Production Rule (Mandatory for Real Pet Products)

> **Never generate a real branded product video from Text-to-Video alone if the package logo, label, or exact product silhouette must match your real SKU.**

Always recommend the **2-Step Pipeline**:
1. **Step 1 — Lock the Perfect First Frame (Nano Banana Image)**:
   - Use the user's real product photo + a Relighting-Only / Lifestyle prompt to generate a razor-sharp `9:16` (Reels/Shorts) or `16:9` (YouTube/Web) hero still image.
2. **Step 2 — Animate Only Motion & Light (Veo Image-to-Video / I2V)**:
   - Upload that approved still frame into Veo in Google AI Studio.
   - Prompt **ONLY natural camera motion, subtle environmental/pet movement, lighting physics, and native audio** — keeping the product shape and label rock-solid with zero morphing!

*(Use pure Text-to-Video only for generic mood B-roll, abstract absorption demos, cute pet reaction clips without branded text, or conceptual storyboards.)*

---

## 2. The 6-Part Veo Prompt Formula

Write one cohesive, present-tense cinematic paragraph (60–130 words) covering all 6 elements in order:

```text
[1. Camera Movement & Shot Size] + [2. Subject & Controlled Action] + [3. Motion Pacing & Physical Realism] + [4. Setting & Atmosphere] + [5. Lighting & Color Grade] + [6. Native Audio / SFX / Ambience]
```

### Element Breakdown
1. **Camera Movement & Shot Size** *(pick ONE clean camera move per 5–8s clip — never combine 3 conflicting moves!)*:
   - `Slow, steady dolly-in` — builds premium product focus (best for hero package reveals).
   - `Gentle 15-degree slow arc orbit to the right` — shows product depth and matte packaging creases without distorting the front label.
   - `Static locked-off tripod macro shot` — best for liquid absorption demos, treat crunch close-ups, or calm pet interaction.
   - `Soft downward tilt reveal` — reveals a cozy pet resting on a pad/bed.
   - `Subtle natural handheld eye-level follow` — authentic UGC / Korean pet-owner vlog feel.
2. **Subject & Controlled Action**:
   - Keep actions simple, single-beat, and physically achievable within **5–8 seconds** (e.g., *"A fluffy white Maltese gently sniffs the treat held in a clean hand, leans forward happily, and takes one neat bite while wagging its tail softly"*).
   - Avoid multi-scene plots or rapid cuts inside a single prompt — break multi-beat commercials into **3 separate 5–8s clips** (Hook -> Product Proof -> Cozy Ending).
3. **Motion Pacing & Physical Realism**:
   - Explicitly anchor speed and stability: `smooth, unhurried commercial pacing`, `natural gravity and realistic fur physics`, `the product package remains completely stationary and rigid with zero label distortion`.
4. **Setting & Atmosphere**:
   - Match the approved still frame or Korean brand identity (`bright sunlit modern Korean apartment living room`, `warm minimalist beige travertine studio tabletop`, `soft morning breeze gently swaying sheer white curtains in the background`).
5. **Lighting & Color Grade**:
   - Describe live light motion (`soft morning sunlight shifts subtly across the tabletop`, `gentle warm dust motes drifting in sunbeams`, `clean natural Korean D2C commercial color grade, true-to-life whites and warm wood tones`).
6. **Native Audio / SFX / Dialogue (Veo Synchronous Audio)**:
   - Veo generates synchronized audio directly from your prompt! Specify exact, clean audio cues — or explicitly mute unwanted speech/music:
     - Clean ASMR / Product feel: `Crisp natural ambient sound of gentle morning room ambience, soft rustle of matte packaging, and quiet happy dog breathing. No background music, no voiceover.`
     - Treat crunch / palatability: `Authentic crisp dry crunch sound as the puppy bites the treat, gentle happy tail thumps on the wood floor, warm quiet living room ambience. No dialogue, no cheesy stock music.`
     - Liquid absorption demo: `Soft clean water-drop splash followed by quiet absorption silence, crisp minimalist studio acoustics. No voiceover.`

---

## 3. First-Frame + Last-Frame Transition Workflow

When Google AI Studio's Veo interface provides **First Frame & Last Frame** slots:
- Generate **Frame A** (e.g., closed snack pouch on travertine table) and **Frame B** (e.g., calm Maltese sitting happily beside the pouch in identical lighting/tabletop) via Nano Banana first.
- Prompt Veo for the bridge motion ONLY:
  - *"Smooth continuous slow dolly-back on the same sunlit beige travertine tabletop; lighting and pouch stay completely steady as a small white Maltese steps calmly into the right side of the frame and sits looking warmly toward the camera."*

---

## 4. Common Veo Failure Modes & Instant Fixes

| Problem in Generated Video | Root Cause | Prompt Fix |
| :--- | :--- | :--- |
| **Product label/Korean text warps or melts** | Camera orbits too far (> 30 deg) or product moves/rotates too fast | Switch to `slow gentle push-in` or `subtle 10-degree arc`, add `product package and printed label remain completely stationary, sharp, and undistorted` |
| **Too chaotic / unnatural fast motion** | Too many actions packed into 5–8 seconds | Strip down to **1 single micro-action**, specify `calm, unhurried, gentle real-time motion (NOT fast-motion)` |
| **Pet face/paws morph weirdly** | Extreme zoom or awkward jump/spin action | Use grounded natural pet actions (`sitting calmly`, `blinking softly`, `sniffing gently`, `resting chin on paws`, `slow wagging tail`) |
| **Awkward AI music or random talking** | Audio was left unspecified | Always end the prompt with explicit sound direction + `No voiceover, no background music` (add brand BGM cleanly in CapCut/Premiere later) |
| **Video drifts away from first frame** | Text prompt contradicts the uploaded I2V image | Keep environment/lighting nouns 100% consistent with the first frame and focus 70% of the prompt on camera + subtle motion |
