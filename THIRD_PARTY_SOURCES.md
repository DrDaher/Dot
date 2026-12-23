# Third-Party Source References

## .dot v0.1.0

The application is licensed under the MIT License.
Third-party components retain their respective licenses.

## Qt 6.12.1

| Component | Upstream repository | Tag |
|---|---|---|
| Qt Base | https://github.com/qt/qtbase | v6.12.1 |
| Qt SVG | https://github.com/qt/qtsvg | v6.12.1 |
| Qt Image Formats | https://github.com/qt/qtimageformats | v6.12.1 |
| PySide6 and Shiboken6 | https://code.qt.io/pyside/pyside-setup.git | v6.12.1 |

## Other components

| Component | Upstream repository | Version |
|---|---|---|
| Python | https://github.com/python/cpython | 3.14.2 |
| Pygments | https://github.com/pygments/pygments | 2.21.0 |
| OpenSSL | https://github.com/openssl/openssl | 3.0.18 |
| Zstandard | https://github.com/facebook/zstd | 1.5.7 |
| py2app | https://github.com/ronaldoussoren/py2app | 0.28.10 |

## Build configuration

- Platform: macOS ARM64
- Python runtime: 3.14.2
- Qt: 6.12.1
- PySide6 Essentials: 6.12.1
- Shiboken6: 6.12.1
- Qt linking: shared (dynamic)
- Qt compiler: Apple LLVM 17.0.0

Application build configuration and bundle optimization scripts
are available in the .dot source repository.

Third-party license texts and collected upstream attribution
records are provided in the licenses directory.

## LGPL library replacement and modification

.dot uses dynamically linked Qt, PySide6 and Shiboken6 libraries.

Users may modify or replace these libraries with compatible
versions under the terms of the applicable LGPL license.

No additional restrictions are imposed on reverse engineering
for debugging modifications to LGPL-covered libraries.

The bundled Qt and PySide6 libraries are located under:

    Dot.app/Contents/Resources/lib/python3.14/PySide6/

Shiboken6 is located under:

    Dot.app/Contents/Resources/lib/python3.14/shiboken6/

After replacing compatible libraries, users may need to
reapply an ad-hoc signature:

    codesign --force --deep --sign - Dot.app

The application can also be rebuilt from its MIT-licensed
source code using the supplied requirements and setup.py.

## License documentation

The licenses directory contains applicable license texts
and upstream attribution records. Some records cover
components that are not included in the optimized bundle.

The MIT license governing .dot does not supersede the
licenses governing third-party components.

## Official source distribution locations

Qt source archives:
https://download.qt.io/archive/qt/6.12/6.12.1/

Qt for Python source releases:
https://download.qt.io/official_releases/QtForPython/

The version-specific upstream Git references listed above
provide additional source retrieval locations.

The .dot project uses upstream binary wheels and does not
intentionally modify the Qt, PySide6 or Shiboken6 source code.
Bundle optimization removes unused components.

Application source code, dependency versions and packaging
scripts are available at:
https://github.com/DrDaher/Dot
