# Trushniy Pack

![Trushniy Pack](art/cover.png)

A vanilla-style resource pack for **Minecraft Java 26.2** (works on 26.1 – 26.3, pack formats 84 – 99) with a Ukrainian university flavour.

## Install

1. Download `Trushniy-Pack.zip` from the latest [release](../../releases).
2. Put it in `.minecraft/resourcepacks`.
3. Options → Resource Packs → move **Trushniy Pack** to the right.

### On a server

Don't use GitHub's green **Code → Download ZIP** button: it wraps the files in extra folders and Minecraft won't load it.
Use the release file instead. Each release's notes contain the two lines to paste into `server.properties`
(`resource-pack=` with the release download link and `resource-pack-sha1=` with its hash).

## What's inside

| Vanilla | Becomes |
|---|---|
| Spyglass | 3D vintage film camera (copper + amethyst), old-school SLR viewfinder overlay, shutter and focus sounds |
| Overworld / Nether music | C418's original tracks only (uses the tracks already in the game, no audio shipped) |
| Spears (all 7 tiers) | 3D spears with leaf blade, socket, lugs, cloth grip |
| Shield (plain) | Round Spartan aspis with a red Λ; banner shields stay vanilla |
| Cake | Ukrainian paska with icing and sprinkles (all 7 bite stages) |
| Beetroot soup | Borsch in a wooden bowl with smetana and dill |
| Pumpkin pie | Kyiv cake |
| Potion of Swiftness | Revo can |
| Splash Potion of Swiftness | Revo Grenade |
| Helmets (all materials, worn) | Laurel wreaths in the material's colours, so you still see the skin's whole face |
| Kittens (all coats) | Adult-style 2-pixel eyes |
| Puppies (all coats, normal + tamed) | Adult-style 2-pixel eyes |
| Music disc *cat* | Plays *4 Leafs, Moshin – Забуваю як з тобою дихать* |
| Suspicious stew | Instant noodles ("Студентська") |

### Rename in an anvil

Rename a **drinkable potion** (a water bottle works) to get a 3D wine bottle:

| Name | Bottle |
|---|---|
| Chateau Mooton | Bordeaux, cow label |
| Opus Ore | Bordeaux, diamond-ore label |
| Screaming Goat | Bordeaux, goat label |
| Sassicraftia | Bordeaux, blue star |
| Dom Creeperignon | Champagne, creeper shield |
| Moet Chunkdon | Champagne, red/gold |
| Amethyst Cristal | Clear Champagne |
| Piglin Montrachet | White Burgundy |
| Whispering Enderman | Provence rosé |
| Endeman Port | Port with red wax |

Rename a **honey bottle** to `Раф на хуєсосовом` to get a cup of raf on a saucer.

Rename the **cat music disc** to `Leaf's Moshin` for a four-leaf-clover label (the song plays on every cat disc).

Names work as shown, all lowercase or ALL CAPS.

## Repo layout

- `pack/` – the resource pack itself (zip this folder's contents)
- `art/` – cover image and 512 px icon
- `tools/` – the Python scripts that generated the models and textures (they expect vanilla reference textures that are not included here)
- `CHANGELOG.md` – what changed in each edition

Releases are built automatically: every push to `main` that changes the pack zips `pack/` and publishes the release for the version in `VERSION`.
