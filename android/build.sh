#!/usr/bin/env bash
# Build the Android app (a Trusted Web Activity wrapping hexfield.thinks.lol).
#
# Inputs live in this directory; the generated Gradle project is disposable and
# is built in a scratch directory outside the repository.
#
# Requires: JDK 17, Android SDK (platform 35+, build-tools), and
#   npm install -g @bubblewrap/cli
#
# The signing key is NOT in this repository. Its path and alias are read from
# twa-manifest.json; the passwords come from the environment, or from
# ~/.android-keys/credentials.txt if that file exists.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
build_dir="${HEXFIELD_TWA_DIR:-$HOME/hexfield-twa}"
creds="$HOME/.android-keys/credentials.txt"

export JAVA_HOME="${JAVA_HOME:-$HOME/.bubblewrap/jdk/jdk-home}"
export ANDROID_HOME="${ANDROID_HOME:-$HOME/android-sdk}"
export ANDROID_SDK_ROOT="$ANDROID_HOME"
export PATH="$JAVA_HOME/bin:$ANDROID_HOME/platform-tools:$ANDROID_HOME/cmdline-tools/latest/bin:$PATH"

if [ -f "$creds" ] && [ -z "${BUBBLEWRAP_KEYSTORE_PASSWORD:-}" ]; then
  # shellcheck disable=SC1090
  BUBBLEWRAP_KEYSTORE_PASSWORD="$(grep '^storepass=' "$creds" | cut -d= -f2)"
  BUBBLEWRAP_KEY_PASSWORD="$(grep '^keypass=' "$creds" | cut -d= -f2)"
  export BUBBLEWRAP_KEYSTORE_PASSWORD BUBBLEWRAP_KEY_PASSWORD
fi

mkdir -p "$build_dir"
cp "$here/twa-manifest.json" "$build_dir/"

# Bubblewrap has no --yes, and its prompts need a real terminal, so drive it
# through a pty that accepts the defaults.
cd "$build_dir"
exec python3 "$here/pty-autoanswer.py" -- bubblewrap build --skipPwaValidation
