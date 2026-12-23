# Contributing

You can suggest a correction, try an edit on your Mac, or offer a change to the shared poster. The GitHub parts of this guide apply once the project is published there.

## Suggest a correction

Open a GitHub issue. Copy the version line under the title, say which box or line you mean, and explain the change in everyday terms. Link the study, law or historical text if you have it. A question is welcome even without a source. [Open an issue](https://github.com/rgoerwit/cannabis-through-time/issues/new/choose)

## Edit and view the poster locally

1. **Start a branch.** `main` is the shared version. A branch is a separate line of work. Ask your assistant to make one, or run these commands one at a time.

   ```sh
   git switch main
   git pull --ff-only
   git switch -c feature/short-description
   ```

2. **Make the change.** Everything printed comes from the tables in `data/`. The [step-by-step guide](docs/architecture.md#add-an-entry-step-by-step) shows how to add an entry. Unchecked material goes through [research intake](docs/research-intake.md) first.
3. **Build and look.**

   ```sh
   make
   open build/cannabis-through-time.pdf
   ```

You can stop there for a private copy. To save the work in Git, run `make release` to refresh `poster/` and `data/reference/`, then `make check`. Review the changed files and commit the tables and artwork together.

## Share a change on GitHub

1. **Choose where to send your branch.** Use the project's repository if you have write access. Otherwise fork it and push to your fork. [GitHub guide to forks](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/working-with-forks)
2. **Push the branch.** Set your Git name and email first. GitHub's no-reply address keeps your personal one private. [Set your commit email](https://docs.github.com/en/account-and-profile/how-tos/email-preferences/setting-your-commit-email-address)
3. **Open a pull request** into `main`. Say what changed, why it belongs, and which sources you read.

| What you see | What to do |
| --- | --- |
| Your assistant asks to use the internet on the first build. | Allow it to download the Python packages, or use the [offline steps](README.md#build-offline). |
| A contribution from a fork shows **Awaiting approval**. | A maintainer looks at the change and approves running the checks. |
| A check fails, the branch falls behind, or a comment is open. | Fix it and push again, then reply to the comment. |

## Editorial and print review

- Confirm that each new entry meets an [inclusion test](docs/architecture.md#decide-what-earns-a-place) and that its source supports the exact wording. The automated checks cannot judge either one.
- Check that each link uses the right mark. Descent needs evidence of lineage.
- Inspect changed regions and the link key at print size.
- Keep entry IDs stable, and keep private notes, credentials and proofs out of tracked files. Look over the queued files before each commit.

## Print releases

A working proof carries a code made from its own artwork, so two copies can be compared. A print edition carries a tag.

1. Resolve every draft that `make` lists, including links and lineage cards. The build refuses to stamp a print edition that has one.
2. Add a section to [CHANGELOG.md](CHANGELOG.md) with the tag, such as `print-2027-03-01`. Use `-r2` for a second edition on one day.
3. Settle the sheet size with `DEFAULT_SIZE` in [src/content.py](src/content.py). A tag covers one size. Run `make`. Copy the full `Artwork SHA-256` into `PRINT_RELEASE_ARTWORK_SHA256` in [src/poster.py](src/poster.py), and set `PRINT_RELEASE_TAG`.
4. Run `make release` and `make check`. The tag should appear under the title and in the footer, with a link to that edition's PDF.
5. After merging, tag that commit on `main` and publish a GitHub release under the same tag with the exact PDF and SVG. Check that the printed link downloads the same file.

If the artwork changes later, the build goes back to a proof code and names the edition it was based on.

## Set up the GitHub repository

This is a one-time job for the owner. The local repo already names `https://github.com/rgoerwit/cannabis-through-time.git` as `origin`, but nothing has been created or pushed.

1. Review the files, including the background notes in `docs/`, which become public. Make the first commit.
2. Create an empty public repository named `cannabis-through-time`, with no README or license, and push `main`. Push before adding the ruleset, which would refuse an unsigned first commit.
3. Under **Settings → Rules → Rulesets**, add an active ruleset named **Protect main** for the default branch:
   - block deletion and force pushes, and require linear history and signed commits
   - require a pull request with one approval, including approval of the latest push, and dismiss approvals after new pushes
   - require resolved conversations, and allow squash and rebase merges
   - require the checks **Poster data and print files** and **Git history secret scan**, with the branch up to date
   - let repository admins bypass the rules. A sole maintainer cannot approve their own pull request.
4. Under **Settings → General**, turn on automatic deletion of merged branches.
5. Under **Settings → Advanced Security**, turn on Dependabot alerts, Dependabot security updates, secret scanning and push protection.
6. Under **Settings → Actions → General**, give workflows read-only permission, and do not let them approve pull requests.

Prefer squash merges. GitHub signs those commits, so they meet the signing rule.

Contribute only material you have the right to share under the [project licenses](LICENSES/README.md).
