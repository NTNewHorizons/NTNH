# 2.17.0 Release
## What's changed?
**Added**
* Primordium, a TerraFirmaCraft-inspired Stone Age before NTM
	* Knap stone tools and fire clay in a pit kiln
	* Pan for ore or follow surface pebbles to rich deposits
	* Cast copper and bronze, then work iron blooms on an anvil
	* Use your first iron to reach Tinkers' Smeltery and NTM's Burner Press
	* Cook over campfires, make straw beds, tan hides and play instruments
	* Follow the new Stone Age quest chapter to get started
* Photolithography
	* Advanced chips are now made from wafers in the new Photolithography Machine
	* The machine needs a FEL beam, and each wafer type needs a different laser crystal
	* If the beam cuts out mid-exposure, the wafer is scrapped. Yes, the whole wafer
	* Wafers come out perfect, imprecise or damaged
	* Sticking to one wafer type lowers the chance of damaged ones, switching types halves that bonus
	* Damaged wafers can be stripped and reused, shredded or, for most types, downgraded to a simpler one
	* 528 mode adds more layers and ion implantation in the Cyclotron
* Logic Chip and High-Density Chip
* Photolithography Overview in NEI
* Chip quality for OpenComputers
	* CPUs, APUs, graphics cards, memory and hard drives take the quality of the worst chip used to make them
	* Perfect parts perform 25% better
	* Perfect CPUs, APUs, graphics cards and memory can be overclocked with 2 tantalum capacitors for another 25%, but each one adds 50% to the computer's energy use
* ME Data Bridge
	* Stores AE2 items as data on OpenComputers drives. By default, 1 KB holds 64 items of one type
	* Needs an archiver program running on the computer. The MEArchiver floppy has a simple one, and its README explains how to write a better one
	* If the data gets lost, the items are frozen, not deleted
* Auto switching can now be locked in the recipe selector, so the machine only runs the recipe you picked
* Config options to turn off the electronics features separately or all at once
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
* New Tinkers' Construct questline
	* Covers the Tool Workshop, Smeltery, Tool Forge, firebricks, modifiers, NTM materials and more
* New quests for photolithography, chip quality, laser crystals, the ME Data Bridge, overclocking and the modular jetpack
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
	* Wings can carry an LMG, HMG, laser, rockets or bombs
	* The jetpack HUD can be moved and scaled in the config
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
* Pet ducks
	* The duck you get from the O button is now an actual pet
	* Wild ducks can be tamed with seeds, and tamed ones can be bred
	* Right-click your duck to make it sit or follow you
	* Crouch right next to it and it hops on your head. Sneak-right-click a block with an empty hand to put it down
	* Dress it up in a crown, cape, top hat, hazmat suit or steel, desh and schrabidium armor. Shears take the outfit off
	* If your duck dies, it leaves a feather. Use it in a pedestal ritual to get the same duck back
	* Quackos keeps the duck's name, owner and outfit, and you can steer it now
	* Peas turn it back into your duck
	* The O button has a 1 in 100 chance to give you a goose instead
* Bedrock Ore Processing diagram in NEI
* Most turrets can now be placed upside down on ceilings
* Conveyors now move players and mobs
	* Sneak to stay in place
* Recipe options panel in NEI
* A lot of new building blocks in Chisel
* Dev Fluid Barrel and Infinite Fluid Barrel Placer for creative mode
* Electric Thresher and Buzzsaw
	* New electric machines, with recipes and textures
* Redstone-over-Radio torches now support AE2 facades
	* Right-click or shift-right-click with a facade to cover any of the torch's six faces
	* Shift-right-click with a wrench or empty hand (or use an NTM wrench, screwdriver, or hand drill) to pop the facade off the aimed face
	* Covered faces count as solid sides and seal space station atmospheres
* Fuel jettison button in the PWR controller GUI
	* Clears loaded fuel rods so you can swap fuel types without breaking the controller and losing the coolant
	* Shift-left-click destroys all loaded fuel, shift-right-click destroys one rod
	* Requires core heat at or below 10% capacity, so it can't be used to panic-stop a meltdown
	* The ROR jettison function stays unrestricted for automated SCRAM setups
* Search bar in the language selection menu
	* Ported from Minecraft 1.21.11+\
