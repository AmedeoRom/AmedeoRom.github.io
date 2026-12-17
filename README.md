# amedeorom.github.io

My academic website. Text lives in plain files; GitHub builds and publishes it.

## First setup (once)
1. On GitHub, create a **public** repository named `AmedeoRom.github.io`, without any files.
2. Put this folder in it. Use GitHub Desktop or `git push`: dragging files into the browser
   can leave out the hidden `.github` folder, which holds the automation.

       git init -b main
       git add .
       git commit -m "First version of the website"
       git remote add origin https://github.com/AmedeoRom/AmedeoRom.github.io.git
       git push -u origin main

3. In the repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
4. In **Actions → Publish website**, press **Run workflow** (the first run may have failed
   because step 3 was not done yet). The site is then at https://amedeorom.github.io.

## Automatic publications (once)
1. Put your ORCID iD in `content/site.yml`.
2. Create a free account on https://ui.adsabs.harvard.edu and copy your API token
   (Account → Settings → API Token).
3. In the repository: **Settings → Secrets and variables → Actions → New repository secret**,
   name `ADS_TOKEN`. Never write the token in a file.
4. **Actions → Check ADS for new papers → Run workflow**. After that it runs every Monday.

Only papers that ADS links to your ORCID iD are found. If one is missing, claim it in ADS
(ORCID claiming) or add it to `data/publications_manual.yml`. After the first run, look over
the Publications page: hide wrong or duplicate entries with `data/publications_exclude.yml`.

## Everyday use
| To | Do this |
|---|---|
| Post an update | **Issues → New issue → New update for the website** (works on a phone) |
| Add a talk or poster | Add a line at the top of the list in `content/talks.yml` |
| Change text | Edit the files in `content/` |
| Add to the Experience diagram | Add an entry with start and end dates to `content/timeline.yml` |
| Add a student or course | `content/teaching.yml` |
| Fix a publication | Edit `data/publications_manual.yml` |
| Add your portrait | Upload `static/images/portrait.jpg` (upright, about 800 × 1000 pixels) |
| Replace your CV | Upload `static/cv.pdf`. **Remove your phone number and private email first:** the repository is public and keeps old versions |
| Add a research picture | Upload it to `static/images/`, then add `image:` and `alt:` to that block |

All of these can be done on github.com. Each saved change republishes the site within minutes.

## If something stops
- GitHub pauses scheduled jobs in a public repository after 60 days without activity.
  Open **Actions → Check ADS for new papers** and enable it again.
- A failed run is shown in **Actions**, usually with the file and line that has a typo.

## Preview on your computer
    pip install -r requirements.txt
    python build.py
Then open `dist/index.html`.
