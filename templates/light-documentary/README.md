# Light documentary (channel style since 12 Dec 2026)

For stories: people, inventions, history, "the story behind X", anything with a twist.
Modelled on the flat "documentary" reels the owner liked, moved onto a light
white and sky-blue stage.

- **Stage:** white to sky-blue (#FFFFFF to #CFE7F8) gradient, faint navy halftone dots,
  a soft white spotlight from the top, a sky-blue floor disc with a thin red ring.
- **Characters:** flat figures with small heads and simple faces, each with a
  spaced-out caps name tag under the feet (SPENCER SILVER · 3M).
- **Type:** Instrument Serif for big titles and counting numbers (navy #1F3A5F),
  spaced caps for labels in sky blue (#5AA9E6).
- **Devices:** red rubber stamps that slam in (NO USE, REJECTED, FAILURE),
  split screen with a gold divider (WANTED / GOT), a red serif "?" for an open loop,
  the stage dimming to sky blue at a turn.
- **Subtitles:** captions are off in video.json; `subtitles(s)` draws italic serif
  subtitles that light up word by word (grey to ink), under the floor.
- **Theme:** `"theme": "editorial"`, voice from the playbook's weekly table, transition fade.

`scenes.js` holds the helpers (`stage`, `figure`, `stamp`, `subtitles`, `counter`, `tag`)
and three example scenes from the Post-it story. Copy it into a new explainroo
project and draw new scenes for every topic. Stills: 1-hook.png, 2-split-stamp.png,
3-open-loop.png. sample.mp4 is the 13-second sample the owner approved.
