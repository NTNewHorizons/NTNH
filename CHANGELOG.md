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
* Properly implemented the modular jetpack
	* Parts are craftable now and are survival-usable
	* Parts can be installed by equipping the jetpack and right clicking with the part
	* The jetpack's general toggle keybind is still C, and now there's a keybind for switching the jetpack's mode, being F
* Updated the Immersive Vehicles to include latest changes
	* Not even entirely sure what was new there
	* Lightning and then something else
* Backported Iris and IrisAdditions shader features (Angelica)
* Chunk fade-in effects (from modern versions i think)
* Vanilla signs feature backport
	* Signs can now be edited after being placed
	* Waxing a sign with honeycomb will give the same sound and visual effect as in copper, and prevent the sign from being edited
	* Signs can now have text on the back, which can be edited after the sign is placed
	* Signs can also be dyed with any color dye
	* The dye applies to both sides and formatting color codes can still be used to edit the sign color mid-line
	* WAILA will show the dye and wax state
* Anti-penis system
	* no more dihs on public servers
	* go try to build one
* Export upgrade
	* Allows machines to push products into nearby inventories, like chests
* Added lightning shadows with shader packs
* Added modern Nether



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
* The RoR calculation relay now has a concatenate mode
	* The concatenate mode only does variable substitution, meaning text can be composed from RoR signals
* The satellite QMAW page now mentions the `getpositiondata` command
* Mass storage units set to continuous output mode now display their fill state in red instead of green, making the change visible even outside of the GUI
* Guns can now shoot through fences and grates
	* Fence posts can still be collided with
	* Only works with vanilla and NTM fences
* Disperser clouds of hot fluids now last one second instead of four, and the damage tick interval has been decreased
* The AUTOCAL's hardware can now be controlled via an RoR controller
	* `enable` and `disable` can toggle the unit remotely
	* `suspend` and resume can temporarily pause the script evaluation without shutting the unit down
	* When an AUTOCAL unit is suspended, the log switches from green to orange
	* A suspended AUTOCAL unit can be resumed manually by clicking the on button
* All RoR receivers can now be pinged by sending ping on a frequency that is being listened to
	* The receiver will send pong in return on the same frequency
	* This feature can be toggled with the ROR_ALLOW_PING server config
* Updated the ZIRNOX GUI
* Updated all DFC core recipes, they are now made in the plasma forge and their cost now more closely reflects their tier
* Supply crates now use configurable loot pools instead of hardcoded lists
	* Certain pools like machine and hazard crate pools have been updated, with many irrelevant items being cut
	* Red crates no longer spawn every item in their pool, only three random ones
	* Jungle dungeons still drop mainly gold ingots and crystals, but also vending machine tokens, cracked keys, alexandrite and certain red room items
	* Starmetal ammo crate drop chances have been changed
* Power armor passive power drain can now be toggled via the `ARMOR_PASSIVE_DRAIN` server config



**Fixed**
* Fixed several memory and GPU resource leaks
* Fixed vertex pulling on AMD graphics cards under Windows
* Fixed a bunch of Armored Arms issues
* Fixed custom ore generation rules for moons and planets applying outside their intended dimensions
	* Should improve Chunk Generation performance
* Fixed ghost blocks when instantly mining blocks
* Fixed incorrect fluid colors in Extra Utilities drums
* Fixed cape physics
* Fixed RoR calculation relay crashing when invalid statements are used
* RBMK control rod insertion display now rounds the numbers instead of truncating them, fixing some values being off by one due to floating point inaccuracy
* Fixed duplicate plate recipes in the anvil
* Fixed FEL sound loop not having a keepalive time set and persisting after the FEL has been destroyed
* Fixed chicago pile QMAW
* Fixed primary tracking radars being able to run without power
* Fixed an issue regarding the new weapon class
* Fixed shift click functionality for the satellite cargo landing pad
* Fixed overlay rendering on the gauge blocks
* Fixed gamebreaking issues causing crashes, world corruption, bluescreens and electrical grid failures where the pneumatic storage access terminal had a missplleing
* Fixed drone crate fluid mode. Again.
* Fixed an exploit allowing filter slots
* Fixed tons of machine ports not invalidating properly
* Fixed a lot of Immersive Vehicles bugs
* Fixed stutter the first time terrain is drawn with shaders
* Fixed mobs sinking into the floor when stepping under a low ceiling
* Fixed missing infernal coal in the nether



[Full Changelog](https://github.com/NTNewHorizons/NTNH/compare/2.16.0...2.17.0)

## Download
[GitHub](https://github.com/NTNewHorizons/NTNH/releases/tag/2.17.0)
[CurseForge](https://www.curseforge.com/minecraft/modpacks/ntnewhorizons)
[Website](https://ntnewhorizons.com/download)
[Technic](https://www.technicpack.net/modpack/nuclear-tech-new-horizons)
[67minecraft 🥀](https://67minecraft.com/modpack/ntnh/)