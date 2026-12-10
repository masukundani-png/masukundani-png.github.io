# Khumbulani Lindani Masuku: Portfolio

Single-page static site in plain HTML and CSS. No build step.

Live address: https://masukundani-png.github.io/

## Files
- `index.html`: content
- `styles.css`: styling

## Updating
- **CV:** replace `Khumbulani_Masuku_CV.pdf`. Keep it a public version without referees, phone numbers, ID details or date of birth.
- **Screenshots:** add images to an `images/` folder, then replace a placeholder `<div>` with `<img src="images/name.png" alt="Description">`. Remove all names, student numbers and other personal data first.

## Publishing with GitHub CLI
```
gh repo create masukundani-png.github.io --public --source=. --remote=origin --push
```
For a repository named `username.github.io`, Pages publishes from `main` (root). Check under Settings, then Pages.
