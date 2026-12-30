# Supplies4Us

<p align="center">
  <a href="README.zh-CN.md">简体中文</a> ·
  <a href="README.uk.md">Українська</a>
</p>

<p align="center">
  <img src="preview.png" alt="Supplies4Us" width="240">
</p>

<p align="center">
  <a href="https://steamcommunity.com/sharedfiles/filedetails/?id=3864607331"><img src="https://img.shields.io/badge/Steam_Workshop-Subscribe-2a475e?style=for-the-badge" alt="Steam Workshop: Subscribe"></a>
</p>

<h3 align="center">Good evening, this is your captain speaking.</h3>

## Planes crash, survivors crash, and everything they carried is yours, if you reach it before the dead do.

We have begun our descent. It was a little quicker than planned. Please remain seated until the aircraft has come to a complete stop, in several pieces, in a field. If you are on the ground and can hear this, you have probably heard the rest as well.

## Our fleet

- **Large planes.** Three to five crates, and one kind of cargo for each flight: medicine, weapons, food or parts. A crew of four, some of whom are still on duty. Now and then a team of soldiers, also still on duty. And everybody within walking distance who wondered what the noise was.
- **Small planes.** One to three people. Some were paid to take pictures from above. Some should not have been here at all, and brought a shotgun. We do not discuss our passengers, but you may look at their clothes and their bags.
- **Ground transport.** Car crashes on the roads. The car runs again after small repairs, and somebody there still has the key.
- **Group travel.** People who packed everything they needed for a long way, except luck. Their vehicle is in good order and full. They are standing around it.

## On arrival

- **You will hear us.** Everybody does, wherever they are. The sound comes from the right direction.
- **You will see us.** Black smoke stands over the wreck. It burns for a day and smokes for two.
- **Mind the step.** The flames are for the atmosphere and hurt nobody. We cannot say the same of the crew.
- **Baggage claim** is open for ten days, or for five after the first visitor. After that... I thought those supplies were 4 us? Wrecks and vehicles stay.

## Questions we cannot answer

- **Where were you going?** I am not at liberty to say.
- **Will we call for help?** We will. You are sure to hear about us in the news, on TV and radio (with [State Emergency Network](https://steamcommunity.com/sharedfiles/filedetails/?id=3863207125)). Whether anybody comes is another matter.
- **Is somebody coming to help?** Thank you for flying with us.

## Timetable

| World day | Planes | On the roads |
|---|---|---|
| up to 20 | one in 3 days | one in 2 days |
| 20 to 60 | fewer and fewer, down to one in 8 days | one in 2 days |
| from 60 | none. Some people will still tell you that they saw one | one in 3 days |

These are averages. Planes come down in open fields, away from buildings and safehouses.

## The small print

- For Build 42 (42.23.0 or newer). Single player and multiplayer.
- Needs [OpenSupplies](https://steamcommunity.com/sharedfiles/filedetails/?id=3864604039), which does the work. We only fly.
- Multiplayer: the server and every player need both mods.
- Can be added to an existing save.
- In the game: English and Simplified Chinese.
- Please do not leave during the flight: if you remove the mod from a world, every wreck that still lies there becomes some burnt car, for good. Turn on [Prepare for removal](#removing-the-mod) first.

Thank you for choosing us. It was not as if you had a choice.\
*Supplies4Us. We have landed.*

---

## For server owners

Nearly everything is a sandbox option, on the page **Supplies4Us**: how often, the share of large planes, places and distances, zombies, supplies, vehicles, hours of fire, and the sounds.

**What people and planes carry** is a list of your own if you like. At every start the server writes `Zomboid/mod_storage/supplies4us/loot.example.txt` with all the lists of the mod. Copy it to `loot.txt` in the same folder and change that one:

```
[PlaneMedical]
# Item = chance in percent, number of items
Base.Antibiotics = 45, 1-3
```

It counts for the next event, without a restart. Sections that you leave out keep the lists of the mod. Mistakes are named in the server's log with their line.

An admin can start each event by hand: right-click on the world, then **OpenSupplies**.

**False reports:** from day 60 on, mods that announce crashes, such as [State Emergency Network](https://steamcommunity.com/sharedfiles/filedetails/?id=3863207125), are told of some that never happened. Only zombies are there. Without such a mod, nobody hears of them. They can be turned off.

### Removing the mod

1. Turn on the sandbox option **Prepare for removal**. There are no new events, those that wait are cancelled, and wrecks and their fires vanish where players go.
2. An admin right-clicks on the world: **Supplies4Us: wrecks left** lists the places that nobody has been to since, and takes you there.
3. When no known wrecks are left, remove the mod.

Wrecks from before version 0.1.3 are only listed once somebody has been near them again. Cars, bodies, zombies and items are the game's own and stay.

## For modders

Want other events? Do not change this mod, write one of your own with [OpenSupplies](https://github.com/swinzy/pz-open-supplies). It takes one Lua file.

- `luajit tests/run.lua <game media folder>` checks the names and the rules without the game.
- `art/` has the scripts that make the planes.

## Licence

The code and the plane models: [MIT](LICENSE). The poster, the icon and their scripts are not: see [LICENSE-ARTWORK.md](LICENSE-ARTWORK.md). No game art is used.

- [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3864607331)
- Workshop ID: `3864607331`
- Mod ID: `Supplies4Us`
