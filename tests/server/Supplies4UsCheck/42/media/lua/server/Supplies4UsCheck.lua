if isClient() then return end
require "OpenSupplies"

Events.EveryOneMinute.Add(function()
    local data = ModData.getOrCreate("Supplies4UsCheck")
    if data.started then return end
    data.started = true
    local types = require("Supplies4UsCheckKind") == "planes"
        and { "Supplies4Us.PlaneCrash.Transport", "Supplies4Us.PlaneCrash.Recon", "Supplies4Us.FalseReport" }
        or { "Supplies4Us.CarCrash", "Supplies4Us.CarCrash.Side", "Supplies4Us.LostGroup" }
    for _ = 1, 10 do
        for _, eventType in ipairs(types) do OpenSupplies.start(eventType) end
    end
    print("[Check] all started")
end)

Events.OnOpenSuppliesPlaced.Add(function(event, objects)
    local vehicle = objects.vehicles[1]
    local trunk, axes = 0, 0
    for i = 0, vehicle and vehicle:getPartCount() - 1 or -1 do
        local part = vehicle:getPartByIndex(i)
        if part:getId():find("TruckBed") and part:getItemContainer() then 
            trunk = part:getItemContainer():getItems():size()
            axes = part:getItemContainer():getCountType("Base.Axe")
        end
    end
    if event.type == "Supplies4Us.FalseReport" or string.find(event.type, "PlaneCrash", 1, true) then
        local isComplete
        if event.type == "Supplies4Us.FalseReport" then
            isComplete = #objects.vehicles == 0 and #objects.zombies >= 12
        elseif string.find(event.type, "Transport", 1, true) then
            isComplete = #objects.vehicles >= 4 and #objects.containers >= 3 and #objects.fires == 7
                and #objects.corpses + #objects.zombies >= 14 and #objects.groundItems >= 2
        else
            isComplete = #objects.vehicles == 2 and #objects.groundItems >= 2 and #objects.fires == 4
                and #objects.corpses + #objects.zombies >= 1 and #objects.corpses + #objects.zombies <= 3
        end
        local inside = ""
        for _, item in ipairs(objects.groundItems) do
            if instanceof(item, "InventoryContainer") then
                inside = inside .. " " .. item:getType() .. "=" .. item:getInventory():getItems():size()
            end
        end
        for _, crate in ipairs(objects.containers) do inside = inside .. " crate=" .. crate:getContainer():getItems():size() end
        print("[Check] " .. event.type .. " at " .. event.x .. "," .. event.y .. " vehicles=" .. #objects.vehicles .. " zombies="
            .. #objects.zombies .. " corpses=" .. #objects.corpses .. " fires=" .. #objects.fires .. " ground=" .. #objects.groundItems
            .. inside .. " direction=" .. event.direction .. " complete=" .. tostring(isComplete))
        return
    end
    local isSide = event.type == "Supplies4Us.CarCrash.Side" or event.data and event.data.crash == "Side"
    local isComplete = #objects.vehicles == (isSide and 2 or 1) and #objects.zombies >= (isSide and 2 or 1)
        and #objects.corpses == (isSide and 1 or 0)
    print("[Check] " .. event.type .. " at " .. event.x .. "," .. event.y .. " vehicle="
        .. (vehicle and vehicle:getScriptName() or "none") .. " trunk=" .. trunk .. " axes=" .. axes .. " zombies=" .. #objects.zombies
        .. " vehicles=" .. #objects.vehicles .. " direction=" .. event.direction .. " complete=" .. tostring(isComplete))
end)
