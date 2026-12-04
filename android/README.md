# Android app

A [Trusted Web Activity](https://developer.chrome.com/docs/android/trusted-web-activity/)
wrapping <https://hexfield.thinks.lol/>. The app is a thin shell over the same
web instrument — it runs in Chrome, so Web MIDI, AudioWorklet and `setSinkId`
behave exactly as they do in the browser. There is no second code path to keep
in sync.

| | |
|---|---|
| Package | `lol.thinks.hexfield` |
| Version | `1.0.0` (versionCode 2) |
| Min / target SDK | 24 / 36 |
| Display | `standalone`, any orientation |
| Fallback | `customtabs` |

## Why a TWA and not a WebView

A Capacitor or plain WebView shell would replace Chrome with the system
WebView, where Web MIDI is unreliable — that is half of what this instrument
does. A TWA hands the page to real Chrome with no URL bar.

## Building

```sh
./android/build.sh
```

Inputs are `twa-manifest.json` (hand-written — do not run `bubblewrap init`,
which has an interactive prompt bug that swaps the keystore path and alias) and
`pty-autoanswer.py`, which answers Bubblewrap's confirm prompts through a pty so
the build is unattended. Output lands in `$HEXFIELD_TWA_DIR` (default
`~/hexfield-twa`), which is disposable: `app-release-signed.apk` and
`app-release-bundle.aab`.

Requires JDK 17, the Android SDK with build-tools, and `@bubblewrap/cli`.

## Signing

The keystore is **deliberately not in this repository**, under
`~/.android-keys/`:

- `hexfield-release.jks` — RSA 4096, alias `hexfield`, valid 10,000 days
- `credentials.txt` — store/key passwords, mode 600

The certificate SHA-256 is published at
<https://hexfield.thinks.lol/.well-known/assetlinks.json>. **That link is
load-bearing:** if the fingerprint and the signing certificate disagree, the app
still runs but opens with a browser URL bar instead of fullscreen. Re-sign with a
different key and you must update `assetlinks.json` in the same breath.

Losing this keystore means no further updates for anyone who installed the app —
Android only accepts an update signed by the same key. Treat it as the app's
identity, not a build artifact.

## Verifying a build

```sh
apksigner verify --verbose --print-certs app-release-signed.apk
aapt dump badging app-release-signed.apk | head -3
sha256sum app-release-signed.apk
```

Installing by hand (not from a store):

```sh
adb install app-release-signed.apk
```

or copy the APK to the device, open it, and allow installing from unknown
sources for the app you open it with.
