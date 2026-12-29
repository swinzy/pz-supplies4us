-- What is left of a plane that came down in a field. Nobody ever tells what it was doing here.
if isClient() then return end

require "Supplies4UsLootFile"

Supplies4UsPlanes = {}

-- Parts of planes are vehicles without wheels. The game takes "Burnt" in a name for a wreck: no key, no trunk.
local FRONT, TAIL = "Base.Supplies4UsTransportFrontBurnt", "Base.Supplies4UsTransportTailBurnt"
local WING_LEFT, WING_RIGHT = "Base.Supplies4UsTransportWingLeftBurnt", "Base.Supplies4UsTransportWingRightBurnt"
local RECON, RECON_WING = "Base.Supplies4UsReconBurnt", "Base.Supplies4UsReconWingBurnt"

local function getOptions() return SandboxVars.Supplies4Us end

local function pickOne(list) return list[ZombRand(#list) + 1] end

local function pickCount(smallest, largest)
    local multiplier = getOptions().PlaneZombies
    if multiplier <= 0 then return 0 end
    return math.max(1, math.floor(ZombRand(smallest, largest + 1) * multiplier + 0.5))
end

local function pickLoot(name) return Supplies4UsLootFile.pick(name, getOptions().PlaneLoot) end

-- The flames go out first, the smoke stays twice as long. Counted from the crash, however late somebody comes.
local function getFires(event, flames, smoke)
    local hours = getOptions().PlaneFireHours
    local age = getGameTime():getWorldAgeHours() - event.worldHours
    local fires = {}
    local function add(list, left)
        if left <= 0 then return end
        for _, fire in ipairs(list) do
            fire.hours = left
            table.insert(fires, fire)
        end
    end
    add(flames, hours - age)
    add(smoke, 2 * hours - age)
    return fires
end

-- Each of them died in the crash or got up again. Returns the bodies and the zombies, for OpenSupplies.
-- @param loot the list of what each body has
-- @param at where the bodies lie
local function getCrew(outfit, count, loot, at)
    local corpses, zombies = {}, {}
    for _ = 1, count do
        if ZombRand(2) == 0 then
            table.insert(corpses, { outfit = outfit, items = pickLoot(loot), blood = 10, at = at })
        else
            table.insert(zombies, { outfit = outfit, count = 1 })
        end
    end
    return corpses, zombies
end

-- What the crew of a large plane had with them. Easier to carry away than a crate.
local CREW_BAGS = {
    "Base.Bag_ProtectiveCaseBulkyMilitary", "Base.Bag_ProtectiveCaseMilitary", "Base.Bag_ProtectiveCaseSmallMilitary",
    "Base.Bag_ALICEpack_Army", "Base.Bag_Satchel_Military",
}
local CREW_SIZE = 4
local SOLDIERS = 4

-- One kind of cargo for each plane.
local CARGOES = { "planeMedical", "planeWeapons", "planeGoods", "planeParts" }

-- It broke in two. Its fuel was in the wings: it burns where they came off, and the engines smoke.
function Supplies4UsPlanes.getTransport(event)
    local cargo = pickOne(CARGOES)
    local supplies = {}
    -- Out of the broken hull and to its sides.
    for _, at in ipairs({ { along = 0, across = -1 }, { along = -1, across = 2 }, { along = -4, across = 4 }, { along = 5, across = 4 },
        { along = -9, across = 3 } }) do
        if #supplies < 3 or ZombRand(2) == 0 then
            table.insert(supplies, { container = "militaryCrate", items = pickLoot(cargo), at = at })
        end
    end
    local vehicles = {
        { id = "front", script = FRONT, at = { along = 5, angle = ZombRand(4, 13) } },
        { id = "tail", script = TAIL, at = { along = -5, angle = ZombRand(-18, -9) } },
        { id = "left", script = WING_LEFT, at = { along = 1, across = -6, angle = ZombRand(-78, -63) } },
        { id = "right", script = WING_RIGHT, at = { along = 0, across = 5, angle = ZombRand(108, 123) } },
    }
    -- Now and then it carried a vehicle, which did not fare well.
    if ZombRandFloat(0, 100) < getOptions().PlaneVehicleChance then
        table.insert(vehicles, {
            script = "Base.PickUpVan_Camo", at = { along = -12, across = 3, angle = ZombRand(20, 70) },
            condition = ZombRand(10, 26), rust = ZombRandFloat(0.2, 0.5), fuel = 0,
        })
    end
    local groundItems = { { items = pickLoot("planeDebris"), at = { along = -1, across = 3 }, scatter = true } }
    for _, at in ipairs({ { along = 9, across = 3 }, { along = -2, across = -3 }, { along = 4, across = 4 } }) do
        if #groundItems < 3 or ZombRand(2) == 0 then
            table.insert(groundItems, { items = { { pickOne(CREW_BAGS), contains = pickLoot("planeBag") } }, at = at })
        end
    end
    if ZombRand(2) == 0 then
        table.insert(groundItems, { items = { { "Base.FirstAidKit_Military", contains = pickLoot("firstAidKit") } }, at = { along = 8, across = -3 } })
    end
    local corpses, zombies = getCrew("AirCrew", CREW_SIZE, "planeCrew", { along = 9, across = 4 })
    -- Some planes had soldiers on board, always a whole team.
    if ZombRand(2) == 0 then table.insert(zombies, { outfit = "ArmyCamoGreen", count = SOLDIERS }) end
    -- Those who came to see what the noise was.
    table.insert(zombies, { count = pickCount(10, 18) })
    return {
        vehicles = vehicles,
        supplies = supplies,
        groundItems = groundItems,
        corpses = corpses,
        zombies = zombies,
        fires = getFires(event, {
            { look = "large", on = "front", at = { along = -1.9, across = -0.8, up = 2.6 } },
            { look = "small", on = "left", at = { along = -2.6, up = 0.7 } },
            { look = "small", on = "right", at = { along = -1.6, up = 0.7 } },
            { look = "large", at = { along = 0, across = 1 } },
            { look = "small", at = { along = -1, across = -3 } },
        }, {
            { look = "smoke", on = "left", at = { along = 1.1, across = 1.3, up = 0.8 } },
            { look = "smoke", on = "right", at = { along = -0.4, across = -1.2, up = 0.7 } },
        }),
    }
end

-- Whoever flew the small plane, their things tell more than anybody else will.
local FLYERS = {
    -- Paid to take pictures from above and fly home. Hardly ever armed.
    {
        outfit = "AirportWorkerTarmac", loot = "scout", body = "scoutBody", firstAid = "firstAidKit",
        bags = { "Base.Flightcase", "Base.Bag_SatchelPhoto", "Base.Bag_ProtectiveCaseMilitary", "Base.Bag_ALICEpack_Army" },
    },
    -- Had no business here, but meant to land and look around. Came with a gun.
    {
        outfit = "Camper", loot = "explorer", body = "explorerBody",
        bags = { "Base.Bag_DuffelBag", "Base.Bag_SatchelPhoto", "Base.Flightcase" },
    },
}

-- It came down on its nose and lost a wing. The engine smokes, and the fuel burns where the wing was.
function Supplies4UsPlanes.getRecon(event)
    local flyer = pickOne(FLYERS)
    -- Some things are still in the bags, the others lie around.
    local inBags, around = { {}, {} }, {}
    for _, item in ipairs(pickLoot(flyer.loot)) do
        local target = ZombRand(10) < 4 and around or pickOne(inBags)
        table.insert(target, item)
    end
    if flyer.firstAid and ZombRand(2) == 0 then
        table.insert(around, { "Base.FirstAidKit_Military", contains = pickLoot(flyer.firstAid) })
    end
    -- Two different ones of the bags.
    local first = ZombRand(#flyer.bags) + 1
    local second = (first + ZombRand(#flyer.bags - 1)) % #flyer.bags + 1
    -- Nobody else came: a small plane does not make much noise.
    local corpses, zombies = getCrew(flyer.outfit, ZombRand(1, 4), flyer.body, { along = 2, across = 3 })
    return {
        vehicles = {
            { id = "body", script = RECON, at = { angle = ZombRand(-10, 15) } },
            { id = "wing", script = RECON_WING, at = { along = -2, across = -4, angle = ZombRand(-65, -35) } },
        },
        corpses = corpses,
        zombies = zombies,
        groundItems = {
            { items = { { flyer.bags[first], contains = inBags[1] } }, at = { along = -1, across = 3 } },
            { items = { { flyer.bags[second], contains = inBags[2] } }, at = { along = 3, across = -2 } },
            { items = around, at = { along = -3, across = 2 }, scatter = true },
        },
        fires = getFires(event, {
            { look = "small", on = "body", at = { along = 0.7, across = -0.8, up = 1.2 } },
            { look = "small", on = "wing", at = { along = -1.6, up = 0.3 } },
            { look = "small", at = { along = -1, across = -2 } },
        }, { { look = "smoke", on = "body", at = { along = 2.6, up = 0.5 } } }),
    }
end

-- Somebody says that something came down here. Only the dead believed it.
function Supplies4UsPlanes.getFalseReport()
    return { zombies = { { count = pickCount(12, 20) } } }
end
