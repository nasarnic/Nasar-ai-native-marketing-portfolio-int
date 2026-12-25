# Sounds

Every sound in this folder was made from scratch for this site by `tools/render_audio.py` (Python, numpy and scipy).
No recordings, samples or sound libraries were used, so there is nothing to license or credit.

| File | What it is |
| --- | --- |
| `score.mp3` | 48 s loop: warm keys over a soft string pad, Fmaj7, Em7, Dm7, Cmaj7, then G at the end of each pass |
| `pulse.mp3` | 48 s loop in sync with the score: bass, soft kick, brushed snare and shaker. Its level follows each scene's energy |
| `wind.mp3` | high-altitude wind for the plane door, the free fall and the canopy |
| `waves.mp3` | surf on the coast road and the island |
| `under.mp3` | the deep: low rumble and muffled bubbles |
| `splash.mp3` | the cliff dive entry: impact, the water sheet, a cavity gulp, hundreds of bubbles and drops falling back |
| `fire.mp3`, `night.mp3` | campfire, and crickets in still night air |
| `riser.mp3`, `boom.mp3` | the opening: a cinematic riser under the making-of, and the impact when the title slams in |
| `shutter.mp3`, `chute.mp3`, `whoosh.mp3`, `steps.mp3` | camera shutter, parachute opening, air whoosh, four footsteps |

To change a sound, edit the matching function in `tools/render_audio.py`, run
`python3 tools/render_audio.py OUTDIR`, then encode the WAV to mp3 with ffmpeg (mono, 80 to 112 kbps).
