# Maintaining the profile

The README works directly on GitHub. Edit the introduction, links and toolkit outside the two profile markers. The refresh script replaces only the marked block and numbered cards plus the two activity images. Descriptive project copy in `scripts/refresh.py` is keyed by stable public repository IDs. Update that copy when project scope changes.

## Local checks

Use Python 3.11 or later from the repository root. No packages are required.

```sh
python -B -m unittest discover -s scripts
python -B scripts/art.py
```

The second command regenerates the SVG hero, still frame and icons. The animated SVG uses native SVG animation. Reduced-motion sources and accessible text are included. An unsupported animation leaves the base artwork visible.

For a portable animation, install Pillow and resvg-py in a local Python environment and run `python scripts/preview_gif.py hero.gif`. This optional export uses 200 frames and a 16-second loop. The scheduled workflow never installs rendering dependencies.

With a GitHub token in the environment, run `python -B scripts/refresh.py`. Use the Actions token for publication. A personal token with private access can change the contribution totals you see locally. Never commit credentials.

## Refresh behaviour

The workflow runs at minute 17 every six hours UTC on the default branch. Once present there, it can also be run from Actions on a selected branch. It needs contents write access and pushes only if the generated output changes. Branch protection can prevent the push. The workflow has no push trigger. A failed API request, partial GraphQL result or invalid calendar stops the run before publication.

GraphQL supplies public pins, followers and GitHub’s contribution calendar. REST supplies public repositories, including metadata and last update dates. Cards show pins in GitHub order followed by the two newest other public projects. Archived, private and duplicate cards and the profile itself are excluded. GitHub's primary language may reflect generated files or the frontend of a Python project.

Account counts cover public owned repositories, including archives. Languages count repositories by primary language, excluding this profile and missing values. The dashboard shows the top four. Streaks are limited to the displayed calendar and allow today to be unfinished. Column heights use square-root scaling against the busiest day. Public contribution totals follow GitHub visibility settings and can include anonymized activity. No private names or private events are requested.

The initial snapshot uses GitHub's public calendar and public search for authored commits, PRs and submitted reviews. Subsequent runs use the contribution collection for all three. These definitions can yield different totals. Automated commits use the GitHub Actions bot identity.

To roll back, revert the profile change in Git. The preceding README and workflow are in the parent commit.

