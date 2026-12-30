# zrDroid minimal Google services

Native Android 17 ROM integration (checkout `vendor/pixel/gms`, `WITH_GMS` in the
existing buildbot). Based on the boot-tested PixelOS seventeen commit
`7feb3322ac4a0849f32d8b95e565e73cf6774a20`; upstream history is preserved.

Retains original GMS APEX, all twelve original external Dynamite payloads,
Play Store, GSF, Partner Setup, Android Auto Stub, Wellbeing, ASI and PCS.
GoogleExtServices and GoogleExtShared remain paired for this first minimal
profile: the actual full-build default classifier bound GoogleExtServices.
LineageSetupWizard and native browser/WebView, DocumentsUI, ModuleMetadata,
phone/contacts/SMS, keyboard, gallery and other AOSP/crDroid apps are restored.
No Google SetupWizard, extra Pixel services, AICore, Turbo or Google app suite.
The original two build-only APEX app module declarations in dummy-apps are retained; they are not additional installed APKs.

Preserves original APK/APEX definitions and signatures; original ASI C.0/PCS
bindings, ASI/PCS permissions and attention/rotation resources are retained.
Original offline speech models are retained with the existing ASI speech
service. Remove donor notification-listener defaults so device-specific
Glyph and crDroid native defaults are not overwritten. Retained managed-device
security policy and signer lists are not weakened. No new spoof or permission
enforcement change. Existing vendor/addons is unchanged.

FamilyLink and F-Droid 2.0.3 (IzzyOnDroid preconfigured) are unchanged imports
from zrDroid/vendor_gapps commit `6edf0389ff9d00dc1eb150ab88c6e41ecd715bdd`.
FamilyLink is ARM64; all three supported products have a primary ARM64 ABI
with optional secondary ARM. F-Droid retains all four original ABIs.
See docs/fdroid-release.json for F-Droid source, SHA-256 and signer.
F-Droid client source and GPL-3.0-or-later license: https://gitlab.com/fdroid/fdroidclient.

`proprietary-files.txt` and generated Soong/Make definitions are curated to match.
The curated overlay source is retained directly; extraction must not regenerate
unfiltered Pixel overlays or replace the prior profile's FamilyLink/F-Droid
imports. Use the existing extract-utils makefile regeneration on retained
artifacts, and review donor updates before importing. Git LFS is required for
the inherited large binaries. Do not rewrite upstream history.

Static review only; the boot-tested full donor is not proof of the trimmed build.
Device acceptance: verified boot/privapp enforcement, Play account and module
updates, Family Link, Wellbeing, Android Auto, ASI smart text selection,
attention and rotation, clipboard classification, PCS, setup wizard, Glyph,
native WebView and F-Droid repository visibility. No ROM build run here.
