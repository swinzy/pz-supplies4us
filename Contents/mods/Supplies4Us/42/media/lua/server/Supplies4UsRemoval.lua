-- Prepares a world for the removal of this mod. Without it, the game turns each part of a plane into some burnt car when it
-- loads the place, for good. Lua cannot load a place, so the parts vanish where players go, and admins see where that is.
if isClient() then return end

require "OpenSupplies"
require "Supplies4UsLootFile"

Supplies4UsRemoval = {}

local MODULE = "Supplies4Us"
local EVENT_PREFIX = "Supplies4Us."
-- The game's name for the parts of planes begins with this.
local WRECK_PREFIX = "Base.Supplies4Us"
-- The fires of a plane are not farther from any of its parts.
local FIRE_DISTANCE = 20

-- Parts of planes in the loaded part of the world.
local loaded = {}
local isExampleDeleted = false

function Supplies4UsRemoval.isActive() return SandboxVars.Supplies4Us.PrepareRemoval == true end

-- Where parts of planes were last seen: { x, y } by their number in the game's list of vehicles.
local function getPlaces()
    local data = ModData.getOrCreate(MODULE)
    data.wrecks = data.wrecks or {}
    return data.wrecks
end

-- Called for new vehicles and for those that are loaded.
local function onVehicle(vehicle)
    if string.sub(vehicle:getScriptName(), 1, #WRECK_PREFIX) == WRECK_PREFIX then loaded[vehicle] = true end
end

local function updateLoaded()
    for vehicle in pairs(loaded) do
        if vehicle:isRemovedFromWorld() then
            loaded[vehicle] = nil
        elseif vehicle:getSqlId() >= 0 then
            getPlaces()[tostring(vehicle:getSqlId())] = { x = math.floor(vehicle:getX()), y = math.floor(vehicle:getY()) }
        end
    end
end

local function cancelEvents()
    for _, event in ipairs(OpenSupplies.getPending()) do
        if string.sub(event.type, 1, #EVENT_PREFIX) == EVENT_PREFIX then OpenSupplies.cancel(event.id) end
    end
end

local function removeWrecks()
    local count = 0
    for vehicle in pairs(loaded) do
        vehicle:permanentlyRemove()
        loaded[vehicle] = nil
        count = count + 1
    end
    return count
end

local function isLoaded(place)
    for x = -FIRE_DISTANCE, FIRE_DISTANCE, FIRE_DISTANCE do
        for y = -FIRE_DISTANCE, FIRE_DISTANCE, FIRE_DISTANCE do
            if not getSquare(place.x + x, place.y + y, 0) then return false end
        end
    end
    return true
end

local function removeFires(place)
    for x = place.x - FIRE_DISTANCE, place.x + FIRE_DISTANCE do
        for y = place.y - FIRE_DISTANCE, place.y + FIRE_DISTANCE do
            local square = getSquare(x, y, 0)
            local fire = square and OpenSuppliesFlames.find(square)
            if fire then square:transmitRemoveItemFromSquare(fire) end
        end
    end
end

-- A place is done when all around it was loaded, also if somebody took the wreck apart before.
local function cleanPlaces()
    local places = getPlaces()
    local done = {}
    for id, place in pairs(places) do
        if isLoaded(place) then
            removeFires(place)
            table.insert(done, id)
        end
    end
    for _, id in ipairs(done) do places[id] = nil end
    return #done
end

local function update()
    updateLoaded()
    if not Supplies4UsRemoval.isActive() then return end
    if not isExampleDeleted then
        isExampleDeleted = true
        Supplies4UsLootFile.deleteExample()
    end
    cancelEvents()
    local removed = removeWrecks()
    local done = cleanPlaces()
    local places = Supplies4UsRemoval.getPlaces()
    if removed > 0 or done > 0 then
        print("[Supplies4Us] preparing for removal, parts of planes removed: " .. removed .. ", places left: " .. #places)
    end
    if #places == 0 then ModData.remove(MODULE) end
end

--- Where wrecks are left, as far as known. Parts of the same plane count once.
function Supplies4UsRemoval.getPlaces()
    local places = {}
    if not ModData.exists(MODULE) then return places end
    for _, wreck in pairs(getPlaces()) do
        local isNew = true
        for _, place in ipairs(places) do
            if math.abs(place.x - wreck.x) <= FIRE_DISTANCE and math.abs(place.y - wreck.y) <= FIRE_DISTANCE then isNew = false end
        end
        if isNew then table.insert(places, { x = wreck.x, y = wreck.y }) end
    end
    table.sort(places, function(a, b) return a.x < b.x or a.x == b.x and a.y < b.y end)
    return places
end

-- The admin menu asks for the places. Checked here, whatever the client shows.
local function onCommand(module, command, player)
    if module ~= MODULE or command ~= "wrecks" then return end
    if isServer() and not player:getRole():hasCapability(Capability.CreateStory) then return end
    local args = { places = Supplies4UsRemoval.getPlaces() }
    if isServer() then
        sendServerCommand(player, MODULE, "wrecks", args)
    else
        -- sendServerCommand does nothing in single player.
        triggerEvent("OnServerCommand", MODULE, "wrecks", args)
    end
end

Events.OnSpawnVehicleStart.Add(onVehicle)
Events.EveryOneMinute.Add(update)
Events.OnClientCommand.Add(onCommand)
