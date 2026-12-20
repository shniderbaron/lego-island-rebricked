# Building the Windows preview

The repository root is the working directory. The supported build target for this snapshot is Windows x64 with the Direct3D 12 backend. Some upstream platform code remains in the port. Other platform builds have not been packaged or tested here.

## Toolchain

- Install Visual Studio or Visual Studio Build Tools with Desktop development with C++, an x64 compiler and Windows SDK. Include the CMake tools and Ninja. Use CMake 3.25 or newer.
- Install Python 3.13 x64 for development. The shipped Windows runtime is assembled separately.
- Keep .NET Framework 4.8 available. Packaging uses the Windows Framework64 C# compiler.
- Use a short writable checkout path. The local tools make a temporary source tree for the two capture variants. A neutral checkout and temporary path avoid embedding your personal path in compiler diagnostics.

## Build

Run in an x64 developer command prompt. Each command must succeed before continuing.

```bat
set REBRICKED_JOBS=8
compile.cmd configure
py -3.13 BuildHelpers.py --check
py -3.13 BuildHelpers.py
py -3.13 distribution\Windows.py --out out --cache downloads
```

The first command after the job setting configures the vendored port and builds isle.exe, lego1.dll and SDL3.dll under release. The helper build creates two variants under distribution/LocalBuilder using the same source plus helpers/*.inl. The command with --check only verifies source insertion points. The Windows packager downloads a hash-pinned CPython runtime, NumPy and Pillow on a cache miss, builds Setup.exe, stages a clean Windows directory and writes Re-Bricked-Windows-x64.zip with a file manifest. Use a **new output folder** for each package. The --engine and --helpers options accept separate native build directories.

Generated GPU headers are checked in. To change the HLSL, install the x64 Windows SDK with DXC, run `py -3.13 compile_shaders.py` from the repository root, then rebuild the engine and both helper variants.

## Test a private installation

Extract the Windows ZIP into an empty writable folder. Run Setup.exe and select your own full copy. The importer checks 46 local files. BuildWorld.py runs two hidden engine passes, prepares scenery, photographs the cast in the renderer and builds scene packs. The opening audio is read from the local INTRO.SI stream.

You can run the same stages separately in PowerShell from a freshly extracted copy. The first check should exit 3 before import. Import, the subsequent check and build should exit 0. A repeat import into an existing installation should exit 2.

```powershell
Start-Process .\Setup.exe -ArgumentList '--check' -Wait -PassThru | Select-Object ExitCode
Start-Process .\Setup.exe -ArgumentList '--import "D:\Games\IslandDisc"' -Wait -PassThru | Select-Object ExitCode
Start-Process .\Setup.exe -ArgumentList '--check' -Wait -PassThru | Select-Object ExitCode
Start-Process .\Setup.exe -ArgumentList '--build-world' -Wait -PassThru | Select-Object ExitCode
```

Replace the sample path with your local ISO or disc folder. Use the **ExitCode** printed by Start-Process. Build.log records the process results. Run the read-only scene validator with the installed runtime, supplying the actual path to this source tree.

```powershell
.\Runtime\python.exe -I -B C:\src\rebricked\tests\verify_packs.py .\Engine --rides
.\Runtime\python.exe -I -B C:\src\rebricked\tests\verify_garage.py .\GameData
```

The validator checks binary headers, sizes, finite coordinates, triangle indices, texture references, track ranges and camera bases. It cannot judge visual fidelity or game progression. Open the game, check the sound through the brick animation, publisher movie and island flight, register a player and test an activity before sharing a build.

From an x64 developer prompt at the repository root, build and run the standalone vector math tests with `cl /std:c++17 /EHsc /O2 /Iisle-portable\3rdparty\vec tests\vec-test.cpp && vec-test.exe`.

To test gamepad input and dashboard targeting after compiling the engine, run the following from the same x64 developer prompt.

```bat
cl /nologo /std:c++17 /EHsc /ISDL/include /Iisle-portable/miniwin/include /Iisle-portable/LEGO1/lego/legoomni/include/actions /Fe:release/controller_aim.exe /Fo:release/controller_aim.obj tests/controller_aim.cpp release/_deps/sdl3-build/SDL3.lib
release\controller_aim.exe
```

## Publishing changes

Distribute the clean packager output with matching source and notices. Never ZIP an installed copy. Keep generated packs, native captures, game streams, personal logs, saves and original media out of commits. The public snapshot targets the playable restoration. The edited trailer, video production setup and original game are separate.
