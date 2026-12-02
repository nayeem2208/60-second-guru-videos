# Paper-cutout style (channel standard since 2 Dec 2026)

Reference explainroo project for the 60 Second Guru look: cream paper background,
flat paper shapes with a soft offset shadow, and a slight stop-motion wobble
(shapes jitter 8 times a second). Scenes are real illustrations (maps, landscapes,
animals, objects) drawn with `s.draw`, not icons.

- `art.js`: the helpers (`shape()` with shadow and jitter, `poly()`, `background()`
  with paper grain, a walking polar bear) and two example scenes. Use the `paper`
  branch of `STYLES`.
- `video.json`: `"theme": "paper"`, cream background, accent color.
- `sample.mp4`: the 10-second Svalbard sample the owner approved.

Copy `art.js` into a new project and draw new scenes for each topic. Don't reuse
the same drawings every day.
