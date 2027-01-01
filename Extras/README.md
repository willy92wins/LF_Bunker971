# Bunker 971 · Server files

**Koman, ChernarusPlus · R5**

Four playable floors beneath the existing terrain. Two 7.5 m terrain openings connect the entrance and the escape shaft to the surface. The location is fixed.

The optional files are in the mod’s `Extras` folder next to `Addons` and `Keys`. The three XML templates are in `Extras/Koman`.

[Location map](Location-EN.jpg) · [Loot plan](Loot-plan.png) · [Guía en español](LEEME.md)

## Start with the building

1. Back up your mission and persistence. Clear players, bases and vehicles from the footprint. Check for custom objects, terrain edits or underground zones nearby.
2. Load the mod on both client and server using `-mod`. For a local copy named `@Bunker971`, append `@Bunker971` to your existing mod list. Keep the three PBOs together. Never mount a second copy from FrontChernarus or another version of 971.
3. Put the supplied public `Return0.bikey` in the server's `keys` directory if you trust that signing authority. Check an existing key with the same name before replacing it. The signature key is shared with other La Frontera releases.
4. Start a test mission on ChernarusPlus. The two cuts and eight objects load automatically. The base site requires no WRP edits, extra spawner, init.c changes or trigger JSON.
5. Look for `[LFB971] holes a=1 b=1 middle=0 control=0`, `mounted=1` and `Spawner finished` in the server script log. An abort message means the site was skipped. Check both openings and the actual buildings in game.

| Location | X | Z | Access |
|---|---:|---:|---|
| Forest steps | 1743.75 | 7451.25 | Walk north down the steps. Hold a usable vanilla PunchedCard and target the reader on the right. |
| Shed | 1743.75 | 7488.75 | The wooden door opens normally. The floor hatch is released from below. |

An inside button allows exit without another card. The stairwell between levels 02 and 03 has collapsed. Crouch through the ventilation route behind the radar equipment. From level 04, the escape ladder returns to 01. Use the red release on the landing and climb into the shed.

## Door, hatch and card settings

Start the server once. It creates **Bunker971.json** in the server profile directory specified by `-profiles`. For example, with `-profiles=ServerProfile`, edit `ServerProfile/Bunker971.json`. Stop the server, save your changes and restart it. For a fresh install you can also copy [the example](Bunker971.example.json) into the profile before the first start and rename it `Bunker971.json`. Clients need no settings file.

| Setting | Default | What it controls |
|---|---:|---|
| `DoorOpenSeconds` | 600 | How long the main blast door stays open after a card scan or the inside release. |
| `HatchOpenSeconds` | 60 | How long the escape hatch stays open after using the button on the landing. |
| `PunchedCardUses` | 1 | Maximum successful scans per pristine card, from 1 to 100. |
| `ShowRemainingUses` | 1 | With multi-use cards, show the player how many uses remain. Set to 0 to hide the message. |

Use whole seconds from 1 to 86400. Both timers start when the door or hatch finishes opening. Leave enough time to climb out. The shed’s wooden door is manual.

A rejected scan costs nothing. Each successful scan wears the card. The last one leaves it Ruined in the player’s hand. DayZ saves the wear with the card, including across restarts and transfers. A damaged card may have fewer uses. Changing the limit applies the new count to the card’s remaining condition. This setting only affects the Bunker 971 reader.

For a three-minute entrance window and three uses per new card, change `DoorOpenSeconds` to `180` and `PunchedCardUses` to `3`. Check the effective values in the server script log under `[LFB971] DoorOpenSeconds=`. Missing or out-of-range numbers use their individual defaults. A file that cannot be read or parsed leaves all defaults active. The mod leaves your existing file untouched.

## Optional Central Economy setup

**The props are scenery.** Install these files only if you want the Central Economy to place items inside the bunker. Your existing types, tiers, limits, events and available stock still govern the outcome.

| Floor | Usage | Candidate positions | Group and container cap |
|---|---|---:|---:|
| 01 · Access control | Military | 8 | 2 |
| 02 · Command | Military | 8 | 2 |
| 03 · Living quarters and medical | Medic | 8 | 3 |
| 04 · Armoury | Military | 7 | 3 |

See [Loot-plan.png](Loot-plan.png) for point numbers and [Loot.csv](Loot.csv) for local and world coordinates in metres (X, Y up, Z). Match 03-02 to the second point in the group for level 03. Edit the XML templates to change placement or caps. The CSV and plan are for reference.

**When editing the points**, use the matching coordinates from the CSV. The model is rotated at Koman.

- `local_x/y/z` refer to the model and the plan.
- `world_x/y/z` give the map coordinates for inspecting the site.
- `ce_x/y/z` are the three numbers for each `point`'s `pos` in mapgroupproto.xml. At this site they match local Z, local Y and negative local X, in that order. Keep the exported orientation in mapgrouppos.xml.

Point 01-01 uses `-2.50 0.03 11.35` in the XML. Its world centre is `1746.25 286.218 7458.65`. Actual items can land slightly off centre within the point radius.

### Automatic merge on a workstation

Use Python 3.10+ from `Extras`. Supply your existing mission and a **new folder outside it**. The script creates copies containing the original data plus the new groups. It never writes to the original mission.

```powershell
python merge.py "D:\Server\mpmissions\dayzOffline.chernarusplus" "D:\Staging\Koman"
```

Add `--card` to the same command **only** if you also want the Police card example below. Run once with your preferred options. Check for conflicting entries across any extra CE files registered by your server. The helper checks only the files it reads. If you have no Python installation, use the manual instructions below.

Review the output, stop the test server and copy the merged files into the matching mission paths. Keep your backups. Do not copy the small templates as full replacements.

### Manual merge

| Template under Koman | Destination in the mission | What to copy |
|---|---|---|
| mapgroupproto.xml | mapgroupproto.xml | Four group elements inside the existing prototype root |
| mapgrouppos.xml | mapgrouppos.xml | Four group elements inside the existing map root |
| types.xml, optional | db/types.xml | The PunchedCard type inside the existing types root |

Check for existing definitions before adding anything. A full export from the economy editor may already contain the four positions. Keep exactly one group per level in each file for this single site.

### Give players a way in

The stock ChernarusPlus types file checked for this release has no PunchedCard entry. Keep your own distribution method if one exists. The optional example requests three cards across the map, with a minimum of one, a one-hour restock interval and a four-hour lifetime, using Police locations. It does not award a card on demand. Check that you have eligible Police groups. The bunker groups do not use Police.

### Test and roll back

On a disposable copy, inspect CE logs and check the rooms against the plan after population. Ambient light varies by floor. Bring a torch or NVGs. Check the reader with a valid card and a ruined one and verify the exit before going live. An empty room alone does not prove a placement error. Inspect item eligibility and the economy first. Keep players clear of both doors before automatic closing.

To revert, move everyone and any valuables out, stop the server, restore the previous mission files and remove this copy from both mod lists. Retain the public key if other installed mods use it. Restore a matching backup if needed. Never wipe production storage to test the template.
