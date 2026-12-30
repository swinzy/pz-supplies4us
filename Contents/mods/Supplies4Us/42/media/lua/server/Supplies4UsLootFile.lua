-- Lets the server owner choose what people and planes carried, in a text file of the mod's own storage folder:
-- Zomboid/mod_storage/supplies4us/loot.txt
if isClient() then return end

require "Supplies4UsLoot"

Supplies4UsLootFile = {}

local FILE = "loot.txt"
local EXAMPLE_FILE = "loot.example.txt"

-- Sections of the file, and their lists in Supplies4UsLoot.
local SECTIONS = {
    { "CarCrash", "carCrash" }, { "LostGroup", "group" },
    { "PlaneMedical", "planeMedical" }, { "PlaneWeapons", "planeWeapons" }, { "PlaneGoods", "planeGoods" },
    { "PlaneParts", "planeParts" }, { "PlaneDebris", "planeDebris" }, { "PlaneCrew", "planeCrew" }, { "PlaneBag", "planeBag" },
    { "Scout", "scout" }, { "ScoutBody", "scoutBody" }, { "FirstAidKit", "firstAidKit" },
    { "Explorer", "explorer" }, { "ExplorerBody", "explorerBody" },
}

local HELP = {
    "# What people and planes carried. This is an example with the mod's own lists, written again at every start.",
    "# To use your own: copy this file, name the copy loot.txt, and change that one.",
    "# Changes count for the next event, without a restart.",
    "#",
    "# Item = chance in percent, number of items. For example:",
    "#   Base.WaterBottle = 70, 1-3",
    "# PlaneMedical, PlaneWeapons, PlaneGoods and PlaneParts: a large plane carried one of these, in each of its crates.",
    "# PlaneDebris lies around it. PlaneCrew is on the bodies, PlaneBag in their bags. Scout or Explorer flew the small plane, with the",
    "# things of ScoutBody or ExplorerBody on them.",
    "# FirstAidKit is in the military first aid kits.",
    "# A section that you leave out keeps the mod's own list. An empty section means no items.",
}

local function log(text) print("[Supplies4Us] " .. FILE .. ": " .. text) end

local function trim(text) return (string.gsub(string.gsub(text, "^%s+", ""), "%s+$", "")) end

-- Returns { item, chance, smallest number, largest number }, or nil and what is wrong.
local function readItem(line)
    local name, chance, count = string.match(line, "^([%w_%.]+)%s*=%s*([%d%.]+)%s*,?%s*([%d%s%-]*)$")
    chance = tonumber(chance)
    if not name or not chance then return nil, "not understood" end
    if count == "" then count = "1" end
    local smallest, largest = string.match(count, "^(%d+)%s*%-%s*(%d+)%s*$")
    if not smallest then smallest = string.match(count, "^(%d+)%s*$") end
    smallest = tonumber(smallest)
    largest = tonumber(largest) or smallest
    if not smallest or smallest < 1 or largest < smallest then return nil, "wrong number of items" end
    if not getScriptManager():getItem(name) then return nil, "no such item" end
    return { name, chance, smallest, largest }
end

-- Reads the owner's file. Returns the lists by name, or nil if there is no file, and the problems found.
local function read()
    local reader = getModStorage("Supplies4Us"):reader(FILE)
    if not reader then return nil, {} end
    local lists, problems = {}, {}
    local list
    local number = 0
    local line = reader:readLine()
    while line do
        number = number + 1
        -- Some editors put an invisible mark before the first line.
        if number == 1 then line = string.gsub(line, "^[^%[#%w%s]+", "") end
        line = trim(line)
        local section = string.match(line, "^%[%s*(%w+)%s*%]$")
        if line == "" or string.sub(line, 1, 1) == "#" then
            -- Nothing to read.
        elseif section then
            list = nil
            for _, names in ipairs(SECTIONS) do
                if string.lower(names[1]) == string.lower(section) then
                    lists[names[2]] = lists[names[2]] or {}
                    list = lists[names[2]]
                end
            end
            if not list then table.insert(problems, "line " .. number .. ", no such section: " .. line) end
        elseif list then
            local item, problem = readItem(line)
            if item then
                table.insert(list, item)
            else
                table.insert(problems, "line " .. number .. ", " .. problem .. ": " .. line)
            end
        else
            table.insert(problems, "line " .. number .. ", not in a section: " .. line)
        end
        line = reader:readLine()
    end
    reader:close()
    return lists, problems
end

-- Problems are logged once, until the file has other ones.
local lastProblems = ""

local function readAndLog()
    local lists, problems = read()
    local text = table.concat(problems, "\n")
    if text ~= lastProblems then
        for _, problem in ipairs(problems) do log("skipped " .. problem) end
        lastProblems = text
    end
    return lists
end

--- The owner's list, or else the mod's own.
-- @param name of a list in Supplies4UsLoot
function Supplies4UsLootFile.getList(name)
    local ok, lists = pcall(readAndLog)
    if not ok then
        log("cannot be read: " .. tostring(lists))
        lists = nil
    end
    return lists and lists[name] or Supplies4UsLoot[name]
end

--- Rolls the dice for each item of a list. Returns the items for OpenSupplies.
function Supplies4UsLootFile.pick(name, multiplier)
    local items = {}
    for _, entry in ipairs(Supplies4UsLootFile.getList(name)) do
        if ZombRandFloat(0, 100) < entry[2] * multiplier then
            table.insert(items, { entry[1], ZombRand(entry[3], entry[4] + 1) })
        end
    end
    return items
end

local function writeExample()
    local writer = getModStorage("Supplies4Us"):writer(EXAMPLE_FILE)
    if not writer then return end
    for _, line in ipairs(HELP) do writer:write(line .. "\n") end
    for _, names in ipairs(SECTIONS) do
        writer:write("\n[" .. names[1] .. "]\n")
        for _, item in ipairs(Supplies4UsLoot[names[2]]) do
            local count = item[3] == item[4] and tostring(item[3]) or item[3] .. "-" .. item[4]
            writer:write(item[1] .. " = " .. item[2] .. ", " .. count .. "\n")
        end
    end
    writer:close()
end

--- Before the mod is removed. The owner's own file stays.
function Supplies4UsLootFile.deleteExample()
    local ok, problem = pcall(function()
        local storage = getModStorage("Supplies4Us")
        if storage:exists(EXAMPLE_FILE) then storage:delete(EXAMPLE_FILE) end
    end)
    if not ok then print("[Supplies4Us] " .. EXAMPLE_FILE .. " not deleted: " .. tostring(problem)) end
end

-- At the start, so that the owner sees mistakes before the first event.
local function start()
    local ok, problem = pcall(writeExample)
    if not ok then print("[Supplies4Us] " .. EXAMPLE_FILE .. " not written: " .. tostring(problem)) end
    local isRead, lists = pcall(readAndLog)
    if isRead and lists then
        for _, names in ipairs(SECTIONS) do
            local list = lists[names[2]]
            log(names[1] .. ": " .. (list and #list .. " kinds of items" or "the mod's own list"))
        end
    elseif not isRead then
        log("cannot be read: " .. tostring(lists))
    end
end

Events.OnInitGlobalModData.Add(start)
