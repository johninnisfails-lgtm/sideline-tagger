# Sideline View Tagger

A standalone phone app for tagging GAA, LGFA and Camogie matches live. It's the live tagger from Sideline View, on its own: no sign-in, no team account, and it works with no signal at the pitch. Tagged games are sent to a team's Sideline View app as a file.

## What's in it

- **Pick up and tag**: the first screen asks for your team and the opposition (or two teams for a one-off game) and the code, then goes straight to tagging. Club details, squad and colours are optional
- **Live tagging**, by tapping or by **voice** (offline voice pack, about 41 MB, downloaded the first time voice is used)
- Shots, 2-pointers, frees, kickouts/puck-outs, turnovers, 45 entries, fouls and cards, placed on the pitch or on the A–F / 1–10 grid
- Live stats, **score worm**, **score flow** (runs of unanswered scores, spells without a score, time since the last score), **half-time and full-time summaries**, PDF match report, WhatsApp summary
- **Share images**: score, scorers and shot-map cards in club colours for WhatsApp and Instagram
- **Match targets** per team (kickouts, accuracy, wides, turnovers, fouls...), shown live and in summaries
- **CSV export**: player stats by half and every tag, for Excel or Google Sheets
- **Analysis** across games: shot maps, kickout maps, key players, opposition profiles, XML import and export, YouTube video links
- Squad (optional; without it you tap squad numbers), matches and club branding
- **Several teams on one phone**: each with its own club details, squad, matches and analysis. Switch from the Teams button in the header
- **One-off games** between any two teams, with players typed in for the game or just numbers. They aren't counted in Analysis or sent to Sideline View
- **Install button** on the tagging pages (one tap on Android; Add to Home Screen steps on iPhone)
- **Send to Sideline View**: share one or more games as a file (WhatsApp, email, AirDrop), or download it
- Backup and restore of every team in one file. It can also read a Sideline View backup to bring a squad, fixtures and club settings into the current team

Everything is saved on the phone, in the browser's IndexedDB (one record per team, plus the team list). There's no server. Data from the first version, which used localStorage, moves across by itself the first time the new version opens.

## Hosting

It's a static site. Put this folder in its own GitHub repository and connect it to Netlify, the same way as Sideline View (for example at `tagger.sidelineview.ie`). `netlify.toml` already sets the caching and security headers.

It needs HTTPS for voice, offline use and installing to the home screen. Netlify provides that.

## How games get into Sideline View

1. In the tagger: **Send & backup → Send games to Sideline View**, or **Send to Sideline View** on a match or in the full-time summary.
2. In Sideline View: **Analysis → Import from Tagger** and choose the file. A tagger file chosen on the Backup page is handled the same way.
3. Each game is matched to a fixture by date and opponent, or added as a new fixture. Team names are changed to the Sideline View team's own names. Importing the same game again updates it.

## Updating the tagger after Sideline View changes

The tagger is built from Sideline View's `index.html`, so improvements to the live tagger carry across:

```
python3 build/build_tagger.py ../sideline-view/index.html index.html
```

The steps are in `build/tagger_steps.py` (the cut-down tagger), `build/teams_steps.py` (several teams and IndexedDB storage) and `build/oneoff_steps.py` (one-off games) and `build/quick_steps.py` (the quick start). Each step fails loudly if the piece of Sideline View it changes has moved, so you know what to fix in `build/tagger_steps.py`. After a rebuild, change `CACHE` in `sw.js` (for example `svtagger-v5` → `svtagger-v6`) so phones pick up the update.

## Files

| File | What it is |
|---|---|
| `index.html` | The app (built from Sideline View) |
| `sw.js`, `manifest.webmanifest`, `icons/` | Offline use and installing on phones |
| `voice/` | Offline voice recognition (Vosk) and its licences |
| `build/` | The build script that makes `index.html` from Sideline View |
| `netlify.toml`, `robots.txt` | Hosting settings |

## Extras only in the tagger

- **Two phones**: two people tag one game on two phones and join the tags up with a moving QR code (or a file), with no internet. Tags already on the phone are skipped, so it can be done at half time and again at full time. Code: `build/usp.js` (`pair*`), QR libraries in `libs/` (qrcode-generator, MIT; jsQR, Apache 2.0).
- **Scouting file** (`#scout`): a report on any team from every game tagged against them, across all teams on the phone. Print or save as PDF.
- **Tag from video**: open a match video on the device; the clock follows the video, tags keep their video time (`vt`, also in the CSV), and there are keyboard shortcuts.
- **Player cards**: a share image for each player in the Share an image window.
