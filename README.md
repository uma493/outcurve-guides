# Outcurve guides: source files

The live site is on the `main` branch and is served at https://guides.outcurve.ai by GitHub Pages.

This branch holds the files that generate it:

- `build/pages_data.py`: the content of the generic guide pages
- `build/build.py`: the generator, the hand-built pages (hammams, Wannsee), and the home, about and FAQ pages
- `build/styles.css`: the site's styles
- `build/tomd.py`: exports each page as Markdown for review in Notion
- `build/md/`: those Markdown exports

To update the site: edit the content, run `python3 build/build.py`, and copy the output to `main`, keeping the `CNAME` and `.nojekyll` files.
