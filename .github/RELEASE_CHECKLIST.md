# Release checklist

Keep source code and development history in PowerAcorn-Dev. This repository holds the project page and release documentation. Attach the tested installer and signed archives to a GitHub release. Never mirror the source branches or tag a development commit here.

## Prepare the build

- [ ] Record the version, exact source commit, build generation, test results and supported platforms. Confirm the generation is higher than previous builds accepted by the installer.
- [ ] Check the safety tests, security scans, reproducible builds and third-party distribution obligations. Resolve any critical security findings before release.
- [ ] Compare the candidate’s `THIRD-PARTY-NOTICES.txt` with the copy in this repository. Update the repository copy if dependencies changed. Keep the signed release files intact.
- [ ] Use the owner-approved release signer outside Git and CI. Keep the private key offline. Verify both Linux archives, the signed checksum list and the installer against trusted digests and the approved public key.
- [ ] Test a clean installation, upgrade, failed upgrade recovery and native NUT independence on isolated systems with simulated UPS data. Check that setup preserves existing NUT settings and that Preview stays local and Test connection cannot issue shutdown commands.
- [ ] Record exactly which hardware, operating systems and architectures were tested. Keep private logs, credentials and network details out of release assets.

- [ ] Check that the shared CycloneDX file matches both Linux builds. Include `poweracorn.cdx.json` in the signed checksum list and release assets.
- [ ] Verify GitHub provenance for both archives, the installer and SBOM against PowerAcorn-Dev and the signed application source revision. Link the source and verification guide from the release notes.

## Stage the same files here

- [ ] Create a **draft** release against a reviewed documentation commit. Keep the source revision in the signed build manifest. A published pre-release is visible to everyone with repository access.
- [ ] Attach only the verified installer, amd64 and arm64 archives, signed checksums, verification instructions, release terms and required third-party notices. Check that the installer uses version-specific release assets and needs no access to the source repository.
- [ ] Download the draft assets with a maintainer account and compare every file with the tested candidate. Verify installation from the downloaded files in isolation. Testers without draft access can test the identical candidate through the private testing channel.
- [ ] Review the project website in `index.html` and `site/`. Keep the install command in sync with this repository’s README and INSTALL.md. After a dashboard design change, [refresh the screenshots with Playwright](https://github.com/JustASquirrelinAround/PowerAcorn-Dev/blob/main/docs/TESTING.md#refresh-the-screenshots). The README and gallery share the same files. Open each screenshot, verify its caption and check for private information before replacing any images.
- [ ] Start the GitHub release notes with **What's new** and one or two short paragraphs about the main change. Put any safety warning up front. The website shows the first two paragraphs or up to three opening bullets. Use **Improvements**, **Bug fixes**, **Known issues** and **Installation and updates** as headings where relevant. Use plain paragraphs, lists, bold, inline code, fenced code blocks and HTTPS links so the full notes read well on the site.
- [ ] Check that the notes cover supported systems, upgrade steps, limitations, native shutdown checks and recovery instructions. Label GitHub’s automatic source archives as documentation only.
- [ ] If a file changes, repeat verification and testing before requesting approval.
- [ ] Compare `install.sh` on the release repository’s main branch with the output of `packaging/public-installer.sh` in Dev. Verify the pinned key against the release signer. Only publish once all signed files are available together.

## Publish website changes

Edit the guide content in `.github/guides/`. To add a guide, create a matching HTML fragment with a section ID and heading for each topic, register it in `PAGES` in `build.py`, and add its link to the shared navigation in `index.html`. After editing the homepage or guides, run `python3 .github/guides/build.py` and commit the generated pages and sitemap. Run `python3 .github/guides/build.py --check` to check for stale files. Test the links, screenshots, theme switch and both installation commands’ Copy buttons in the preview.

The website workflow checks generated HTML, sitemap dates, commands and local links on site changes. Run `python3 .github/guides/test_site.py` to repeat the offline checks. Keep device instructions in INSTALL.md and the dashboard policy in SECURITY.md. A guide can include a section up to the next heading with `{{INSTALL:Heading text}}` or `{{SECURITY:Heading text}}`. Rebuild after changing either source. Commit the updated `.github/guides/lastmod.json` with the sitemap. Its dates only change for pages whose generated HTML changed.

Keep instructions and safety warnings above any technical reference. End a manual section with a single `<details>` block for material that should stay in the manual. When replacing screenshots, check the desktop and phone crops in both themes. Adjust the rectangles in `SCREENS` in `.github/guides/build.py` if the controls moved.

Check that the branch preview sends `X-Robots-Tag: noindex` and production does not. The public website allows Cloudflare Web Analytics. Keep third-party scripts out of the installed dashboard.

Cloudflare Workers serves [the project website](https://poweracorn.justasquirrelinaround.com/) from the root of `main`, using `wrangler.jsonc`. `.assetsignore` lists repository files that stay off the site, and `_headers` sets the security headers. Other branches get preview builds. When the website changes, check the branch preview, including the gallery, Copy button and theme toggle, then fast-forward `main` to the reviewed commit. Check the Cloudflare deployment and the public URL. If the inline theme script in `index.html` changes, update its hash in `_headers`. Publishing the website does not publish a new PowerAcorn release.

## Publish the release

- [ ] Review repository history, metadata and screenshots for private information. Confirm a working private vulnerability reporting channel, supported versions, release terms and a trusted way to verify the signing key.
- [ ] Obtain explicit owner approval for the version and artifacts. Changing repository visibility requires a separate decision.
- [ ] Once the repository and release are public, run the one-line command in `INSTALL.md` with `bash -s -- --verify-only` on amd64 and arm64 without credentials. Check that it selects the expected release.
- [ ] Refresh the offline release highlights with `python3 .github/guides/build.py --refresh-releases` after publishing or editing a public release. Review and commit the updated snapshot, homepage, release guide and sitemap files through the website preview process. Check both lists with JavaScript disabled. Drafts stay out of the snapshot. Until the first stable release, it uses the five newest betas. Once a stable build ships it follows the stable channel.
- [ ] After publication, check the release notes on the site in a fresh tab. Confirm the default release matches the installer and beta builds are labeled. Verify the download links and signatures with ordinary reader access. Check the download links, signing key fingerprint and installation steps in the user guide. Keep version-specific changes in the release notes.
