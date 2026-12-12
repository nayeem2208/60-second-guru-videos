# Mascot host (channel style since 12 Dec 2026)

For quick, punchy explainers: tech, money, rules, "you didn't know this" facts,
anything with numbers that climb. Modelled on the trending "cartoon host + building
headline" reels the owner liked, with our own host and our white and sky-blue colors.

- **Host "Guru":** an original character drawn in code (curly black hair, warm brown
  skin, sky-blue hoodie with a white "60" badge), waist up at the bottom of the frame.
  Poses: `talk`, `shock`, `point`, `facepalm`, `shrug` (pose can be a function of time).
  The mouth moves while a word is spoken; blinks every ~3 s. Never copy another
  creator's character.
- **Background:** off-white #F5F8FB with a fine 24 px grid (`backdrop`). Flash frames:
  full sky blue #1E88E5 with white text, for the big turn.
- **Headline:** the current sentence builds word by word at the top in DM Sans 600,
  key words in italic Instrument Serif in red #E53935 (yellow on flash frames). It replaces
  captions (`"captions": false`).
- **Top strip:** "60 SECOND GURU // 01" in mono at the left, a running red counter at
  the right (COUNTRIES 150, LIABILITY $53,000...), and a progress ring.
- **Facts:** small white UI cards with a mono header (`card`), giant red numbers with a
  short RGB glitch when they land (`glitchNumber`), stamps (FAILED).
- **First second:** the host is already on screen in a strong pose, the card is already
  there, and something slams in by 0.15 s (a stamp, a number, a flash). No empty frame.
- **Theme:** `"theme": "studio"`, transition cut, voice from the playbook's weekly table.

Copy `scenes.js` into a new project and draw new cards for every topic. Stills:
1-hook-first-second.png, 2-flash-frame.png, 3-number-and-card.png. sample.mp4 is the
17-second sample the owner approved.
