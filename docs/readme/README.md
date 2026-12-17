# README maintenance

- `locales.yml` lists the twelve localized README files, their display labels, and hero images.
- `release.yml` is the single source for the displayed release tag, application version, artifact names, supported release platforms, and browser file limit.
- `sync_release.py` updates only the bounded release block in reviewed pages. It does not translate prose.

## Updating the repository homepage

Keep the release tag, download names, examples and platform notes in sync
across all 12 pages. GitHub displays the README from `main`. Publishing
a tag or deploying Pages leaves that file unchanged.

1. Compare `release.yml` with the published release and use the same tag in
   each direct asset link. Verify the CLI, model setup and browser limits
   against the shipped version.
2. Run `python docs/readme/sync_release.py` for the release blocks, then
   update the localized text, table of contents and links.
3. Run `python scripts/check_readme_quality.py`,
   `python scripts/check_screenshot_quality.py` and
   `python scripts/check_release_versions.py`.
4. After the update reaches `main`, check the rendered homepage and the
   repository About text, topics and website separately.
