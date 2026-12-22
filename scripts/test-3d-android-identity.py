"""Keep G+ separate from the standard Breakwing app, signing key and media."""

import re
from pathlib import Path
from struct import unpack

ROOT = Path(__file__).resolve().parent.parent
APP_ID = "com.zukito.spaceimpactdefender3d.gplus"
APP_NAME = "BreakwingG+"
MEDIA_URL = "https://github.com/zukito1411/Breakwing-Original/releases/download/android-3d-assets-v2/"

def source(name: str) -> str:
    return (ROOT / name).read_text(encoding="utf-8")

capacitor = source("capacitor.config.ts")
gradle = source("android/app/build.gradle")
labels = source("android/app/src/main/res/values/strings.xml")
native_assets = source("android/app/src/main/java/com/zukito/spaceimpactdefender/GameAssetStore.java")
packager = source("scripts/package-android-assets.py")
workflow = source(".github/workflows/android-release.yml")
verify = source(".github/workflows/verify.yml")

assert f"appId: '{APP_ID}'" in capacitor
assert f"appName: '{APP_NAME}'" in capacitor
assert f'applicationId "{APP_ID}"' in gradle
assert "BreakwingG+-${variant.name}.apk" in gradle
assert f'<string name="app_name">{APP_NAME}</string>' in labels
assert f'<string name="package_name">{APP_ID}</string>' in labels
assert f'<string name="custom_url_scheme">{APP_ID}</string>' in labels
assert f'<string name="title_activity_main">{APP_NAME}</string>' in labels
assert "secrets.GPLUS_KEYSTORE_BASE64" in workflow
assert "secrets.GPLUS_KEYSTORE_PASSWORD" in workflow
assert 'INSTALLED_CERT: "ad2d1700cdbce2259d6c8c8f2ea6d9a04ea807b4365b44da3555100d229ad3a3"' in workflow
assert '"$EXPECTED_CERT" != "$INSTALLED_CERT"' in workflow
assert '"$ACTUAL_CERT" != "$INSTALLED_CERT"' in workflow
assert 'keytool -genkeypair' not in workflow
for density, side in [('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)]:
    for suffix, size in [('', side), ('_round', side), ('_foreground', side * 9 // 4)]:
        icon = ROOT / f'android/app/src/main/res/mipmap-{density}/ic_launcher{suffix}.png'
        header = icon.read_bytes()[:24]
        assert header.startswith(b'\x89PNG') and unpack('>II', header[16:24]) == (size, size), icon
# The publisher may add a new version and missing media, never prune history.
release_actions = set(re.findall(r'\bgh release ([a-z-]+)', workflow))
assert release_actions <= {"create", "download", "list", "upload", "view"}, release_actions
assert "--clobber" not in workflow
assert "--cleanup-tag" not in workflow
assert MEDIA_URL in native_assets
assert "Breakwing-Original/releases/download/{RELEASE}/" in packager
assert 'RELEASE = "android-3d-assets-v2"' in packager
assert '"game-assets-v1"' in native_assets  # Keep installed, hash-addressed media across release tags.
assert "BreakwingG+-release.apk" in workflow
assert "BreakwingG+-release.apk" in verify
assert 'TAG="android-3d-v${GITHUB_RUN_NUMBER}"' in workflow
assert f"package: name='{APP_ID}'" in workflow and f"package: name='{APP_ID}'" in verify
assert f"application-label:'{APP_NAME}'" in workflow
assert "    branches:\n      - main\n    paths:" in workflow
assert "if: github.ref == 'refs/heads/main'" in workflow
assert "nightly" not in workflow.lower()
assert 'BreakwingG+-v${GITHUB_RUN_NUMBER}-release.apk' in workflow
assert 'BreakwingG+ Android 1.0.${GITHUB_RUN_NUMBER}' in workflow
assert "publish-itch-android:" not in workflow
assert "VAULT_TAG" not in workflow
assert "space-defenders-impact/releases/" not in native_assets
print("Verified BreakwingG+ Android ID, certificate guard, icons, media host and APK release")
