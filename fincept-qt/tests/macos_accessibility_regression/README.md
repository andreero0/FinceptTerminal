# Native macOS accessibility regression fixture

This standalone test loads the real Qt6.8.3 Cocoa plugin, queries actual `QMacAccessibilityElement` objects and the real Qt accessible interfaces, and performs model reset, removal and widget teardown. It checks cell content and selection, not only process survival. It makes no model, network, account or cross-process accessibility calls, and does not change system accessibility settings.

The Objective-C declarations are declarations of methods implemented by the loaded Qt plugin, not substitute implementations. Process-local activation of the real Cocoa `QPlatformAccessibility` instance ensures native model-change delivery is exercised; no accessibility update handler is replaced. Do not replace Cocoa with an offscreen platform or install a mock accessibility update handler.

Configure this folder separately with the pinned Qt installation in `CMAKE_PREFIX_PATH`. Build with `cmake --build <build-dir> -j2`. Run `run_isolated.py --binary <build-dir>/fincept_ax_regression --output-dir <fresh-log-dir> --expect baseline-failure` for the existing runtime. Use the same fixture with `--expect pass` for a corrected runtime. Optional `--framework-dir` and `--platform-plugin-dir` select a staged matched runtime for that child process only.

Each scenario has a40-second deadline and runs in its own process group; timeout cleanup terminates only that group. Logs and a JSON summary are preserved. A baseline configuration failure does not count as reproducing the ownership crash. A native signal must be checked against its crash stack before claiming the same failure. Never use this harness against the installed Fincept process.
