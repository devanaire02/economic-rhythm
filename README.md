# The Economic Rhythm

An AAI Research Intelligence macro dashboard. FRED data refreshes itself every morning. The page itself never needs editing.

## What's in this folder

| File | What it does |
| --- | --- |
| `index.html` | The page: five tabs (The indicators, The rhythm, Rhymes, If this then that, Earnings). It opens on The indicators and loads `data.json` from the same folder. Fonts are built in, so it makes no other outside requests. |
| `data.json` | All the data, rebuilt by the refresh job four times a day. |
| `economic-rhythm-standalone.html` | One file with the data inside it. Double-click it to open it offline or email it. It's current as of the last refresh. |
| `pipeline/build.py` | Pulls every series from FRED plus the long-run S&P 500 file, computes the indicators, and writes the two files above. |
| `pipeline/content.py` | All the words: indicator explanations, chapters, events, rhymes and their hover notes, a line on each recession, if-then signals and dated analyst notes. |
| `pipeline/pack.py`, `pipeline/preview.py` | Pack the words the way the page reads them; preview edited notes without a data download. |
| `tests/check.cjs` | Offline check of a built page (see below). |
| `.github/workflows/refresh.yml` | Runs the build four times a day, and right after a change to the notes or the page is merged. |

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

- **Automatic, four times a day:** every number, chart and status ("Flashing / Worth watching / Quiet"), the signal board, the lead times in "the usual order before a recession", the "Today" lines in If this, then that, and each indicator's "Where it stands now."
- **Fact lines, also automatic:** the sentences under each reading that put it in context, worked out from the data on every refresh: which way it moved, "highest since…", this year's payroll average, the Fed's moves in the past 12 months, the curve's range, oil's year-ago comparison, the S&P 500 against its peak. Their code is the `CTX` block in `index.html`.
- **"Today's setup" lists:** each item in "Echoes of the past / What's different" shows only while the data supports it (oil up sharply, the curve still positive, layoffs still low and so on), so an item drops off by itself when it stops being true.
- **Dated analyst notes:** the "why" behind the numbers (events, drivers, revisions), one or two sentences per topic, plus new event pins. They live in `pipeline/content.py`, with the date at the top (`NOTE_DATE`). The page shows each note with its date and adds "may be out of date" once the data is more than 45 days newer than the note.
- **Signal cut-offs:** every "Flashing" and "Worth watching" line sits in one block near the top of the script in `index.html` (look for `Signal rules`). The Detail view shows each rule in words.
- **Rhymes hover cards and recession stories:** hovering a Rhymes dot shows one hand-written line on what happened (`RHYME_NOTES` in `content.py`) plus figures worked out from the data: the signal's most extreme reading, the S&P 500 over the next 12 months, and when a recession began. On Earnings, hovering the chart shows any month, and each grey recession band lifts and opens a drawer with one hand-written line on its cause (`RECESSION_NOTES`) and computed figures: the S&P 500's fall and recovery, earnings, the price-to-earnings ratio and unemployment. A new dot or recession gets its computed figures straight away; its hand-written line stays empty until one is added.

## Monthly notes draft

On the 16th of each month (after the CPI release), a Claude task in the cloud reads the latest data and news, rewrites the analyst notes in `pipeline/content.py`, checks the result with the tools below, and opens a pull request titled "Analyst notes for <month>". Nothing changes on the site until you merge it: in the GitHub app or on github.com, open the pull request, read the before-and-after list, and tap **Merge**. Merging rebuilds the page within a few minutes. To skip a month, close the pull request instead.

The task never merges, never pushes to `main` and never changes anything but `content.py`. Its instructions live in the scheduled task itself (Claude's scheduled tasks, "Economic Rhythm: monthly notes draft").

## Checking a change to the notes or the page

    python3 pipeline/preview.py /tmp/er-preview.html     # repacks content.py onto today's data.json; no download
    node tests/check.cjs /tmp/er-preview.html            # offline check at 1720x1440 and 1366x768

The check steps every tab and Present beat, opens every indicator, signal, Rhymes hover card and recession drawer, prints every note and fact line, and fails on a page error, an outside request, "undefined"/"NaN", banned wording (will, should, need, must, Fidelity, PWM) or a text box that overflows. It needs Playwright (on the Mac, set `NODE_PATH` to a folder whose `node_modules` has it).

## Presenting

The rhythm, Rhymes, Earnings and The indicators each have a **Present** button that steps through the tab a beat at a time, with a caption for each beat. → / Space / Page Down go forward, ← / Page Up go back, and F or Esc jumps to the full view. Presentation clickers work too. On Earnings and The indicators, pressing → starts presenting. If this, then that shows all four panels for a signal at once; → and ← move from one signal to the next.

## Data notes

- **S&P 500 prices and earnings** come from Robert Shiller's long-run monthly dataset, through a public mirror on GitHub. FRED's own S&P 500 series covers only 10 years and needs S&P's permission to republish.
- **BLS never collected October 2025 CPI** because of the government shutdown. The page fills that month with an estimate and marks the affected 12-month rates as "est."
- **Revisions:** the whole history is pulled fresh each run, so payroll, GDP and seasonal revisions flow in automatically.
- **Before showing clients,** have compliance review it. It's framed as historical context, not forecasts or recommendations.

This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis.
