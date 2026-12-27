-- Supplies4Us: planes that came down, and survivors who did not make it. OpenSupplies does the rest.
if isClient() then return end

require "OpenSupplies"
require "Supplies4UsLoot"
require "Supplies4UsLootFile"
require "Supplies4UsPlanes"

-- Read when an event needs them: the options are not final while the files load.
local function getOptions() return SandboxVars.Supplies4Us end

local function getInterval(early, late)
    return function(day)
        local options = getOptions()
        -- 0 means none, as in the engine.
        return day < options.LateDay and options[early] or options[late]
    end
end

local function split(text)
    local parts = {}
    for part in string.gmatch(text, "[^;%s]+") do table.insert(parts, part) end
    return parts
end

-- "Base.Van=3;Base.SUV" becomes { { "Base.Van", 3 }, { "Base.SUV", 1 } }.
local function readVehicles(text)
    local vehicles = {}
    for _, part in ipairs(split(text)) do
        local name, weight = string.match(part, "^([^=]+)=([%d%.]+)$")
        table.insert(vehicles, { name or part, tonumber(weight) or 1 })
    end
    return vehicles
end

-- 'who': the first word of the options, "Survivor" or "Plane".
local function getPlace(who)
    local options = getOptions()
    local buildings, safehouses = options[who .. "BuildingDistance"], options[who .. "SafehouseDistance"]
    return {
        zones = split(options[who .. "Zones"]),
        avoid = { buildings = buildings > 0 and buildings or nil, safehouses = safehouses > 0 and safehouses or nil },
    }
end

local function getSurvivorPlace() return getPlace("Survivor") end

local function pickLoot(name) return Supplies4UsLootFile.pick(name, getOptions().SurvivorLoot) end

local function pickCount(smallest, largest)
    return math.max(1, math.floor(ZombRand(smallest, largest + 1) * getOptions().SurvivorZombies + 0.5))
end

