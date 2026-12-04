# Deployment record

Where Hexfield lives and how it got there. Completed 2026-11-26.

## Live

| | |
| --- | --- |
| Canonical | **<https://hexfield.thinks.lol/>** |
| Serving | GitHub Pages, branch `main`, path `/`, `CNAME` file in this repo |
| HTTPS | Enforced; Let's Encrypt cert issued by GitHub Pages, auto-renewing |
| DNS | Cloudflare: `CNAME hexfield → thinks-lol.github.io`, **DNS only** (grey cloud) |
| Repo | <https://github.com/thinks-lol/hexfield> |
| Mirror | <https://hypervolu.me/~erik/hexfield/> — point-in-time copy, not a deploy |

`thinks.lol` is a blog and stays one. The instrument has its own hostname
instead of a path inside a blog's dated archive, because it is something you
play rather than something you read.

## Checklist — all done

- [x] Independent repo, documented and tested (32 tests)
- [x] `CNAME` file committed: `hexfield.thinks.lol`
- [x] GitHub Pages enabled, source `main` at `/`
- [x] Cloudflare `CNAME` added, DNS-only
- [x] Certificate provisioned (see note below)
- [x] `https_enforced: true`
- [x] Verified on the custom domain: canvas renders, Sound connects at 44 kHz,
      a three-voice chord reads back `F♯ · B♭ · D`, 53 EDO relabels both axes to
      `+9 → +31 ↗ +22 ↖`, manifest served as `application/manifest+json`,
      console clean
- [x] Removed from the blog (`thinks-lol/thinks.lol`): submodule, the
      `publish-hexfield` step, the README section. `thinks.lol/hexfield/` is now
      404 and absent from the sitemap; the nav is `Start. About. RSS.`

## Certificate provisioning took a nudge

After the DNS record went in, GitHub sat with no certificate object at all for
about half an hour — `https_certificate: null`, still serving the `*.github.io`
wildcard, `https://` failing with a name mismatch. DNS was demonstrably correct
(Google's resolvers returned the right CNAME at TTL 300) and the Pages site was
`built`, so this was GitHub never *starting* issuance, not a DNS problem.

Neither re-saving the config nor triggering `POST /pages/builds` helped. What
worked was cycling the custom domain: remove it, then re-add it, which forces a
fresh certificate request. That was done twice, effectively simultaneously — from
the command line:

```sh
gh api -X PUT repos/thinks-lol/hexfield/pages -f 'cname=' -f 'source[branch]=main' -f 'source[path]=/'
gh api -X PUT repos/thinks-lol/hexfield/pages -f 'cname=hexfield.thinks.lol' -f 'source[branch]=main' -f 'source[path]=/'
```

and from the GitHub web UI (which commits a delete and re-create of the `CNAME`
file, `5b03dfc` / `5ec6f66`). The state flipped to `approved` within seconds and
the certificate was serving shortly after.

Lesson: when GitHub has no certificate object at all, cycling the custom domain
is the first thing to try, not the last. Waiting is only correct once the state
says something like `pending`.

## Removing it from the blog — how it was done

In `thinks-lol/thinks.lol`:

- dropped the `hexfield` submodule and `.gitmodules`
- removed `HEXFIELD_FILES` and the `publish-hexfield` target from `Makefile`,
  plus its `$(MAKE) publish-hexfield` lines — the file is byte-identical to its
  pre-hexfield state again
- dropped the Hexfield section from `README.md`

The instrument was kept on the blog as a working URL until the custom domain had
a valid certificate, so there was never a window where neither worked.

## Keep this

`baseURL = "https://thinks.lol/"` in the blog's `config/_default/hugo.toml` must
stay set. It was commented out; with current Hugo (0.170) every absolute link and
the sitemap otherwise resolve to `https://example.org/`. The live site had been
built by Hugo 0.142.0, so this would only have shown up on the next rebuild — an
ordinary deploy would have quietly broken the blog.

## Notes

- A "Hexfield" entry in the blog's main navigation was removed earlier. It was
  wrong for the blog's voice and is not coming back.
- Licence still unchosen.
- Not done: no service worker, so the instrument needs a network round-trip each
  launch and cannot be played offline. Icons are a single SVG; Chromium prefers
  real 192 px and 512 px icons plus a maskable one for install.
