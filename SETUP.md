# Setup & Maintenance — Developer Canvas V4

This repository powers the compact, GitHub-native profile README for **Vishesh Khandal** (`VisheshKhandal/VisheshKhandal`). Activity graphs, pinned repositories, and contribution stats are intentionally left to GitHub's native profile UI so the README stays concise and free of duplication.

## Repository Structure

```text
README.md                        # Compact profile README (5 sections)
SETUP.md                         # Maintenance guide (this file)
assets/
  banners/                       # Split-composition hero with 3D </> artwork (dark + light)
  projects/                      # Conceptual illustrations for Upwrite & DSA Club (dark + light)
  icons/                         # Official Devicon & Simple Icons SVGs + ATTRIBUTION.md
scripts/
  generate_v4_assets.py          # Generates hero, Upwrite & DSA Club SVGs
  download_icons.py              # Re-downloads official technology icons locally
  verify_repo.py                 # Validates SVGs, README hygiene, links & unused assets
```

## Optional Links to Add Later

LinkedIn, LeetCode, and a contact email were not listed on your public GitHub profile or indexed search results, so no unverified URLs were invented. Add them to the link row below the hero in `README.md` once confirmed:

- LinkedIn: `https://www.linkedin.com/in/<HANDLE>/`
- LeetCode: `https://leetcode.com/u/<USERNAME>/`
- Contact: `mailto:<EMAIL>`

## Local Regeneration & Validation

All scripts use only the **Python 3 standard library**:

```powershell
python scripts/generate_v4_assets.py
python scripts/download_icons.py
python scripts/verify_repo.py
```
