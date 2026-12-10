# designbold.ca

Portfolio site for Ben Orbach, landscape architecture.

The site is plain HTML and CSS built from simple content files, so there is nothing to install except Python 3.

## Add a project
1. Copy a folder in `content/projects/`, for example `04-victoria-road`, and rename it, e.g. `05-new-project`.
   The number at the front sets the order on the homepage.
2. Put the images in its `images/` folder. Export JPGs about 2000 px wide (drawings up to 2400 px).
   The main image must be called `hero.jpg` (or change `hero.src`).
3. Edit `project.json`: title, subtitle, tag, summary (homepage card), intro, facts, and the
   figures in each section. Each figure has a `size`: `full`, `half`, `third` or `two-thirds`,
   and `"fit": "contain"` for drawings that must not be cropped.
4. Run `python3 build.py` and commit.

## Remove or hide a project
Delete its folder in `content/projects/`, or add `"hidden": true` to its `project.json`, then run `python3 build.py`.

## Technical drawing and Sketchbook
These live in `content/collections/` and work the same way. They show as the two tiles under the projects.

## Contact details, about text and PDFs
Edit `content/site.json`. The resume and portfolio PDFs are in `files/`. Replace them with the same file names.

## Preview locally
    python3 build.py
    python3 -m http.server
Then open http://localhost:8000.

## Files
- `build.py`: writes `index.html` and `work/<project>/index.html` from `content/`
- `templates/`: the homepage contour map (hero) and the About background
- `assets/css/site.css`, `assets/js/site.js`: styles and the water-level slider
- `CNAME`: keeps the site on designbold.ca when published with GitHub Pages