* Dripstone from modern minecraft



**Changed**
* Removed Improving Minecraft. Primordium adds horse meat
* Removed Campfire Backport. Use Primordium's campfire for early cooking
* Changed the default day length from 20 to 40 minutes
* Reworked overworld ore generation
	* Coal and tin pockets and iron and copper veins now generate in every biome. They are rare, but big
	* Diamonds now generate in dense vertical pipes in mountains, taigas and savannas
	* Cinnabar no longer generates everywhere. Look for it in mountains, deserts, mesas and mushroom islands, or on Minmus, Duna and Tekto
	* Birch forests now have copper, zinc and redstone, beaches have titanium, rivers have gold, swamps have iron, and mushroom islands have sulfur and peridot
	* Random coltan veins in 528 mode are now 3 times rarer
* Bismuth, quantum, gallium arsenide, hafnium and molybdenum chips now need photolithography
	* Their old Assembly Machine and Precision Assembler recipes are gone, unless photolithography is turned off in the config
* AE2 and AE2 Fluid Crafting storage components now need photolithography chips
	* The 16384k ones only take perfect High-Density Chips
* Tier 2 and 3 OpenComputers microchips now need Logic and Bismuth Chips
* Crystal circuits now only take perfect Quantum Chips
* The CMB laser crystal now uses an antimatter cell instead of an anti-schrabidium one
	* Quantum Chips need this crystal, and the particle accelerator needs Quantum Chips
* The Soldering Station now shows what it's making, its quality and if another quality is blocking the output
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
* Changed some quest rewards, and removed or merged a few old quests
* Placing lines of cables and pipes now finds a way around obstacles
* Lowered some default settings for better performance
	* Render distance is now 8 instead of 12
	* Cooling tower particles are off and rebar uses simple rendering
	* Immersive Vehicles dynamic lights no longer cast shadows, and only 16 can be active at once instead of 48
* Loot bags in structures are now about 3 times rarer
* XP now drops as a single orb
* Nuclear explosions now take up less time per tick, so there should be less lag, but big craters can take longer to finish
* ServerUtilities backups now freeze the server for much less time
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
* The Plasma Forge and FEL can now be controlled via an RoR controller
	* `setrecipe!name` sets the Plasma Forge recipe, matching the Fusion Torus
	* `setstate!state` turns the FEL on or off remotely, no external power switch needed
	* The FEL also provides its state, power, wavelength and crystal as RoR values
	* RoR torches now also work on the FEL's rear port
* *In theory* improved chunk generation performance



**Fixed**
* Fixed HELLA OUTDATED loot tables in dungeons
	* Adding lootbags via a config instead of NTM code was a horrible idea
* Fixed meteorite swords and ability tools turning invisible in NEI
	* The glint renderers zeroed out the framebuffer alpha on the item quad, vanishing items in NEI's cached panels and bookmarks
* Fixed the PWR reactor sound continuing to play after a reactor block is broken
* Fixed atmospheric vents leaking their atmosphere blob on chunk unload
	* Unloading and reloading chunks left stale pump entries, stacking phantom pressure in rooms
* Fixed atmosphere blob threading bugs
	* Blobs could permanently lock up when the worker queue filled, and blocks, plants and depressurization entities were being mutated off the server thread
* Fixed shift-clicking chips into the wrong Soldering Station slots
* Fixed the FEL not showing an error again after its target is removed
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
* Fixed spent custom fuel sometimes having more fissile material than it started with
* Fixed the Moxer sometimes voiding the wrong isotope
* Fixed fluids being duplicated or lost when using NTM fluid containers on tanks from other mods
* Fixed a crash when using tab completion in chat



[Full Changelog](https://github.com/NTNewHorizons/NTNH/compare/2.16.0...2.17.0)

## Download
[GitHub](https://github.com/NTNewHorizons/NTNH/releases/tag/2.17.0)
[CurseForge](https://www.curseforge.com/minecraft/modpacks/ntnewhorizons)
[Website](https://ntnewhorizons.com/download)
[Technic](https://www.technicpack.net/modpack/nuclear-tech-new-horizons)
[67minecraft 🥀](https://67minecraft.com/modpack/ntnh)