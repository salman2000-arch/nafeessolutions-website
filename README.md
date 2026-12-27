# Nafees Solutions website

Source for https://nafeessolutions.org, a static site with one shared theme.

## Edit content
All text, services and settings are in `src/content.json`.
- Show or hide a service: set its `"enabled"` to `true` or `false`.
- Add a service: copy an existing entry, give it a new `slug`, and set `"enabled": true`.
- Contact forms post to `form_endpoint` (Formspree). Inquiries are emailed to the address on the Formspree account, so no email address appears in the site's code.

## Build and preview locally
```
python3 src/build.py
python3 -m http.server -d docs 8000
```
Then open http://localhost:8000. No installs are needed: the build uses only the Python standard library, and the site loads no outside scripts, fonts or libraries.

## Publish
Every push to `main` runs `.github/workflows/deploy.yml`, which builds the site and publishes it to GitHub Pages. Dependabot checks the workflow's actions weekly.

## Security
- Strict Content-Security-Policy on every page: only the site's own files load, and forms post only to Formspree.
- No third-party scripts, trackers or fonts.
- Spam trap field on every form.
- HTTPS enforced through GitHub Pages.

## Brand files
`src/assets/img/`: `logo.svg` (full logo), `logo-white.svg` (for dark backgrounds), `logo-mark.svg` (icon only), `favicon.svg`.
