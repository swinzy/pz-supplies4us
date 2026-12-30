-- While a world is prepared for the removal of this mod, admins see in the world's context menu where wrecks are left.
local MODULE = "Supplies4Us"
local MAX_PLACES = 20

-- The last list from the server, nil before the first. It is asked for again each time the menu opens.
local places

local function isAllowed(player)
    if not isClient() then return true end
    local role = player:getRole()
    return role ~= nil and role:hasCapability(Capability.CreateStory)
end

local function isActive() return SandboxVars.Supplies4Us.PrepareRemoval == true end

local function goTo(player, place)
    if isClient() then
        SendCommandToServer("/teleportto " .. place.x .. "," .. place.y .. ",0")
    else
        player:teleportTo(place.x, place.y, 0)
    end
end

local function fillMenu(playerIndex, context, _, test)
    if test or not isActive() then return end
    local player = getSpecificPlayer(playerIndex)
    if not player or not isAllowed(player) then return end
    sendClientCommand(player, MODULE, "wrecks", {})
    if not places then return end
    local menu = ISContextMenu:getNew(context)
    context:addSubMenu(context:addOption(getText("ContextMenu_Supplies4Us_Wrecks", tostring(#places))), menu)
    for i = 1, math.min(#places, MAX_PLACES) do
        local place = places[i]
        menu:addOption(getText("ContextMenu_Supplies4Us_GoTo", tostring(place.x), tostring(place.y)), player, goTo, place)
    end
    if #places == 0 then menu:addOption(getText("ContextMenu_Supplies4Us_Done")).notAvailable = true end
end

-- So that the list is there when the menu opens for the first time.
local function ask()
    local player = getPlayer()
    if player and isActive() and isAllowed(player) then sendClientCommand(player, MODULE, "wrecks", {}) end
end

Events.OnServerCommand.Add(function(module, command, args)
    if module == MODULE and command == "wrecks" then places = args.places or {} end
end)
Events.OnFillWorldObjectContextMenu.Add(fillMenu)
Events.EveryOneMinute.Add(ask)
