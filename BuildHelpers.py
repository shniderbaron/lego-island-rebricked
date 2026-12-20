"""Build both hidden engine variants used by BuildWorld.py and lineup.py.

Run 'py -3 BuildHelpers.py --check' to validate source anchors in memory.
Run 'py -3 BuildHelpers.py' to compile into distribution/LocalBuilder.
The Windows build reuses compile.cmd and its vendored dependencies in a
temporary workspace. It leaves the playable engine and release/ untouched.
The helpers need no game assets at compile time. Run them only via the
importer, which supplies a private working directory and the user's data.
"""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent
APP = "ISLE/isleapp.cpp"
OMNI = "LEGO1/lego/legoomni/src/"
INPUT = OMNI + "input/legoinputmanager.cpp"
VIDEO = OMNI + "video/legovideomanager.cpp"
VIEW = "miniwin/src/d3drm/d3drmviewport.cpp"
GPU = "miniwin/src/d3drm/backends/sdl3gpu/renderer.cpp"


def snippet(name):
    return (BASE / "helpers" / (name + ".inl")).read_text(encoding="ascii").strip()


def patches(source, portrait):
    # Treat existing C++ comments as opaque bytes. Some files mix encodings.
    files = {
        path: (source / path).read_bytes().replace(b"\r\n", b"\n").decode("latin-1")
        for path in (APP, INPUT, VIDEO, VIEW, GPU)
    }

    def replace(path, old, new):
        if files[path].count(old) != 1:
            raise ValueError(f"{path} requires exactly one match for {old!r}")
        files[path] = files[path].replace(old, new)

    def insert(path, anchor, code):
        replace(path, anchor, anchor + "\n" + code + "\n")

    # Run the native input loop without moving the user's cursor.
    hidden = "SDL_SetBooleanProperty(props,SDL_PROP_WINDOW_CREATE_HIDDEN_BOOLEAN,true);"
    replace(APP, "if (s_verifyEngine) {\n        " + hidden, "{\n        " + hidden)
    replace(APP, "PadFrame(now, m_cursorSensitivity);", "")
    replace(APP, "if (PadEvent(event)) return SDL_APP_CONTINUE;",
            """if (event->type == SDL_EVENT_GAMEPAD_AXIS_MOTION ||
            event->type == SDL_EVENT_GAMEPAD_BUTTON_DOWN ||
            event->type == SDL_EVENT_GAMEPAD_BUTTON_UP) return SDL_APP_CONTINUE;""")
    replace(INPUT, "m_keyboardState = SDL_GetKeyboardState(NULL);",
            "static bool quiet[SDL_SCANCODE_COUNT] = {};\n    m_keyboardState = quiet;")
    insert(APP, "nextTick += period;", snippet("BuildSession"))
    replace(VIDEO, "if (m_drawCursor) {", "if (false && m_drawCursor) {")
    insert(VIEW, "#include <functional>", "#include <cstdio>")
    camera = snippet("BuildCamera")
    if portrait:
        camera = "#define RB_PORTRAIT\n" + camera + "\n#undef RB_PORTRAIT"
    insert(VIEW, "ComputeFrameWorldMatrix(m_camera, cameraWorld);", camera)

    if portrait:
        # Use the per-frame camera from lineup.py in place of the intro flyby.
        fly = "if(fly) {\n\t\tstatic std::vector<float> sequence;"
        replace(VIEW, fly, """if (fly && SDL_GetNumberProperty(SDL_GetGlobalProperties(), "film.run", 0)) {
        memcpy(saved, m_projectionMatrix, sizeof(saved));
        const float n = .055f, f = 1100.f;
        m_projectionMatrix[2][2] = f / (f-n);
        m_projectionMatrix[3][2] = -n * m_projectionMatrix[2][2];
        m_renderer->SetProjection(m_projectionMatrix, n, f);
    } else """ + fly)
        # Reuse the renderer's resolved framebuffer download, replacing only
        # the F12 trigger and PNG writer with the local portrait stream.
        replace(GPU, 'if (SDL_GetBooleanProperty(SDL_GetGlobalProperties(), "isle.capture", false)) {',
                'if (SDL_GetNumberProperty(SDL_GetGlobalProperties(), "take", 0) > 0) {')
        start = files[GPU].index("SDL_Surface* image = SDL_CreateSurfaceFrom(m_width,m_height,")
        end = files[GPU].index("SDL_UnmapGPUTransferBuffer(m_device,m_downloadBuffer);", start)
        replace(GPU, files[GPU][start:end], snippet("PortraitFrame") + "\n                ")
    else:
        insert(VIDEO, "#include <stdio.h>", snippet("BakeRig"))
        anchor = "m_3dManager->Render(0.0);\n            if(distant)"
        replace(VIDEO, anchor, "PrepareCast();\n            " + anchor)
        guard = 'if (sunPass && (appearance.color.a!=255 || SDL_strstr(appearance.paint,"water"))) continue;'
        replace(VIEW, guard, snippet("WorldSurvey") + "\n                    " + guard)
        insert(GPU, "#include <cstring>", "#include <cstdio>")
        insert(GPU, "if(!meshId && m_meshs.empty())return;", snippet("MeshSurvey"))

    return {path: code.encode("latin-1") for path, code in files.items()}


def build(source, variants, output):
    if os.name != "nt":
        raise SystemExit("Use Windows and the same C++ toolchain as compile.cmd.")
    with TemporaryDirectory(prefix="rb-tools-") as temp:
        root = Path(temp)
        stage = root / "isle-portable"
        skip = shutil.ignore_patterns(".git", "__pycache__")
        shutil.copytree(source, stage, ignore=skip)
        for name in ("SDL", "iniparser", "libweaver"):
            shutil.copytree(source.parent / name, root / name, ignore=skip)
        shutil.copyfile(source.parent / "compile.cmd", root / "compile.cmd")
        previous = {}
        for name, changes in variants.items():
            for rel, data in changes.items():
                if previous.get(rel) != data:
                    (stage / rel).write_bytes(data)
            previous = changes
            print("Compiling", name, flush=True)
            subprocess.run(["cmd.exe", "/d", "/c", "compile.cmd"], cwd=root, check=True)
            folder = root / "artifacts" / name
            folder.mkdir(parents=True)
            for filename in ("isle.exe", "lego1.dll", "SDL3.dll"):
                target = "qa.exe" if filename == "isle.exe" else filename
                shutil.copyfile(root / "release" / filename, folder / target)
        # Do not publish half a pair if the second compile fails.
        shutil.copytree(root / "artifacts" / "LocalBuilder", output, dirs_exist_ok=True)
    print("Helpers written to", output)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source", type=Path, default=BASE / "isle-portable")
    cli.add_argument("--out", type=Path, default=BASE / "distribution" / "LocalBuilder")
    cli.add_argument("--check", action="store_true", help="Check both source variants without building")
    args = cli.parse_args()
    variants = {
        "LocalBuilder": patches(args.source, False),
        "LocalBuilder/PortraitLens": patches(args.source, True),
    }
    if args.check:
        print("Both helper patches match. No compile or runtime test was performed.")
    else:
        build(args.source.resolve(), variants, args.out.resolve())


if __name__ == "__main__":
    main()

