-- Checks names against the game's files, and the rules with a stubbed game.
-- Usage: luajit tests/run.lua <game media folder>
local media = assert(arg[1], "usage: luajit tests/run.lua <game media folder>")
local root = "./" .. (arg[0]:gsub("tests/run%.lua$", "")) .. "Contents/mods/Supplies4Us/42/media/"
if arg[0]:sub(1, 1) == "/" then root = root:sub(3) end

local function read(command)
    local pipe = io.popen(command)
    local text = pipe:read("*a")
    pipe:close()
    return text
end
local scripts = read("cat $(find '" .. media .. "/scripts' -name '*.txt')"):gsub("\r", "")
scripts = scripts .. read("cat $(find '" .. root .. "scripts' -name '*.txt')")
local outfits = io.open(media .. "/clothing/clothing.xml"):read("*a")

math.randomseed(1)
function isClient() return false end
function ZombRand(a, b) if b then return math.random(a, b - 1) end return math.random(0, a - 1) end
function ZombRandFloat(a, b) return a + math.random() * (b - a) end
function require(name) if name:find("^Supplies4Us") then dofile(root .. "lua/server/" .. name .. ".lua") end end
local realPrint, output = print, {}
function print(text) output[#output + 1] = text end
Events = setmetatable({}, { __index = function(t, k) t[k] = { Add = function(f) t[k .. "Handler"] = f end } return t[k] end })
-- The mod's storage folder: file contents by name.
local files = {}
function getModStorage()
    return {
        reader = function(_, name)
            if not files[name] then return nil end
            local lines, i = {}, 0
            for line in (files[name] .. "\n"):gmatch("(.-)\r?\n") do lines[#lines + 1] = line end
            return { readLine = function() i = i + 1 return lines[i] end, close = function() end }
        end,
        exists = function(_, name) return files[name] ~= nil end,
        delete = function(_, name) files[name] = nil end,
        writer = function(_, name)
            files[name] = ""
            return { write = function(_, text) files[name] = files[name] .. text end, close = function() end }
        end,
    }
end
SandboxVars = { Supplies4Us = {} }
local options = SandboxVars.Supplies4Us
for name, body in io.open(root .. "sandbox-options.txt"):read("*a"):gmatch("option Supplies4Us%.(%w+)%s*(%b{})") do
    local value = body:match("default = ([^,]+),")
    options[name] = tonumber(value) or value
    if value == "true" or value == "false" then options[name] = value == "true" end
end
local worldHours = 100
function getGameTime() return { getWorldAgeHours = function() return worldHours end } end
local events = {}
OpenSupplies = { register = function(name, definition) events[name] = definition return true end }
dofile(root .. "lua/server/Supplies4Us.lua")

local failed = 0
local function check(name, ok)
    realPrint((ok and "ok   " or "FAIL ") .. name)
    if not ok then failed = failed + 1 end
end
-- Searching all scripts takes long, so each name is searched only once.
local known = {}
local function exists(kind, name)
    local key = kind .. " " .. name:gsub("^Base%.", "")
    if known[key] == nil then known[key] = scripts:find("\n%s*" .. key .. "%s") ~= nil end
    return known[key]
end

function getScriptManager() return { getItem = function(_, name) return exists("item", name) or nil end } end

local unknown = {}
local function checkItems(items)
    for _, item in ipairs(items or {}) do
        local name = type(item) == "table" and item[1] or item
        if not exists("item", name) then unknown[name] = true end
        if type(item) == "table" then checkItems(item.contains) end
    end
end
for _, event in pairs(events) do
    for i = 1, 300 do
        local what = event.what({ worldHours = 100, data = { crash = "Side", plane = i % 2 == 0 and "Transport" or "Recon" } })
        for _, kind in ipairs({ "supplies", "groundItems", "corpses" }) do
            for _, spec in ipairs(what[kind] or {}) do checkItems(spec.items) end
        end
        for _, vehicle in ipairs(what.vehicles or {}) do
            for _, entry in ipairs(type(vehicle.script) == "string" and { { vehicle.script, 1 } } or vehicle.script) do
                if not exists("vehicle", entry[1]) or entry[2] <= 0 then unknown[entry[1]] = true end
            end
        end
        local people = {}
        for _, group in ipairs(what.zombies) do table.insert(people, group) end
        for _, group in ipairs(what.corpses or {}) do table.insert(people, group) end
        for _, group in ipairs(people) do
            if group.outfit and not outfits:find("<m_Name>" .. group.outfit .. "</m_Name>", 1, true) then unknown[group.outfit] = true end
            if (group.count or 1) < 1 then unknown.count = true end
        end
    end
end
for _, list in pairs(Supplies4UsLoot) do
    for _, entry in ipairs(list) do if not exists("item", entry[1]) then unknown[entry[1]] = true end end
end
local names = {}
for name in pairs(unknown) do names[#names + 1] = name end
check("all items, vehicles and outfits exist " .. table.concat(names, " "), #names == 0)

local crash, group = events["Supplies4Us.CarCrash"].when.randomDays, events["Supplies4Us.LostGroup"].when.randomDays
check("together one in 2 days, then one in 3", math.abs(1 / crash(20) + 1 / group(20) - 1 / 2) < 1e-9
    and math.abs(1 / crash(60) + 1 / group(60) - 1 / 3) < 1e-9)
local where = events["Supplies4Us.CarCrash"].where()
check("roads by default", #where.zones == 1 and where.zones[1] == "Nav" and where.avoid.safehouses == 50)
options.SurvivorZones, options.SurvivorBuildingDistance, options.SurvivorSafehouseDistance = "TownZone; Nav", 0, 0
where = events["Supplies4Us.CarCrash"].where()
check("towns and safehouses if the owner wants", #where.zones == 2 and where.zones[1] == "TownZone" and next(where.avoid) == nil)
options.GroupVehicles, options.SurvivorLoot, options.SurvivorZombies = "Some.Van; Base.Van=2.5", 0, 0
local what = events["Supplies4Us.LostGroup"].what()
local list = what.vehicles[1].script
check("vehicle list with and without weight", #list == 2 and list[1][1] == "Some.Van" and list[1][2] == 1 and list[2][2] == 2.5)
check("a multiplier of 0: no belongings", #what.vehicles[1].items == 0)
-- Counts the zombies, and checks that each vehicle has exactly one key, on somebody who is there.
local function getSurvivors(name, crash)
    local contents = events[name].what({ data = { crash = crash } })
    local keys, zombies, isRight = {}, 0, true
    for _, kind in ipairs({ "corpses", "zombies" }) do
        for _, group in ipairs(contents[kind] or {}) do
            if kind == "zombies" then zombies = zombies + group.count end
            if group.keyFor and (group.count or 1) > 0 then keys[group.keyFor] = (keys[group.keyFor] or 0) + 1 end
        end
    end
    for _, vehicle in ipairs(contents.vehicles) do if keys[vehicle.id] ~= 1 then isRight = false end end
    return zombies, isRight, #(contents.corpses or {})
end
local function checkSurvivors(name, multiplier, smallest, largest, bodies)
    options.SurvivorZombies = multiplier
    local ok = true
    for i, scene in ipairs({ { "CarCrash", "Single" }, { "CarCrash", "Side" }, { "LostGroup" } }) do
        for _ = 1, 100 do
            local zombies, isRight, corpses = getSurvivors("Supplies4Us." .. scene[1], scene[2])
            if not isRight or zombies < smallest[i] or zombies > largest[i] or corpses ~= bodies[i] then ok = false end
        end
    end
    check(name, ok)
end
checkSurvivors("no zombies if the owner wants, bodies have the keys", 0, { 0, 0, 0 }, { 0, 0, 0 }, { 1, 2, 1 })
checkSurvivors("a tiny multiplier leaves one with each key", 0.01, { 1, 2, 1 }, { 1, 2, 1 }, { 0, 1, 0 })
checkSurvivors("by default zombies have the keys", 1, { 2, 2, 5 }, { 4, 4, 9 }, { 0, 1, 0 })
options.SurvivorLoot = 1
local function getKinds(crash) return #events["Supplies4Us.CarCrash"].what({ data = { crash = crash } }).vehicles end
local function countSide()
    local count = 0
    for _ = 1, 1000 do
        local _, data = events["Supplies4Us.CarCrash"].where()
        if data.crash == "Side" then count = count + 1 end
    end
    return count
end
check("half of the crashes have two cars", math.abs(countSide() - 500) < 80 and getKinds("Side") == 2 and getKinds("Single") == 1)
options.SideCrashChance = 0
local none = countSide()
options.SideCrashChance = 100
check("none or all of them if the owner wants", none == 0 and countSide() == 1000)
local withSound = #events["Supplies4Us.CarCrash"].sounds()
options.CrashSound = false
check("the sound can be turned off", withSound == 1 and #events["Supplies4Us.CarCrash"].sounds() == 0)

-- The owner's list of items.
Events.OnInitGlobalModDataHandler()
local example = files["loot.example.txt"]
check("without a file the mod's own lists count, and an example is written", example:find("%[CarCrash%]") ~= nil
    and Supplies4UsLootFile.getList("carCrash") == Supplies4UsLoot.carCrash and #output == 0)
files["loot.txt"] = example
local function isSame(a, b)
    if #a ~= #b then return false end
    for i in ipairs(a) do for j = 1, 4 do if a[i][j] ~= b[i][j] then return false end end end
    return true
end
check("a copy of the example gives the same lists", isSame(Supplies4UsLootFile.getList("carCrash"), Supplies4UsLoot.carCrash)
    and isSame(Supplies4UsLootFile.getList("group"), Supplies4UsLoot.group) and #output == 0)
files["loot.txt"] = "\239\187\191[lostgroup]\r\n# food only\r\n  Base.Crisps=12.5 , 2 - 5 \r\nBase.Axe = 100\r\n"
    .. "Base.NoSuchThing = 5, 1\r\nBase.Axe\r\nBase.Axe = 5, 3-1\r\n[Planes]\r\nBase.Axe = 5, 1"
list = Supplies4UsLootFile.getList("group")
check("a list of the owner's own is read, whatever the spaces", #list == 2 and list[1][1] == "Base.Crisps" and list[1][2] == 12.5
    and list[1][3] == 2 and list[1][4] == 5 and list[2][2] == 100 and list[2][3] == 1 and list[2][4] == 1)
check("a section that is left out keeps the mod's list", Supplies4UsLootFile.getList("carCrash") == Supplies4UsLoot.carCrash)
check("each mistake is logged once with its line: " .. #output, #output == 5 and output[1]:find("line 5, no such item") ~= nil)
files["loot.txt"] = "[CarCrash]\n"
check("an empty section means no items", #Supplies4UsLootFile.getList("carCrash") == 0
    and #events["Supplies4Us.CarCrash"].what({ data = { crash = "Single" } }).vehicles[1].items == 0)

-- Planes.
local plane = events["Supplies4Us.PlaneCrash"]
local days = plane.when.randomDays
check("planes: one in 3 days, then fewer, then none", days(1) == 3 and days(20) == 3 and days(40) == 5.5 and days(59) < 8 and days(60) == nil)
check("false reports only after the planes", events["Supplies4Us.FalseReport"].when.randomDays(59) == nil
    and events["Supplies4Us.FalseReport"].when.randomDays(60) == 10 and events["Supplies4Us.FalseReport"].announce == "crash")
where = plane.where()
check("planes in fields, away from people", where.zones[1] == "FarmLand" and where.avoid.buildings == 30 and where.avoid.safehouses == 100)
local large = 0
for _ = 1, 2000 do
    local _, data = plane.where()
    if data.plane == "Transport" then large = large + 1 end
end
check("a third of the planes are large", math.abs(large - 700) < 100)
local function countFires(age, kind)
    worldHours = 100 + age
    return #plane.what({ worldHours = 100, data = { plane = kind } }).fires
end
check("flames for a day, smoke for two", countFires(1, "Transport") == 7 and countFires(25, "Transport") == 2 and countFires(49, "Transport") == 0
    and countFires(1, "Recon") == 4 and countFires(25, "Recon") == 1)
local isDifferent = true
for _ = 1, 200 do
    local ground = plane.what({ worldHours = 100, data = { plane = "Recon" } }).groundItems
    if ground[1].items[1][1] == ground[2].items[1][1] then isDifferent = false end
end
local guns = { Survey = 0, Explore = 0 }
for _ = 1, 2000 do
    local contents = plane.what({ worldHours = 100, data = { plane = "Recon" } })
    local first = contents.corpses[1] or contents.zombies[1]
    local who = first.outfit == "Camper" and "Explore" or "Survey"
    local hasGun = false
    local function look(items)
        for _, item in ipairs(items) do
            if item[1] == "Base.Pistol" or item[1] == "Base.Shotgun" or item[1] == "Base.HuntingRifle" then hasGun = true end
            if item.contains then look(item.contains) end
        end
    end
    for _, corpse in ipairs(contents.corpses) do look(corpse.items) end
    for _, group in ipairs(contents.groundItems) do look(group.items) end
    if hasGun then guns[who] = guns[who] + 1 end
end
check("explorers are armed, scouts hardly ever: " .. guns.Explore .. ", " .. guns.Survey, guns.Explore > 500 and guns.Survey < 200)
local crews, teams, isQuiet = {}, {}, true
for _ = 1, 500 do
    local contents = plane.what({ worldHours = 100, data = { plane = "Transport" } })
    local crew, soldiers = #contents.corpses, 0
    for _, group in ipairs(contents.zombies) do
        if group.outfit == "AirCrew" then crew = crew + group.count end
        if group.outfit == "ArmyCamoGreen" then soldiers = soldiers + group.count end
    end
    if crew ~= 4 then crews.wrong = true end
    teams[soldiers] = (teams[soldiers] or 0) + 1
    crews[#contents.corpses] = true
    contents = plane.what({ worldHours = 100, data = { plane = "Recon" } })
    for _, group in ipairs(contents.zombies) do if not group.outfit then isQuiet = false end end
    if #contents.corpses + #contents.zombies > 3 or #contents.corpses + #contents.zombies < 1 then crews.wrong = true end
end
check("a crew of four, from all dead to all risen", not crews.wrong and crews[0] and crews[4])
check("four soldiers or none", teams[0] > 200 and teams[4] > 200 and teams[0] + teams[4] == 500)
check("nobody comes to a small plane", isQuiet)
check("two different bags", isDifferent)
local function countAttracted(contents)
    local count = 0
    for _, group in ipairs(contents.zombies) do if not group.outfit then count = count + group.count end end
    return count
end
local function getAttracted(multiplier)
    options.PlaneZombies = multiplier
    return countAttracted(plane.what({ worldHours = 100, data = { plane = "Transport" } })),
        countAttracted(events["Supplies4Us.FalseReport"].what({ worldHours = 100 }))
end
local atCrash, atReport = getAttracted(0)
check("a multiplier of 0: the noise attracts nobody", atCrash == 0 and atReport == 0)
atCrash, atReport = getAttracted(0.01)
check("a tiny multiplier leaves one", atCrash == 1 and atReport == 1)
options.PlaneZombies = 1
local function countSounds(kind) return #plane.sounds({ data = { plane = kind } }) end
local function getReach(kind) return plane.sounds({ data = { plane = kind } })[1].attracts end
check("a large plane attracts the dead from farther", countSounds("Transport") == 2 and countSounds("Recon") == 2 and getReach("Transport") > getReach("Recon"))
options.PlaneSound = false
check("the explosion can be turned off", countSounds("Transport") == 1 and countSounds("Recon") == 1)

-- Preparing for removal.
local saved = {}
ModData = {
    exists = function(name) return saved[name] ~= nil end,
    getOrCreate = function(name) saved[name] = saved[name] or {} return saved[name] end,
    remove = function(name) saved[name] = nil end,
}
local cancelled, isFar, fires = {}, true, 3
OpenSupplies.getPending = function() return { { id = 1, type = "Supplies4Us.LostGroup" }, { id = 2, type = "Other.Event" } } end
OpenSupplies.cancel = function(id) cancelled[#cancelled + 1] = id end
OpenSuppliesFlames = { find = function(square) return square.x == 500 and square.y == 500 and fires > 0 and "fire" or nil end }
function getSquare(x, y)
    if isFar and x > 900 then return nil end
    return { x = x, y = y, transmitRemoveItemFromSquare = function() fires = 0 end }
end
local function newVehicle(id, script, x, y)
    local vehicle = { isGone = false, isRemoved = false }
    function vehicle.getScriptName() return script end
    function vehicle.getSqlId() return id end
    function vehicle.getX() return x end
    function vehicle.getY() return y end
    function vehicle:isRemovedFromWorld() return self.isGone end
    function vehicle:permanentlyRemove() self.isRemoved, self.isGone = true, true end
    Events.OnSpawnVehicleStartHandler(vehicle)
    return vehicle
end
local near, car = newVehicle(1, "Base.Supplies4UsReconBurnt", 505, 505), newVehicle(2, "Base.VanBurnt", 506, 506)
local wing, far = newVehicle(3, "Base.Supplies4UsReconWingBurnt", 508, 505), newVehicle(4, "Base.Supplies4UsReconBurnt", 1000, 1000)
Events.EveryOneMinuteHandler()
far.isGone = true
Events.EveryOneMinuteHandler()
check("wrecks are remembered, and nothing vanishes unasked", #Supplies4UsRemoval.getPlaces() == 2 and not near.isRemoved and #cancelled == 0 and fires == 3)
options.PrepareRemoval, files["loot.example.txt"] = true, "x"
Events.EveryOneMinuteHandler()
check("wrecks and their fires vanish, other vehicles stay", near.isRemoved and wing.isRemoved and not car.isRemoved and fires == 0)
check("only the events of this mod are cancelled, the example is deleted", #cancelled == 1 and cancelled[1] == 1 and files["loot.example.txt"] == nil)
local left = Supplies4UsRemoval.getPlaces()
check("the far one is still listed", #left == 1 and left[1].x == 1000)
check("no new events", days(1) == nil and crash(1) == nil and group(60) == nil and events["Supplies4Us.FalseReport"].when.randomDays(60) == nil)
isFar = false
Events.EveryOneMinuteHandler()
check("nothing of the mod is left in the saved data", saved.Supplies4Us == nil and #Supplies4UsRemoval.getPlaces() == 0)
options.PrepareRemoval = false
check("events come back if it is turned off", days(1) == 3)
if failed > 0 then os.exit(1) end
