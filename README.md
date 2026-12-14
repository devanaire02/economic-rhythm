# The Economic Rhythm

An AAI Research Intelligence macro dashboard. FRED data refreshes itself every morning. The page itself never needs editing.

## What's in this folder

| File | What it does |
| --- | --- |
| `index.html` | The page: five tabs (The rhythm, Rhymes, If this then that, Earnings, The indicators). It loads `data.json` from the same folder. Fonts are built in, so it makes no other outside requests. |
| `data.json` | All the data, rebuilt every morning by the refresh job. |
| `economic-rhythm-standalone.html` | One file with the data inside it. Double-click it to open it offline or email it. It's current as of the last refresh. |
| `pipeline/build.py` | Pulls every series from FRED plus the long-run S&P 500 file, computes the indicators, and writes the two files above. |
| `pipeline/content.py` | All the words: indicator explanations, chapters, events, rhymes, if-then signals and dated analyst notes. |
| `.github/workflows/refresh.yml` | The daily schedule that runs the build. |

## One-time setup (about 10 minutes, on your Mac)

1. **GitHub account.** Sign up free at github.com, using a personal email.
2. **New repository.** Click **+ → New repository** and name it `economic-rhythm`. Make it **Public**, because free GitHub Pages hosting needs a public repo. The data and code are public information; your FRED key stays private (step 4).
3. **Upload the files.** In the new repo, choose **Add file → Upload files** and drag in everything from this folder.
   - Finder hides the `.github` folder. Press **Cmd + Shift + .** to show it, then drag it in too.
   - Or skip dragging it: choose **Add file → Create new file**, type `.github/workflows/refresh.yml` as the name, and paste in that file's contents.
4. **FRED key (free, optional but recommended).**
   - Create an account at fredaccount.stlouisfed.org and request an API key.
   - In the repo, go to **Settings → Secrets and variables → Actions → New repository secret**. Name it `FRED_API_KEY` and paste the key.
   - Without a key, the job falls back to FRED's keyless download, which also works.
5. **Turn on the website.** Go to **Settings → Pages**, set **Source** to "Deploy from a branch," pick **main** and **/ (root)**, and click **Save**. Your link appears there within a minute or two: `https://<your-username>.github.io/economic-rhythm/`
6. **First refresh.** Go to the **Actions** tab, enable workflows if GitHub asks, open **Refresh data** and click **Run workflow**. After that, it runs on its own every morning and again on weekday mornings after the 7:30 a.m. Central release window.
7. **Work PC.** Open the link from step 5. Nothing is installed or signed into there.

## What updates on its own and what doesn't

- **Automatic:** every number, chart and status ("Flashing / Worth watching / Quiet"), the signal board, the lead times in "the usual order before a recession", the "Today" lines in If this, then that, and each indicator's "Where it stands now."
- **Dated analyst notes:** the per-topic notes, the "Echoes of the past / What's different" lists and new event pins. They live in `pipeline/content.py`, with the date at the top (`NOTE_DATE`). The page always shows a note with its date and adds "may be out of date" once the data is more than 45 days newer than the note. When the story changes, ask Claude to refresh them, then upload the new `content.py`.
- **Signal cut-offs:** every "Flashing" and "Worth watching" line sits in one block near the top of the script in `index.html` (look for `Signal rules`). The Detail view shows each rule in words.

## Presenting

The rhythm, Rhymes, Earnings and The indicators each have a **Present** button that steps through the tab a beat at a time, with a caption for each beat. → / Space / Page Down go forward, ← / Page Up go back, and F or Esc jumps to the full view. Presentation clickers work too. On Earnings and The indicators, pressing → starts presenting. If this, then that steps the same way on its own.

## Data notes

- **S&P 500 prices and earnings** come from Robert Shiller's long-run monthly dataset, through a public mirror on GitHub. FRED's own S&P 500 series covers only 10 years and needs S&P's permission to republish.
- **BLS never collected October 2025 CPI** because of the government shutdown. The page fills that month with an estimate and marks the affected 12-month rates as "est."
- **Revisions:** the whole history is pulled fresh each run, so payroll, GDP and seasonal revisions flow in automatically.
- **Before showing clients,** have compliance review it. It's framed as historical context, not forecasts or recommendations.

This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis.
