# VIGILIA website

Jekyll website for the ERC Advanced Grant **VIGILIA**, published at https://www.erc-vigilia.eu.

## Keep the site up to date

1. Edit content files:
   - Home: `index.md`
   - People: `_data/people.yml`
   - News: `_posts/`
2. Commit and push to `main`. GitHub Pages deploys automatically via Actions
   (`.github/workflows/deploy-pages.yml`).

## Publications

- The list comes from UGent Biblio: every public record linked to the VIGILIA project
  (grant 101142229).
- `scripts/fetch_biblio_publications.py` fetches these records and writes
  `_data/publications.yml`, one entry per work: when Biblio has both a preprint and a
  published version, only the published version is shown. Do not edit that file by hand;
  it is overwritten on every run.
- The GitHub Action `.github/workflows/update-publications.yml` runs the script on the
  1st and the 15th of every month. If the list changed, it commits the file and redeploys
  the site. To run it now: Actions → "Update publications from UGent biblio" → Run
  workflow. Locally: `python3 scripts/fetch_biblio_publications.py`.
- To hide a record that is linked to VIGILIA in Biblio but should not be on the website,
  add its Biblio ID to `_data/publications_exclude.yml` and push. The ID is the code at the
  end of the record's Biblio address (`https://biblio.ugent.be/publication/<ID>`). The
  file explains the format.

### Teaser figures

- Each publication box shows a small figure on the right. The image lives in
  `assets/img/teasers/` and is named after the record's Biblio ID, e.g.
  `assets/img/teasers/01M4B5M5TZFGPZ5RXCDAJ4GJ9J.webp` (`.png` and `.jpg` also work).
  Because the name is the Biblio ID, the figures stay in place when the publication list is
  regenerated.
- New publications without a figure show `assets/img/teasers/placeholder.webp`. To add one,
  save a 3:2 image (e.g. 504x336 px, shown at 168x112) under the Biblio ID and push.
- The figures are shown on screens at least 1100 px wide; on narrower screens they are
  hidden so the boxes don't get taller.
