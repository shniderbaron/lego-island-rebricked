# LEGO Island RE-BRICKED | Technical guide

**Unofficial fan restoration | Windows x64 | Preview v0.1.2**

*Screenshot. The Brickster flies the police helicopter over the hillside toward the tower.*

How the island comes together on your PC.

[weinberggraphics.com](https://weinberggraphics.com/lego-island-re-bricked/)

[GitHub Releases](https://github.com/shniderbaron/lego-island-rebricked/releases)

Requires your own copy of LEGO Island. This independent fan project is unaffiliated with The LEGO Group. The original game and its data are not included.

## The local build

Use Windows 10 or 11 x64 with a Direct3D 12 GPU, .NET Framework 4.8 and 5 GB free. Bring the original game. The tested edition is English 1.1.

1. Choose a CD, local ISO or complete disc folder.
2. Setup imports the required game files into GameData.
3. The builder generates the local scene packs.

### What Setup.exe checks

Extract Re-Bricked-Windows-x64.zip to a fresh writable folder. Run Setup.exe, then select the CD, a full ISO or the folder containing LEGO if prompted. Setup looks for 46 required files. It checks game stream headers and the world database before building the scene.

### What to keep together

| Local path | Contents |
|---|---|
| GameData/ | The imported game files, including audio and original scripts. |
| Engine/Island.bin | Scenery for the runtime renderer. |
| Engine/Cast.bin | Shared meshes, textures, character poses and motion tracks. |
| Engine/Fly.cam | The opening camera’s position, orientation, lens and cuts. |
| Saves/ | Your local profiles. Back these up before changing versions. |

The first build can take several minutes. Subsequent launches use the local files. Keep the imported data and generated packs on your PC and out of source commits and bug reports.

### Switching to a newer preview

Install each release in a separate folder and keep your old copy until you have tested the new one. Save compatibility across previews is unverified.

## Rendering the island

Look at the hospital desk, then follow the shadows in the racetrack tunnel. A moving camera makes small mistakes in the placement of a button or the angle of a shadow easy to spot.

*Comparison. The original hospital has a narrow room with a map on the wall. The new scene extends the work area to the sides with cabinetry and a tiled floor.*

### Hospital   /   Keeping the room in place

The original room logic still handles a click. The renderer projects 3D models into the room. To check alignment during a pan, watch the information sign, its base and the desk. The sign should stay on its support as the viewpoint changes.

*Comparison. The dark rocky original turns into an illuminated gatehouse with arched windows and a portcullis beside the road.*

### Racetrack   /   Sharing a shadow map

Inside the tunnel, the headlamp and two nearby fires use separate 1,024-pixel regions of a 2,048-pixel shadow texture. The track and the castle draw from the same light positions. Check the road at the transition between sun and torchlight.

## Inside the cockpit

Turn the handlebars, look down, then try a control. The ride, gauges and click targets all respond to the same movement.

*Screenshot. Buggy steering in first person.*

### Buggy steering

Each front tire turns around its own hub. The inner tire steers more sharply to follow the tighter curve.

*Screenshot. Motorcycle fork in first person.*

### Motorcycle fork

The grips, hands and front wheel turn together. The camera can pitch down independently of the steering.

*Screenshot. Live instruments in first person.*

### Live instruments

The active vehicle supplies the speed and fuel values. Watch the needle return to zero when you stop.

*Screenshot. Click targets in first person.*

### Click targets

The renderer projects the horn, hands and information button into the current view for mouse and gamepad input.

### Troubleshooting an old dashboard

If you still see the old controls, install in a fresh folder and import again. This rebuilds Cast.bin with the new meshes. Keep your previous installation and saves.

## Inside the opening

Bricks fall in time with the original audio. After the publisher movie, the engine takes you on a real-time flight through the island.

*Sequence. The first wave of bricks appears against black. By four seconds, falling bricks fill the view. The camera pulls back as the rows start to form.*

### One stud at a time

The startup renderer gives close bricks a rounded stud and hollow underside. Distant bricks use a simpler mesh. As the camera pulls back, the letters settle before the red edges of a 60 by 60 grid. The whole sequence lasts about 14 seconds.

*Sequence. In the island flight, the Brickster looks back beside the aircraft, climbs inside, takes the controls and lifts off.*

### The helicopter from the build bay

The builder reads the assembled helicopter from COPTER.SI. The highest-detail mesh retains the curved canopy, which pivots independently of both rotors. The pilot moves in aircraft coordinates, so his seat, hands and controls travel together.

### Reading the timestamps

Times start at zero for each sequence. Fly.cam stores the island camera’s path at 60 samples per second. The trailer presents 30 frames per second.

## Checks and credits

### Verify a local install

Open PowerShell in the extracted folder after import. This read-only command checks the local game files. Test the graphics driver separately by launching the game.

~~~powershell
.\Setup.exe --check | Out-Null
$LASTEXITCODE
~~~

Exit code 0 means the data check passed. Code 3 means files are missing or invalid. Code 2 signals an error. If Setup-error.txt exists, inspect the message and check the source folder or disc image.

### Isolate a problem

- **Import**. Check that the selected root contains the complete disc data. A small install may still depend on the original CD. Try a fresh extraction.

- **Display**. Start Setup.exe with Shift held after installation, or use the --window option. If it still fails, record the GPU model and driver version.

- **Gameplay**. Note the character, location and exact steps, including the button pressed. Capture a screenshot with F12 and review it for personal information.

[Report an issue on GitHub](https://github.com/shniderbaron/lego-island-rebricked/issues)

Include the release tag and Windows version. Remove private paths, saves, disc files and local packs before posting.

### Project credits

Shniderbaron directed the fan restoration with development assistance from Astra 6.3. The project builds on the work of the isle-portable team and the original isle decompilation community.

[Fan project source](https://github.com/shniderbaron/lego-island-rebricked)

[isle-portable](https://github.com/isledecomp/isle-portable)

[isle decompilation](https://github.com/isledecomp/isle)
