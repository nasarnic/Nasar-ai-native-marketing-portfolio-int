# Nasar portfolio: Cut 4, the comic

Interactive 3D comic-book film portfolio.

- `index.html`: the whole site (HTML, CSS, JS).
- `three.min.js`: Three.js r160, shipped locally so the page needs no CDN.
- `ev1.jpg` to `ev7.jpg`: CXO roundtable and golf day photos, which rise out of the reef under the sea. Tap one to open the photo viewer.
- `snd/`: the sounds, all made from scratch by `tools/render_audio.py` (see `snd/README.md`).

## Branch `interactive-beats` (Dec 2026)

The first screen reads like a website: a top bar (NASAR, Resume, LinkedIn), the line "Starlight is the past, arriving all at once. So am I." with a short intro under it, and the prompt box with Generate as the way into the film. The title no longer slams in during the making-of.

The opening: a prompt types itself ("a physics graduate at the open door of a plane..."). Generate starts a 12-second making-of of the first shot: the camera dollies in while the frame is rebuilt pass by pass (wireframe, clay, assembly, light and ink). The plane and the boy break apart and lock back together piece by piece in clay, then a line of light rises up the boy from his shoes to his hair, turning clay into full colour while the camera moves in close, before the world itself turns to colour and the title slams in. Skip intro jumps straight to the story.

The story plays in beats instead of a long scroll. Each tap, scroll, swipe or key plays it on to the next stop, where a
yellow cue says what to do: tap to jump, pull the cord, start walking, press and hold to dive. Where there is a line to
read, the story slows right down instead of stopping, so it never looks frozen; a tap while it plays skips the slow
stretch. Story segments along the top show how far along you are.

The dive: the splash now plays above water (crown, jet, drops), then foam and bubbles fill the screen and clear on him
already under the surface. He swims down an avenue of columns and through a sunken gate onto a stone compass.

The sea is a free-choice hub (`DS` and `HUB` in the code). Six places stand round the compass and the visitor picks them
in any order, by their labels, by tapping them in 3D, or with keys 1 to 6:
- Wreck: where it began (Ma Foi, Pickyourtrail).
- Lighthouse: lead generation.
- Amphitheatre: CXO events, with the seven event photos rising over the seats.
- Machine: AI agents.
- Gate: sales, with no numbers.
- Camera lens: photography and the IIM Sambalpur prize.
He swims to each place, the camera tracks him and settles on a shot with him in front and the place behind, and a panel
gives the lines. A spring-arm keeps anything from standing between the camera and him. Each first visit sends a shard of
light to a gem on the compass. "Back to the compass", "Next" and Esc move him on; "See the whole me" (or the cue at the
compass) starts the ending, after any number of places.

The ending stays in the sea: the water goes dark, glowing coral and jellyfish come up, and the six places' lights rise
into the stem of a T drawn in stars over the open sea, each named (first sales jobs, lead generation, CXO events, AI
agents, partner sales, photography). Eight more stars come out across the top for the things he thinks with
(storytelling, data and analytics, research, visual design, branding and positioning, behaviour psychology, copywriting,
funnel marketing), and lines join them: "Across: the eight things I think with. Down: the six places I've been. Drawn in
stars." Then "Starlight left at different times. It arrives all at once.", the whole constellation pulls into one star,
the star comes down into his raised hand, a ring of gold light from it lights every place, and the contact card comes up.
The camera stop during the sky fall is gone; photography now lives at the lens.

The wreck carries moss and barnacles, weed hanging from its rails and spars, an anchor and chain, two cannons and broken
planks in the sand. The sales gate has wide steps up from the compass, two fire bowls, weed hanging from the arch, old
jars, anemones and more coral.

Surfaces under water are generated in code: metal (the machine, lighthouse fittings, anchor, cannons, fire bowls) is
wet and weathered, with patchy rust, verdigris, pitting, barnacle spots and a glossy wet coat drawn in the sea shader,
in place of clean reflections. Stone, wood and metal facing up carry emerald and brown algae with a slimy sheen, and
about a thousand swaying algae tufts grow where they face up; tall kelp stands by the wreck and the gate. Blocks have
rounded, water-worn edges with noise on their faces, sand drifts against the bases, the sand is rippled, and soft
contact shadows come from a one-time top-down pass of everything touching the seabed. The comic dots and the grain are
gone from the whole site.

Stone, rock, sand, wood and the lens band are painted in code at load; there are no new image files.
Up arrow or scrolling up goes back one stop; Home restarts; End or "Skip to the end" jumps to the contact card.

The previous version (the 3D render marked "needs changes", 15 Dec 2026) is in the git history at commit `6c696ad`.


### Round 9
- AI agents machine: old bronze gears and pipes with green patina and rust spots, a riveted iron body with plate seams and rust streaks, worn bright edges, round barnacles, reflections tinted by the metal and the water above, moving caustic light on every face.
- Ending colour: the sea now goes deep blue instead of grey, and the ring that lights the six places glows warm gold over the compass.
- Phones: light beams no longer glow right in front of the camera, which had washed the view pale.
- Gear face follow-up: corrosion uses warped, rotated, layered noise at larger sizes (no pixel squares), the three gears sit at different depths and tilt back to mirror the lit water, and a soft wet film sheen shows on the metal.
