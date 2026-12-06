# Gnar Shredz

Arcade skateboard flip-trick game in the browser (three.js). Live at https://gnar.danceparty.games.

The whole game is `index.html`. It's served by nginx (`Dockerfile`, `nginx.conf`) and deployed on Coolify.

Run locally: open `index.html` in a browser, or `docker build -t gnar . && docker run -p 8080:80 gnar`.

## Controls

- Touch (portrait or landscape): left thumb steers (up = faster, down = brake). Right thumb flicks the on-screen skateboard: tap to ollie, flick in 8 directions for flip tricks.
- Where the flick starts picks the trick family. Tail half (or off the board): street flips (kickflip, heelflip, tre, laser, impossible, varials, shove-its). Middle: tech (inward heel, hardflip, 360 hardflip, bigspins, gazelles, dolphin, FS shove-its, sex change). Nose: old school (boneless, fastplant, no comply, caveman, casper, pressure, hospital, ghetto bird, body varials, ollie north/south). Keep the flick going further for the double and triple versions. The pad labels switch to the row under your thumb.
- Stance button toggles nollie. Rolling backwards is fakie; nollie while fakie is switch. Flips on the way down count as late. Spins out of fakie are cabs.
- Coming down onto a rail, ledge or coping, the pad shows grind names: flick to pick the grind you'll lock into (you're pulled gently onto the rail). While grinding, tap the board pad (or flick the grind you're already in, or an empty direction) to pop off; other flicks switch the grind or slide with a little hop; the row picks the set (middle: 50-50, boardslide, lipslide, darkslide; tail: 5-0, smith, feeble, tailslide, bluntslide, willy, salad, suski; nose: nosegrind, crooked, overcrook, noseslide, nosebluntslide).
- Hold the board pad: in the air it's a grab, on the ground a manual, and at the top of a ramp a lip trick. The spot you hold picks which one (8 spots: nose, tail, and front/middle/back on the toe and heel sides). Slide a held grab to tweak it (mute to japan, indy to airwalk, method, judo, madonna, benihana, rocket and more). Slide up/down to balance a manual; steer to balance a grind. Landing while holding links straight into a manual.
- The Tricks button lists every trick and how to do it.
- Mouse: drag on the skateboard pad the same way.
- Keyboard: arrows steer, Space ollies, Z X C V A S D F flick tricks, 1 2 3 pick street/tech/old school, Shift for doubles, N toggles nollie. Hold Q to grab, manual or stall (Shift+Q for nose), Up/Down to balance a manual.

## The skater

A smooth-skinned rider: the CC0 MakeHuman base body on the CC0 Mesh2Motion skeleton, from the shared model library. `tools/build_skater.py` paints the skin, face and eyes in code, grows the tee, work pants and beanie from the body surface, and writes `models/skater.glb`; `tools/embed_skater.py` puts it inline in `index.html` so the page still works as a single file. The game's own IK (feet on the board, hands, look direction) drives the skeleton every frame. The shoes are a lofted vulcanised skate shoe with a painted upper.

## The park

A concrete park in three parts. North: a deep pool with tile and pool coping, a mellow bowl beside it and a mini ramp. Middle: a street plaza with a raised stage (six-stair with two handrails, a hubba and a bank down, bank up the back), a funbox with a flat bar and down rail, manual pads, ledges, a flat bar and a round rail. South: a long quarter pipe, a spine and a bank to bank.

Bowl walls steer you downhill as you carve. Coping grinds carry on round the whole bowl. The trees, trash cans and utility boxes are loaded from `models/` (see `models/ATTRIBUTIONS.md`).

## Scoring

Tricks, spins, grabs, grinds and manuals chain into a combo until you touch down without a manual; the combo is worth its total times the number of tricks. Repeating the same trick in one combo scores less each time. The Goals button lists ten challenges; progress is saved in the browser.
