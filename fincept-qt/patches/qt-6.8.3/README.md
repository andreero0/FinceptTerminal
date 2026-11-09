# Qt 6.8.3 macOS accessibility ownership backport

This series repairs the runtime ownership path implicated by Fincept's recorded Mac crashes. It preserves accessibility and the Qt 6.8.3 application pin. A passing build alone does not establish that the crashes are repaired; the baseline/patched Cocoa regression and application checks are required.

## Upstream changes and attribution

Apply both patches in order:

1. [Qt 6.8 commit 0ee6ee5362d914ce97f70db31436056e1cea33e1](https://github.com/qt/qtbase/commit/0ee6ee5362d914ce97f70db31436056e1cea33e1), the branch backport of [b1ed5f656f064e553b33752f8e87d2f5b9553e38](https://github.com/qt/qtbase/commit/b1ed5f656f064e553b33752f8e87d2f5b9553e38), fixes QTBUG-134784. The cache takes and releases its own native-object references. Cocoa construction balances its allocation; invalidation no longer releases itself.
2. [Qt commit 8148c48deb8e4345bacb797cb75c011df6f797fa](https://github.com/qt/qtbase/commit/8148c48deb8e4345bacb797cb75c011df6f797fa), fixes QTBUG-149612, correcting the first change. Native-element teardown must not delete interfaces owned by the Qt accessibility cache and item view. This is the final merged fix, not the earlier proposed pair of parent-ownership guards. The upstream test is included. Only its hunk locations and slot-declaration context were adapted to the shorter 6.8.3 test file; production hunks and the test body are unchanged.

Upstream author, reviewer, commit and license attribution remain in the patches. Qt source SPDX/license headers are unchanged. `series.json` pins the source archive, patches, and before/after hashes for every touched file. The coordinated series also retains upstream's iOS call-site adjustment for its shared private API, although the Fincept runtime build targets macOS.

## Apply and verify

Download/extract the [official Qt GitHub v6.8.3 tag archive](https://codeload.github.com/qt/qtbase/tar.gz/refs/tags/v6.8.3), saved as `qtbase-v6.8.3.tar.gz`, into an isolated build directory. It extracts to `qtbase-6.8.3`. This specific archive’s SHA-256 must be `cea5c8f2c20d9cbd684f8a402721e63b87a2886e906f6ec7e0f7e1ff69c83206`. From `fincept-qt`, with the extracted folder at `build/qt-accessibility/qtbase-6.8.3`:

```sh
python3 patches/qt-6.8.3/apply.py --source build/qt-accessibility/qtbase-6.8.3 --check
python3 patches/qt-6.8.3/apply.py --source build/qt-accessibility/qtbase-6.8.3 --apply
python3 patches/qt-6.8.3/apply.py --source build/qt-accessibility/qtbase-6.8.3 --verify
```

The script verifies the entire series in a temporary staging directory before changing source files. It refuses modified, partly patched, symlinked, or mismatched input files. Reapplying the exact final series is a verified no-op. It does not download, build, install, alter the existing Qt kit, or touch app/user data. Interrupted source replacement fails closed on the next check; recover using a fresh verified archive extraction.

## Coordinated runtime and regression requirements

Build **QtGui and the Cocoa platform plugin together** from this patched tree and matching Qt configuration. The private `QAccessibleCache::insertElement` contract changes from `void` to `bool` and now owns a reference; swapping only the plugin against the old QtGui is incorrect. Keep the original kit intact. Stage/sign a separate self-contained Fincept app with the matched runtime, then verify loaded image UUIDs and dependency paths before testing. Limit build concurrency to two.

Use synthetic data with no model/account/network calls. The native fixture must exercise table/list cell materialization, selection, reset, row/column changes and destruction while autorelease pools drain. Assert selected-child content and interface liveness, not just survival. The included upstream `tableViewSelectionAfterModelChange` resolves a selected cell, changes row count, and checks the same selected value through the native AX API. Fincept-specific validation should also cover transcript model reset and Settings table refresh/teardown with accessibility still enabled.

The recorded 2026-11-09 crashes use Qt 6.8.3 image UUIDs matching the installed kit. Earlier crashes end in Cocoa element/array deallocation; the 07:00:47 crash follows transcript model reset into `QAccessibleCache::removeAccessibleElement`. This supports the ownership diagnosis but is not, by itself, patched-runtime proof. Report before/after fixture results and any remaining failures before proposing installation.
