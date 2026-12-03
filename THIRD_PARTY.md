# Third-party components

- vendor/viewer: mdx-m3-viewer 5.13.0 source from this workspace, MIT. Copyright Chananya Freiman. License included. Local fixes cover empty animation references, LAYR v26 length, MAT_ v20 layout, effect-only geometry, constant-color layers, blend modes, bool uniforms, finite preview lighting/specular calculations, official vertex stride/offsets with optional BGRA colors, and individual mesh batch submission for shared transparent mesh/particle ordering.
- schemas/structures.xml: m3addon community layout definitions, GPL-2.0-or-later; license included in schemas/LICENSE. Semantics corrections are separate.
- gl-matrix: MIT; events browser shim: MIT. Included in the frontend bundle.
- PySide6 / Qt: LGPL/GPL/commercial upstream licenses. Distributed as shared libraries by PyInstaller; preserve upstream notices and licenses.
- Pillow: HPND; PyInstaller: GPL with bootloader distribution exception.
- The reference catalog identifies assets by their in-game names and paths. Game assets are excluded from both source and binary releases.
- The Windows build uses Qt and PySide6 6.10.1 as replaceable shared libraries. License texts are in `licenses/Qt/`. Upstream source and third-party notices are available from the [Qt 6.10.1 source archive](https://download.qt.io/archive/qt/6.10/6.10.1/single/) and the [Qt for Python source archive](https://download.qt.io/official_releases/QtForPython/pyside6/).

All project-specific Python/JavaScript and modifications are provided as source. Project-specific code may be used under GPL-2.0-or-later; third-party components retain their original licenses.
