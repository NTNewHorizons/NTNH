# 2.17.0 Release

## What's changed?
**Added**
* Tinkers' Construct and NTM integration
	* Make tools out of desh, schrabidium, starmetal and other NTM metals
	* Tools inherit their materials' traits, including heat and radiation. Yes, your pickaxe can be radioactive.
	* Melt NTM metals in the Smeltery and cast them on a Casting Table or in a Casting Basin
	* Make NTM alloys in the Smeltery and manyullyn, alumite and aluminum brass in the NTM Crucible
	* Smith a mold from a tool part to cast more of that part in the NTM Foundry
	* Some metals need more heat than lava can provide. Try diesel, kerosene, hydrazine or even balefire.
	* Machine upgrades give tools the Auto-Smelter, Shredder, Centrifuge, Crystallizer or Mercury ability, provided the tool has the required mining level
	* Polonium and white phosphorus are now weapon modifiers
* 72 quests in the new ProjectRed questline
	* Covers everything from red alloy wire and logic gates to integrated circuits, item routing and a jetpack
* ProjectRed Exploration
	* Look for rubies in Extreme Hills and Ice Mountains, peridot in savannas and sapphires in swamps and rivers
	* Tin generates in Plains, Sunflower Plains and Ice Plains
* New quests for the Tool Workshop, Smeltery, Tool Forge and firebricks
* Java 17+ builds using LWJGL3ify alongside the usual Java 8 builds
	* Prism Launcher, MultiMC and CurseForge can launch directly on Java 17+
	* The native and Modrinth builds start on Java 8 and prompt you to pick a Java 17+ runtime
* New sounds for typing in chat, clicking inventory slots, turning pages, equipping gear and drawing a bow
* Metal Pipe SFX
* Command history now saves your last 50 commands between sessions
* Fast Equip
	* Right-click armor in your hand or inventory to swap it with what you're wearing
* Grass Is Annoying
	* Attack mobs through grass, vines and other non-solid blocks
* World border support in ServerUtilities
* Server rack hum
* /worldborder backport
	* Useful for server owners



**Changed**
* You'll need a Smeltery to make your first Blast Furnace
	* Melt fireclay in the Smeltery and cast it into firebricks. A regular furnace won't do the trick anymore.
	* Once you've built a Blast Furnace, you can still use it to make more firebricks
* The Smeltery yields one ingot per ore. Use NTM machines for ore multiplication.
* Tinkers' Construct now uses NTM's copper, aluminum, steel and cobalt for casting, smelting and crafting
* The AE2 silicon chip recipe now uses a flat stamp
	* This stops the Conveyor Press from occasionally making AE2 chips when you wanted circuits
* Looking at a working Arc Welder without eye protection now has consequences
* Hid unused ProjectRed blocks and items in NEI
* Angelica now handles menu blur. Chat, the shader selection screen and the RBMK terminal stay sharp.
* Replaced ArchaicFix's Phosphor lighting engine with Lumi
* Removed Entity Render Distance Extender
* Optimized fluid rendering and grouped large piles of mob drops into clusters
* Server chunk pregeneration now adjusts to server tick times and resumes automatically after a restart
* Updated quest translations and loading screen tips



**Fixed**
* Fixed several memory and GPU resource leaks
* Fixed vertex pulling on AMD graphics cards under Windows
* Fixed a bunch of Armored Arms issues
* Fixed custom ore generation rules for moons and planets applying outside their intended dimensions
	* Should improve Chunk Generation performance
* Fixed ghost blocks when instantly mining blocks
* Fixed incorrect fluid colors in Extra Utilities drums
* Fixed cape physics



[Full Changelog](https://github.com/NTNewHorizons/NTNH/compare/2.16.0...2.17.0)

## Download
[GitHub](https://github.com/NTNewHorizons/NTNH/releases/tag/2.17.0)
[CurseForge](https://www.curseforge.com/minecraft/modpacks/ntnewhorizons)
[Website](https://ntnewhorizons.com/download)
[Technic](https://www.technicpack.net/modpack/nuclear-tech-new-horizons)
[67minecraft 🥀](https://67minecraft.com/modpack/ntnh/)