# Gnar Shredz

Arcade skateboard flip-trick game in the browser (three.js). Live at https://gnar.kriogenx.com.

The whole game is `index.html`. It's served by nginx (`Dockerfile`, `nginx.conf`) and deployed on Coolify.

Run locally: open `index.html` in a browser, or `docker build -t gnar . && docker run -p 8080:80 gnar`.

## Controls

- Touch: left thumb steers (up = faster, down = brake). Right thumb flicks the on-screen skateboard: tap to ollie, flick in 8 directions for flip tricks. Start the flick on the nose for nollies; keep the flick going past the board (or flick hard) for doubles.
- Hold the board pad: in the air that's a grab (nose, tail, toe side = Indy, heel side = Melon); on the ground it's a manual (start on the nose for a nose manual). Slide your finger up/down to balance a manual; steer to balance a grind. Landing while holding links straight into a manual, so the combo keeps going.
- Mouse: drag on the skateboard pad the same way.
- Keyboard: arrows steer, Space ollies, Z X C V A S D F flick tricks (hold Shift for doubles). Hold Q to grab or manual (Shift+Q for nose), Up/Down to balance a manual.

## Scoring

Tricks, spins, grabs, grinds and manuals chain into a combo until you touch down without a manual; the combo is worth its total times the number of tricks. Repeating the same trick in one combo scores less each time. The Goals button lists ten challenges; progress is saved in the browser.
