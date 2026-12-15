# Lisan Hasnain's portfolio

The source of https://lisan-hasnain-786.github.io/ : six static pages about my work in digital accessibility.

## Editing

Page text lives in `build.py`, and styles in `styles.css`. Don't edit the `.html` files by hand. After a change:

    python3 build.py

Then commit and push. GitHub Pages publishes the `main` branch.

## Accessibility

Built to WCAG 2.2 AA: landmarks, one `h1` per page, a skip link, breadcrumbs, visible focus, light and dark themes,
reflow at 320 pixels and a full transcript for the video. The YouTube captions are automatic and have not been corrected.

## Contact form

Set `FORM_KEY` in `build.py` to a [Web3Forms](https://web3forms.com) access key, then rebuild. The form appears at the
end of the home page. Leave it empty to hide the form.
