# Loopday website (coded prototype)

Static site: `index.html`, `styles.css`, `main.js`, `assets/`. No build step.

- Preview hosting: GitHub Pages from the `main` branch root.
- `robots: noindex` is set while this is a preview. Remove it before pointing onloopday.com here.
- Legal and support links currently go to onloopday.com, which still serves those pages.

- Run `./bump.sh` before each commit so browsers pick up CSS and JS changes.
- Hero photo: Unsplash, by @rizlas (https://unsplash.com/photos/O1iH3EmWvbM), free under the Unsplash License. `hero-wide.webp` is the desktop crop, `hero-portrait.webp` the phone crop.
- Legal and support pages live at `support/`, `privacy-policy/`, `terms-of-service/` and `refund-policy/` (the same paths the App Store listing uses on onloopday.com). Edit the text in `content/legal/*.md` (copied from `Assets/legal`, with "AI strength coach" in the two intro lines changed to match the site), or the Support page in `tools/build_legal.py`, then run `python3 tools/build_legal.py` and `./bump.sh`.
