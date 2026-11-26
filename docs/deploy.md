# Deployment — in progress

Where Hexfield is going, and what is left to do. Updated 2026-11-13.

## Target

| | |
| --- | --- |
| Hostname | **`hexfield.thinks.lol`** — own hostname, root URL, no subpath |
| Repo | <https://github.com/thinks-lol/hexfield> |
| Serving | GitHub Pages, branch `main`, path `/`, `CNAME` file in the repo |
| Blog | `thinks.lol` stays a plain Hugo blog — the instrument is *not* part of it |

The instrument is an evergreen thing you play, not an essay, so it gets its own
namespace instead of a path inside the blog's dated archive. Same domain, own
slot.

## Blocked on: one DNS record

`thinks.lol` DNS lives on **Cloudflare** (`yichun` / `kinsley.ns.cloudflare.com`).

| Type | Name | Target | Proxy |
| --- | --- | --- | --- |
| `CNAME` | `hexfield` | `thinks-lol.github.io` | **DNS only** (grey cloud) |

Grey cloud is required — Cloudflare proxying interferes with GitHub's certificate
provisioning. This is the only step that needs the account holder; everything
else is scripted.

## Done

- [x] Independent repo, documented and tested (32 tests) — `thinks-lol/hexfield`
- [x] `CNAME` file committed: `hexfield.thinks.lol` (`e640e6d`)
- [x] GitHub Pages enabled on the repo, source `main` at `/`, `cname` set, `status: built`

## To do once the record exists

- [ ] Confirm resolution: `getent hosts hexfield.thinks.lol`
- [ ] Confirm TLS, then wait for GitHub to provision (can take minutes to hours;
      see `living.codes/https-watch.sh` for a watcher that polls the certificate)
- [ ] Enforce HTTPS:
      `gh api -X PUT repos/thinks-lol/hexfield/pages --input - <<<'{"cname":"hexfield.thinks.lol","source":{"branch":"main","path":"/"},"https_enforced":true}'`
- [ ] Verify the app on the custom domain: canvas paints, Sound connects, a
      three-voice chord reads back, alternate tuning relabels both axes
- [ ] Remove the instrument from the blog (see below)
- [ ] Check the `<loc>` entries in `https://thinks.lol/sitemap.xml` no longer list
      `/hexfield/`

## Removing it from the blog

Until this is done, `https://thinks.lol/hexfield/` keeps working — that redundancy
is deliberate, so there is no dead URL during the move.

In `thinks-lol/thinks.lol`:

- [ ] `git rm hexfield` and delete `.gitmodules` (drops the submodule)
- [ ] Remove `HEXFIELD_FILES` and the `publish-hexfield` target from `Makefile`,
      and its `$(MAKE) publish-hexfield` lines from `build` and `prod_build`
- [ ] Drop the Hexfield section from `README.md`, keeping the `baseURL` note —
      that fix is independent and must stay
- [ ] Push to `main`, wait for the deploy, confirm `/hexfield` is gone and the
      nav is `Start. About. RSS.`

Also keep: `baseURL = "https://thinks.lol/"` in `config/_default/hugo.toml`.
It was commented out, and with current Hugo (0.170) every absolute link and the
sitemap otherwise resolve to `https://example.org/`. The live site was built by
Hugo 0.142.0, so this only breaks on rebuild — i.e. on your next deploy.

## Notes

- The nav link ("Hexfield" between Start and About) was removed in `9661cb0`;
  it was wrong for the blog's voice. The instrument should not appear in the
  blog's navigation at all.
- Nothing here is irreversible: the blog changes are plain commits that can be
  reverted, and the Pages custom domain can be cleared with
  `gh api -X DELETE repos/thinks-lol/hexfield/pages`.
- Licence still unchosen.
