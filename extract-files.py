#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: The PixelOS Project
# SPDX-License-Identifier: Apache-2.0
#

import fnmatch
import re
from pathlib import Path

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import (
    lib_fixups,
)
from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)

namespace_imports = []


blob_fixups: blob_fixups_user_type = {
}  # fmt: skip

REPO_ROOT = Path(__file__).resolve().parent
COMMON_DIR = REPO_ROOT / 'common'
ANDROID_BP = COMMON_DIR / 'Android.bp'
PRODUCT_MK = COMMON_DIR / 'common-vendor.mk'
OPTIONAL_LIBS_FILE = REPO_ROOT / 'optional-libs.txt'

APEX_BP_PROPERTIES = {
    'com.google.android.extservices': {
        'overrides': ['com.android.extservices'],
        'apps': ['GoogleExtServices'],
    },
    'com.google.android.gmssystem.prodvic': {
        'apps': ['PrebuiltGmsCoreVic'],
        'product_specific': True,
    },
}


def _bp_value(value):
    if isinstance(value, bool):
        return 'true' if value else 'false'
    if isinstance(value, list):
        return '[' + ', '.join(f'"{v}"' for v in value) + ']'
    return f'"{value}"'


def inject_optional_uses_libs():
    if not OPTIONAL_LIBS_FILE.is_file() or not ANDROID_BP.is_file():
        return

    patterns = []
    for line in OPTIONAL_LIBS_FILE.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        apk_glob, _, rest = line.partition(';')
        m = re.search(r'LIBS=(.+)', rest)
        if not m:
            continue
        libs = ', '.join(f'"{lib.strip()}"' for lib in m.group(1).split(','))
        patterns.append((apk_glob.strip(), libs))

    def add_libs(match):
        apk_path = match.group(1)
        for apk_glob, libs in patterns:
            if fnmatch.fnmatchcase(apk_path, apk_glob):
                return f'{match.group(0)}\n    optional_uses_libs: [{libs}],'
        return match.group(0)

    bp = re.sub(r'apk: "proprietary/([^"]+)",', add_libs, ANDROID_BP.read_text())
    ANDROID_BP.write_text(bp)


def inject_apex_bp_properties():
    if not ANDROID_BP.is_file():
        return
    bp = ANDROID_BP.read_text()
    for module, props in APEX_BP_PROPERTIES.items():
        needle = f'name: "{module}",'
        extra = ''.join(f'\n    {k}: {_bp_value(v)},' for k, v in props.items())
        bp = bp.replace(needle, needle + extra, 1)
    ANDROID_BP.write_text(bp)


def append_overlays_include():
    if not PRODUCT_MK.is_file():
        return
    line = '\ninclude vendor/pixel/gms/common/overlays.mk\n'
    body = PRODUCT_MK.read_text()
    if 'overlays.mk' not in body:
        PRODUCT_MK.write_text(body.rstrip() + line)

module = ExtractUtilsModule(
    'common',
    'pixel/gms',
    device_rel_path='vendor/pixel/gms',
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    namespace_imports=namespace_imports,
    skip_main_proprietary_file=True,
)

module.add_proprietary_file('proprietary-files.txt')

if __name__ == '__main__':
    if not COMMON_DIR.is_dir():
        COMMON_DIR.mkdir()
    for _f in [
        COMMON_DIR / 'Android.bp',
        COMMON_DIR / 'Android.mk',
        COMMON_DIR / 'BoardConfigVendor.mk',
        COMMON_DIR / 'common-vendor.mk',
    ]:
        if not _f.exists():
            _f.touch()

    utils = ExtractUtils.device(module)
    utils.run()

    inject_optional_uses_libs()
    inject_apex_bp_properties()
    append_overlays_include()

