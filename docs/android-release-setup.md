# BreakwingG+ Android releases

The Android release workflow runs on eligible pushes to `main` and manual dispatches on `main`. Each build publishes `BreakwingG+-v<number>-release.apk` to [this repository's releases](https://github.com/zukito1411/Breakwing-Original/releases). The workflow run number determines the Android version. Keep previous releases and tags available.

BreakwingG+ uses `com.zukito.spaceimpactdefender3d.gplus`. It installs alongside Breakwing and has independent saves. Its media packs come from the `android-3d-assets-v2` release in `Breakwing-Original`. This workflow only publishes to GitHub.

## Signing and updates

Keep the existing GitHub Actions secrets in this repository.

- `GPLUS_KEYSTORE_BASE64` holds the Base64-encoded PKCS#12 keystore with alias `breakwing-gplus`.
- `GPLUS_KEYSTORE_PASSWORD` unlocks both the keystore and its key.

The release job restores the keystore for the signing step, checks its public certificate, signs the APK and removes the temporary keystore. Before publication it verifies the APK signature, package name and launcher label. The public SHA-256 certificate fingerprint is `ad2d1700cdbce2259d6c8c8f2ea6d9a04ea807b4365b44da3555100d229ad3a3`.

Keep the same signing key for every update. If either secret is missing, recover the original credentials before releasing again. Never commit signing material, print it in logs or upload it as a release asset.

## Verification

Run `python3 scripts/test-3d-android-identity.py`, `npm run build` and `python3 scripts/test-android-asset-packaging.py --built-assets` before publishing. The release workflow also checks the uploaded APK digest against the locally signed file.
