# The People's Business

Source for a free website that teaches Texans how local government works, what their rights are and how to get a problem fixed. It has 39 guides with 406 answers, a page for each of the 254 Texas counties with the people who hold office from January 1, 2027, a free legal help page, a problem finder, 12 tools plus printable worksheets, 26 letters, 8 short courses, a glossary and a library of official documents.

The site is plain HTML, CSS and JavaScript. It has no database, no accounts, no trackers and no paid services. You need only Python 3 to build it.

## See it on your computer

    python3 build.py --preview

Then open `dist-preview/index.html`.

## Change something

| To change | Edit |
|---|---|
| Name, tagline, web address, contact email, review dates | `config.json` |
| A guide or an answer | `content/guides/` |
| The box at the top of each guide | `content/guide-notes.txt` |
| Courses, glossary | `content/paths.txt`, `content/glossary.txt` |
| Letters, tax rates | `builder/data.py` |
| The problem finder | `scripts/make_problems.py`, then run it |
| Names of county officers | `data/priority-officeholders.json`, then run `python3 scripts/import_officeholders.py` |
| Legal aid groups and the counties they serve | `data/legal-aid.json` |
| County offices, city halls, documents | `data/priority-offices.json`, `data/cities.json`, `data/documents.json` |
| Look and layout | `static/site.css`, `builder/` |

After any change, run the build and the checks:

    python3 build.py
    python3 scripts/validate.py
    cd tests && npm ci && npx playwright install chromium && cd ..
    node tests/site.test.mjs

## Before you publish

Publishing is a human decision. Nothing in this repository puts the site online by itself.

1. The address is `texasgovernmentguide.github.io` and the email is `texasgovernmentguide@proton.me`. Both are in `config.json`. Send that mailbox a test message.
2. Read the policy pages under About and confirm they are still true.
3. Run the weekly upkeep workflow once by hand. It tests every outside link.
4. No attorney has reviewed the guides, and the site says so. If one does, update the "What we have checked" page.

## Publish on GitHub Pages

1. Create a GitHub account or organization named `texasgovernmentguide`. Make a public repository in it named `texasgovernmentguide.github.io` and put these files there. In GitHub, open Settings, then Pages, and set Source to GitHub Actions.
2. Push. The **Check** workflow builds the site and runs the tests. It does not publish.
3. When it passes, open Actions, choose **Publish to GitHub Pages**, press Run workflow and type `PUBLISH`.

If you do not want to use workflows, build the site and upload what is inside `dist/` to the branch that serves the site. For your own domain, add a file named `CNAME` that holds the domain to `dist/` after you build. The build leaves an existing `CNAME` alone.

### Send people from the old address

`python3 build.py --old-site` makes a folder of small pages that forward each old link to this site.

To undo a release, run the Publish workflow again from the last good commit.

## Read next

- [Handbook](docs/handbook.md): how to write, check sources, add a county, handle reports and keep the site current.
- [Architecture and data](docs/architecture.md): how the build works, and what each data field means.
- [Release report](docs/release-report.md): what moved from the old site, what was tested and what is not finished.
- [Address map](docs/url-map.md): each old address and where it goes now.

Never put tips, evidence or private notes in this repository. It is public.
