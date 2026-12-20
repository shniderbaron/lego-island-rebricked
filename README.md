# RE-BRICKED

**A free, independent fan restoration of LEGO® Island (1997) for Windows x64.** Built by Shniderbaron on the work of the [isle-portable](https://github.com/isledecomp/isle-portable) and [LEGO Island decompilation](https://github.com/isledecomp/isle) communities.

[Download the Windows preview](https://github.com/shniderbaron/lego-island-rebricked/releases/latest/download/Re-Bricked-Windows-x64.zip) · [Explore the island](https://weinberggraphics.com/lego-island-re-bricked/) · [Screenshots, comparisons and both PDF guides](https://github.com/shniderbaron/lego-island-rebricked/releases/latest/download/Re-Bricked-Media.zip)

![Evening at the pizzeria](https://shniderbaron.github.io/lego-island-rebricked/assets/sunset.webp)

## On the road · v0.1.2

Look down as you steer the white police motorcycle or ring the bicycle bell. Both front forks turn with the handlebars. The buggy keeps the fender color you picked in the garage, and its red handlebar steers both front wheels. The ambulance and tow truck each have their own steering wheel, instruments and horn. On Pepper’s skateboard, your feet stay planted on the forward-facing deck.

**Playing with a controller?** Aim at an object and press **A** when the cyan dot appears. Tap **Y** to point at a dashboard control, then press **A**. **B** closes the pointer. Clicking a hand can end your ride or delivery.

### Garage update · v0.1.1

The garage now builds its parked buggy and the silver sign above the door from the assembled model on your disc. The revised bay also includes a recessed shutter, a lamp, and a new hill-climb miniature on the calendar. The score room has updated kit artwork and a service station with a pump island.

**Upgrading from an earlier preview?** Extract the Windows kit to a new folder and import your game again. This rebuilds the vehicle models and controls. Keep your previous folder and saves separate.

## Start here

You need your own complete copy of the original game. The Windows kit contains the engine and tools to build the island locally. **No original disc image, game data, soundtrack or saves are supplied.** The test edition is English 1.1. Support for other languages, revisions and incomplete hard-drive installs is unconfirmed.

1. Use Windows 10 or 11 x64 with a Direct3D 12 GPU, .NET Framework 4.8 and at least 5 GB free. Extract **Re-Bricked-Windows-x64.zip** into a new, writable folder. A short path is best.
2. Open **Setup.exe**. Choose your CD, a local ISO image or the folder with the full disc contents. Setup needs all 46 entries in [Files.txt](Files.txt). It copies only those files.
3. Leave the folder in place while Setup builds the scenery, cast and opening. The first build can take several minutes. Launch with **Setup.exe** again to use the cached scenes.
4. Hold **Shift** at launch for a 720p window. The default is 1080p fullscreen. **Alt + Enter** switches modes and **F12** takes a screenshot.

Open the blue book at the Information Center to make a profile. For a first delivery, drag Pepper’s portrait to the pizza marker. Accept the pizza, stay on the skateboard and follow the road past the sharks to the jail beside the helipad. Build the helicopter first to advance the Brickster story.

## What changed

- **Across the island** · Reworked buildings, brick courses, roofs, glass, slopes, studded shorelines, trees and water. The sun moves, windows light up and street lamps come on at night.
- **On the road** · First-person hands, held items and animated vehicle controls. Drivers, pedestrians, spectators, boats and riders bring movement to the streets, beach and racetrack.
- **At the races** · A rebuilt underground course with gates, towers, glowing ghosts, firelight and a dragon. Race maps and dashboard controls sit in the cockpit.
- **Indoors** · Widescreen rooms, raised signs, build stations and animated controls. Visit the Information Center, hospital, police station and workshops.
- **Opening and sound** · A real-time brick assembly and island fly-through use the original audio from your copy. The original publisher movie still plays between them.
- **Controls** · Mouse look, Xbox-style input and an optional objective beam. Hold **Y** or **Ctrl** while on a mission. A quick tap of **Y** switches to pointer mode. **View / Back** sends Escape and can cancel a delivery.

[Player guide](docs/Player-Guide.md) · [Controller reference](Controller.md) · [Delivery routes](Wayfinder.txt) · [Technical guide](docs/Technical-Guide.md) · [Build from source](BUILDING.md)

## Preview limitations and reporting problems

This is an early community build. A successful import does not guarantee every mission, controller or GPU works. Keep your previous copy and back up **Saves** before trying another version. Save compatibility between previews is unverified.

If Setup reports missing data, use the complete disc directory. If the local build failed after import, keep the files, check **Build.log** and retry Setup. Use a fresh folder if switching copies. Never send an installed folder or the contents of GameData.

[Report a bug](https://github.com/shniderbaron/lego-island-rebricked/issues/new) with the preview version, disc edition, Windows version, GPU, input device, location and steps to reproduce. Remove usernames, local paths and other personal details from any log excerpt. Please keep original game files, generated scene packs and saved games out of issues and pull requests.

## Credits and rights

Thank you to the original creators at Mindscape, the engine restoration community and the maintainers of the libraries in [Third-party notices](THIRD_PARTY.md). Shniderbaron directed the restoration with AI assistance from Astra 6.3.

The combined code is distributed under [GNU GPL version 3](LICENSE). Individual upstream files retain their notices and licenses. This license covers code and grants no rights to the original game, music, trademarks, screenshots or other third-party material. Share the clean release link, never a configured installation.

LEGO® is a trademark of the LEGO Group of companies which does not sponsor, authorize or endorse this project. This independent fan project is also unaffiliated with Mindscape or any other game rights holder.
