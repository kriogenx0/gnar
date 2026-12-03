# Gnar Shredz

Arcade skateboard flip-trick game in the browser (three.js). Live at https://gnar.kriogenx.com.

The whole game is `index.html`. It's served by nginx (`Dockerfile`, `nginx.conf`) and deployed on Coolify.

Run locally: open `index.html` in a browser, or `docker build -t gnar . && docker run -p 8080:80 gnar`.

## Controls

- Touch: left thumb steers (up = faster, down = brake). Right thumb flicks the on-screen skateboard: tap to ollie, flick in 8 directions for flip tricks. Start the flick on the nose for nollies; keep the flick going past the board (or flick hard) for doubles.
- Mouse: drag on the skateboard pad the same way.
- Keyboard: arrows steer, Space ollies, Z X C V A S D F flick tricks (hold Shift for doubles).
