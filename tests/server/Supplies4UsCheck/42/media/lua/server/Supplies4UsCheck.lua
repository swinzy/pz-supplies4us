if isClient() then return end
require "OpenSupplies"

Events.EveryOneMinute.Add(function()
    local data = ModData.getOrCreate("Supplies4UsCheck")
    if data.started then return end
    data.started = true
    for _ = 1, 10 do
        OpenSupplies.start("Supplies4Us.CarCrash")
        OpenSupplies.start("Supplies4Us.CarCrash.Side")
        OpenSupplies.start("Supplies4Us.LostGroup")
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
    local isSide = event.type == "Supplies4Us.CarCrash.Side" or event.data and event.data.crash == "Side"
    local isComplete = #objects.vehicles == (isSide and 2 or 1) and #objects.zombies >= (isSide and 2 or 1)
        and #objects.corpses == (isSide and 1 or 0)
    print("[Check] " .. event.type .. " at " .. event.x .. "," .. event.y .. " vehicle="
        .. (vehicle and vehicle:getScriptName() or "none") .. " trunk=" .. trunk .. " axes=" .. axes .. " zombies=" .. #objects.zombies
        .. " vehicles=" .. #objects.vehicles .. " direction=" .. event.direction .. " complete=" .. tostring(isComplete))
end)
