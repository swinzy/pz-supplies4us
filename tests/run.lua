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
local outfits = io.open(media .. "/clothing/clothing.xml"):read("*a")

math.randomseed(1)
function isClient() return false end
function ZombRand(a, b) if b then return math.random(a, b - 1) end return math.random(0, a - 1) end
function ZombRandFloat(a, b) return a + math.random() * (b - a) end
function require(name) if name:find("^Supplies4UsLoot") then dofile(root .. "lua/server/" .. name .. ".lua") end end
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
for _, event in pairs(events) do
    for _ = 1, 300 do
        local what = event.what({ data = { crash = "Side" } })
        for _, vehicle in ipairs(what.vehicles) do
            for _, entry in ipairs(vehicle.script) do
                if not exists("vehicle", entry[1]) or entry[2] <= 0 then unknown[entry[1]] = true end
            end
        end
        for _, group in ipairs(what.zombies) do
            if not outfits:find("<m_Name>" .. group.outfit .. "</m_Name>", 1, true) then unknown[group.outfit] = true end
            if group.count < 1 then unknown.count = true end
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
check("multipliers of 0: no belongings, one zombie with the key", #what.vehicles[1].items == 0 and what.zombies[1].count == 1)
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
if failed > 0 then os.exit(1) end
