# Code, dependencies and media

RE-BRICKED v0.1.0 is a modified Windows fan port by Shniderbaron. Changes for this preview include the renderer, world construction, camera and controls, sound playback, packaging, local import and setup. New RE-BRICKED code is released under GNU GPL version 3. The complete combined program is distributed on GPLv3 terms. Existing modules keep their own notices.

| Component | Terms and source |
| --- | --- |
| isle-portable, including miniwin | [Upstream](https://github.com/isledecomp/isle-portable), modified for RE-BRICKED. [LGPLv3 notice](isle-portable/LICENSE) |
| libweaver | [GPLv3](libweaver/LICENSE), built from the libweaver directory |
| SDL | [zlib license](SDL/LICENSE.txt), with component notices in the source tree |
| iniparser | [MIT](iniparser/LICENSE) |
| miniaudio | [Public domain or MIT No Attribution](isle-portable/3rdparty/miniaudio/LICENSE) |
| libsmacker | [LGPL 2.1](isle-portable/3rdparty/libsmacker/COPYING) |
| Vector operations | Independent implementation in isle-portable/3rdparty/vec/vec.h, GPLv3 |

The Windows package includes the upstream embeddable CPython distribution, NumPy and Pillow. Their license texts and bundled-library notices accompany the runtime in Runtime, including the distribution metadata directories. See [Python](https://www.python.org/), [NumPy](https://numpy.org/) and [Pillow](https://python-pillow.org/). Versioned downloads and SHA-256 digests are recorded in distribution/Windows.py. The Windows SDK, Visual Studio tools, CMake and Ninja are build prerequisites.

The Windows package includes the project license and component license copies. Matching source and build instructions are available from [the v0.1.0 source tree](https://github.com/shniderbaron/lego-island-rebricked/tree/v0.1.0) and the source archives on the same release page. You can rebuild the engine and its local libraries together and replace the resulting files in your own copy.

The player supplies the original game. The code licenses do not cover retail files, imported data, music, characters, marks or artwork. The separate gallery and media kit illustrate this project and do not grant rights to game assets. This is a free, independent fan restoration. LEGO® is a trademark of the LEGO Group of companies which does not sponsor, authorize or endorse this project.
