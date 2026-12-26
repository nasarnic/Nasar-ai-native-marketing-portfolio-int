# Nasar portfolio: Cut 4, the comic

Interactive 3D comic-book film portfolio.

- `index.html`: the whole site (HTML, CSS, JS).
- `three.min.js`: Three.js r160, shipped locally so the page needs no CDN.
- `ev1.jpg` to `ev7.jpg`: CXO roundtable and golf day photos, which rise out of the reef under the sea. Tap one to open the photo viewer.
- `snd/`: the sounds, all made from scratch by `tools/render_audio.py` (see `snd/README.md`).

## Branch `interactive-beats` (Dec 2026)

The opening: a prompt types itself ("a physics graduate at the open door of a plane..."). Generate starts an 11-second making-of of the first shot: the camera dollies in while the frame is rebuilt pass by pass (wireframe, clay, light and colour, ink), with a render HUD, letterbox bars, a cinematic riser and an impact as the title slams in. Skip intro jumps straight to the story.

The story plays in beats instead of a long scroll. Each tap, scroll, swipe or key plays it on to the next stop, where a
yellow cue says what to do: tap to jump, take the photo, pull the cord, start walking, press and hold to dive, send a
sonar ping, follow the gold fish, open the event photos at the reef, open the chest, bring the six roles together. There
are 10 steps. Where there is a line to read, the story slows right down instead of stopping, so it never looks frozen; a
tap while it plays skips the slow stretch. Story segments along the top show how far along you are.

The sea after the dive is its own scene (`DS` in the code), so it keeps the sky, year and sounds of the rest in step: a
broken arch and columns, a wreck and a whale found by the sonar ring, a silver school with a gold strand, a current with
bottles, a reef where the seven photos rise, a cave with a chart cut in stone and a chest, and a dark deep with jellyfish.
Stone, rock, sand and wood are small textures painted in code at load; there are no new image files. The film ends after
the six roles become one, on the contact card.
Up arrow or scrolling up goes back one stop; Home restarts; End or "Skip to the end" jumps to the contact card.

The previous version (the 3D render marked "needs changes", 15 Dec 2026) is in the git history at commit `6c696ad`.
