# Developer Canvas V4 — Setup & Configuration

This repository renders the GitHub profile README for **Vishesh Khandal** (`VisheshKhandal/VisheshKhandal`) using a GitHub-native layout, custom animated SVGs (dark and light variants), locally vendored authentic technology logos, and automated GitHub Actions updates.

---

## 1. Repository Structure

```text
README.md                          # GitHub-native profile README
SETUP.md                           # Setup & configuration guide (this file)
assets/
  banners/                         # Split-composition hero with 3D </> artwork (dark + light)
  projects/                        # Alternating conceptual illustrations for Upwrite & DSA Club (dark + light)
  animations/                      # Activity snapshot & soft-coral contribution snake (dark + light)
  icons/                           # Official Devicon & Simple Icons SVGs + ATTRIBUTION.md
scripts/
  generate_v4_assets.py            # Generates hero, Upwrite & DSA Club SVGs
  generate_activity.py             # Fetches live GitHub data & generates activity/snake SVGs
  download_icons.py                # Re-downloads official technology icons locally
  verify_repo.py                   # Checks XML, forbidden phrases, unused assets, workflow SHAs & alt text
.github/
  workflows/
    update-assets.yml              # Scheduled + manual regeneration publishing to `output` branch
```

---

## 2. Remaining Optional Links to Configure

LinkedIn, LeetCode, and a contact email were not listed on your public GitHub profile or indexed search results, so no unverified URLs were invented. Once confirmed, add them to the compact links row right below the hero (and optionally the footer) in `README.md`:

- **LinkedIn**: `https://www.linkedin.com/in/<HANDLE>/`
- **LeetCode**: `https://leetcode.com/u/<USERNAME>/`
- **Contact**: `mailto:<EMAIL>`

---

## 3. Enabling Automated Activity Updates (`output` branch)

No custom repository secrets or personal access tokens are required. The workflow uses GitHub's built-in `GITHUB_TOKEN` with minimal permissions (`contents: read` globally, `contents: write` only on the publish job).

1. Review and push this repository to `main`.
2. Verify **Settings → Actions → General → Workflow permissions** allows read/write access for workflows.
3. Run **Actions → Update Dynamic Profile Assets → Run workflow** once to create the `output` branch.
4. Daily updates run automatically at `06:00 UTC`, publishing:
   - `activity-dark.svg` / `activity-light.svg`
   - `snake-dark.svg` / `snake-light.svg` (`Platane/snk/svg-only`, soft coral snake + muted green cells)

### Switching `README.md` to live `output` URLs

To guarantee zero broken images locally and immediately after pushing `main`, `README.md` currently points to `./assets/animations/...`. After running the workflow once, update those two `<picture>` blocks to:

```text
https://raw.githubusercontent.com/VisheshKhandal/VisheshKhandal/output/snake-dark.svg
https://raw.githubusercontent.com/VisheshKhandal/VisheshKhandal/output/snake-light.svg
https://raw.githubusercontent.com/VisheshKhandal/VisheshKhandal/output/activity-dark.svg
https://raw.githubusercontent.com/VisheshKhandal/VisheshKhandal/output/activity-light.svg
```

### Pinned GitHub Actions

- `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1` (`v7.0.1`)
- `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (`v7.1.0`)
- `Platane/snk/svg-only@d8f6715049803e982ee5ff501b6b9b7d5deeb09b` (`v3.5.0`)

---

## 4. Local Regeneration & Validation

All scripts use only the **Python 3 standard library**:

```powershell
python scripts/generate_v4_assets.py
python scripts/generate_activity.py --username VisheshKhandal --out-dir assets/animations --include-snake
python scripts/download_icons.py
python scripts/verify_repo.py
```

If calling locally without `GITHUB_TOKEN`, remember GitHub's unauthenticated REST API allows 60 requests/hour.
