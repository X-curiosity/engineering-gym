The static site uses hash routes for the library, saved puzzles, progress and weekly practice. Keep seed.json in order because bookmarks use row numbers. Local storage holds preferences, solved dates and IDs. No account or analytics.

Run `node --check site/app.js` and `python3 -m unittest discover -s scripts`. Run `python3 scripts/weekly.py` to append the current UTC week once. Only numeric inputs from fixed endpoints enter the templates. If a feed changes, check Actions and rerun after repair. GitHub Pages deploys only site/ via Actions. Revert a bad set in Git.
