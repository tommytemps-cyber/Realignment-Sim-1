# Commissioner's Desk: deploy to GitHub Pages

The whole site is **one file: `index.html`** (data included). No build step needed.

## Publish (about 5 minutes)
1. On GitHub: **New repository** (public), e.g. `commissioners-desk`.
2. **Add file > Upload files**: upload `index.html` (you can also upload `template.html`,
   `build_site.py` and this README so the project is reproducible). Commit.
3. **Settings > Pages**: Source = *Deploy from a branch*, Branch = `main`, folder `/ (root)`. Save.
4. After about a minute the site is live at `https://<your-username>.github.io/commissioners-desk/`.

## Add the Chatling chatbot
Open `index.html` in a text editor, scroll to the bottom, and paste your Chatling
**Website Widget** code (Chatling > Deploy > Website Widget > Manage) right under the
comment that says `CHATLING CHATBOT`, just above `</body>`. Re-upload `index.html`.
If you edit `template.html` instead, the chatbot survives future rebuilds.

## Rebuild after changing the data
If you re-run scripts 07c or 14 (new weights, new rivalry research):
```
pip install pandas
python build_site.py "C:/Users/tommy/OneDrive/Desktop/CFB Data Folder"
```
This regenerates `index.html` from `template.html` and your CSVs.

## What's graded
Rivalries 40% (share of rivalry value kept in-conference), travel 30% (average
distance between conference mates), parity 30% (average spread of Team Value within
each league), minus size penalties. Scales are anchored to real alignments (2026 map
= C-, 1995 = B). Full explanation: the "How grading works" button on the site.