local function pickOne(list) return list[ZombRand(#list) + 1] end

local SURVIVOR_OUTFITS = { "Generic01", "Generic02", "Generic03", "Generic04", "Generic05", "Tourist" }

local function newCrashedCar(id)
    return {
        id = id,
        script = readVehicles(getOptions().CrashVehicles),
        condition = ZombRand(35, 56),
        rust = ZombRandFloat(0, 0.3),
        fuel = ZombRandFloat(0.05, 0.4),
    }
end

-- The kinds of car crashes. 'straight' is the piece of road that one needs, if any.
local crashes = {}

-- They hit something, or somebody. The car runs again after small repairs.
crashes.Single = {
    getContents = function()
        local car = newCrashedCar("car")
        car.items = pickLoot("carCrash")
        return {
            vehicles = { car },
            zombies = { { outfit = pickOne(SURVIVOR_OUTFITS), count = pickCount(2, 4), keyFor = "car" } },
        }
    end,
}

-- One car drove into the side of another. Those in the other one had the better chance to get out alive.
crashes.Side = {
    straight = { length = 16, width = 6 },
    getContents = function()
        local isFromLeft = ZombRand(2) == 0
        local victim, other = newCrashedCar("victim"), newCrashedCar("other")
        victim.at = { along = 0, across = 0, angle = (isFromLeft and 90 or -90) + ZombRand(-20, 21) }
        -- The other car comes from behind the middle of the scene: that is the right side of a car facing right.
        victim.smashed = isFromLeft and "Right" or "Left"
        other.at = { along = -8, across = ZombRandFloat(-0.7, 0.7), angle = ZombRand(-10, 11) }
        other.hits = "victim"
        other.smashed = "Front"
        victim.items = pickLoot("carCrash")
        return {
            vehicles = { victim, other },
            corpses = { { outfit = pickOne(SURVIVOR_OUTFITS), at = { along = 2, across = isFromLeft and 1 or -1 }, blood = 10 } },
            zombies = {
                { outfit = pickOne(SURVIVOR_OUTFITS), count = pickCount(1, 2), keyFor = "victim", at = { along = 3 } },
                { outfit = pickOne(SURVIVOR_OUTFITS), count = pickCount(1, 2), keyFor = "other", at = { along = -4, across = 3 } },
            },
        }
    end,
}

local function getCrashSounds()
    if not getOptions().CrashSound then return {} end
    return { { sound = "VehicleCrash2", when = "placed" } }
end

local function pickCrash()
    return ZombRandFloat(0, 100) < getOptions().SideCrashChance and "Side" or "Single"
end

local function getCrashPlace(name)
    local place = getSurvivorPlace()
    place.straight = crashes[name].straight
    return place
end

OpenSupplies.register("Supplies4Us.CarCrash", {
    when = { randomDays = getInterval("CarCrashDays", "CarCrashDaysLate") },
    where = function()
        local name = pickCrash()
        return getCrashPlace(name), { crash = name }
    end,
    what = function(event)
        local crash = event.data and crashes[event.data.crash] or crashes.Single
        return crash.getContents()
    end,
    sounds = getCrashSounds,
})

-- Each kind on its own, for admins. These never start by themselves.
for name, crash in pairs(crashes) do
    OpenSupplies.register("Supplies4Us.CarCrash." .. name, {
        where = function() return getCrashPlace(name) end,
        what = crash.getContents,
        sounds = getCrashSounds,
    })
end

-- They had everything they needed, except luck. Their vehicle is fine, and one of them still has the key.
OpenSupplies.register("Supplies4Us.LostGroup", {
    when = { randomDays = getInterval("GroupDays", "GroupDaysLate") },
    where = getSurvivorPlace,
    what = function()
        return {
            vehicles = { {
                id = "van",
                script = readVehicles(getOptions().GroupVehicles),
                condition = ZombRand(80, 96),
                rust = 0,
                fuel = ZombRandFloat(0.4, 0.9),
                items = pickLoot("group"),
            } },
            zombies = { {
                outfit = pickOne({ "Evacuee", "Backpacker", "Camper", "Survivalist" }),
                count = pickCount(5, 9),
                keyFor = "van",
            } },
        }
    end,
})

-- Planes stop falling at the late day. The interval grows from the first to the second option until then.
local PLANES_DECLINE_DAY = 20

local function getPlaneInterval(day)
    local options = getOptions()
    if day >= options.LateDay then return nil end
    local early, late = options.PlaneDays, options.PlaneDaysLate
    if early <= 0 or late <= 0 or day <= PLANES_DECLINE_DAY then return early end
    return early + (late - early) * (day - PLANES_DECLINE_DAY) / (options.LateDay - PLANES_DECLINE_DAY)
end

local planes = { Transport = Supplies4UsPlanes.getTransport, Recon = Supplies4UsPlanes.getRecon }

local function getPlanePlace() return getPlace("Plane") end

-- Everybody hears it when it happens. After a large plane, the dead nearby follow when the place is loaded, as if they
-- had heard it too. A small one makes less noise.
local function getPlaneSounds(plane)
    local isLarge = plane == "Transport"
    local sounds = {}
    if isLarge then table.insert(sounds, { when = "placed", attracts = 80 }) end
    if getOptions().PlaneSound then
        table.insert(sounds, { sound = "PipeBombExplode", when = "started", distance = "all", volume = isLarge and 1 or 0.6 })
    end
    return sounds
end

OpenSupplies.register("Supplies4Us.PlaneCrash", {
    when = { randomDays = getPlaneInterval },
    where = function()
        local isTransport = ZombRandFloat(0, 100) < getOptions().TransportChance
        return getPlanePlace(), { plane = isTransport and "Transport" or "Recon" }
    end,
    what = function(event)
        return (event.data and planes[event.data.plane] or planes.Recon)(event)
    end,
    sounds = function(event) return getPlaneSounds(event.data and event.data.plane) end,
    announce = "crash",
})

for name, getContents in pairs(planes) do
    OpenSupplies.register("Supplies4Us.PlaneCrash." .. name, {
        where = getPlanePlace,
        what = getContents,
        sounds = function() return getPlaneSounds(name) end,
        announce = "crash",
    })
end

-- Later on, mods that announce crashes, such as a radio station, are told of some that never happened.
OpenSupplies.register("Supplies4Us.FalseReport", {
    when = {
        randomDays = function(day)
            local options = getOptions()
            return day >= options.LateDay and options.FalseReportDays or nil
        end,
    },
    where = getPlanePlace,
    what = Supplies4UsPlanes.getFalseReport,
    announce = "crash",
})
