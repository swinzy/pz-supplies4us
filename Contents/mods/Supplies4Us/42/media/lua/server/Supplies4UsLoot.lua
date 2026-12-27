-- What survivors carried, unless the server owner has a file of their own (Supplies4UsLootFile.lua): { item, chance in percent, smallest number, largest number }.
if isClient() then return end

Supplies4UsLoot = {
    -- People who left in a hurry.
    carCrash = {
        { "Base.Bag_DuffelBag", 50, 1, 1 }, { "Base.Bag_NormalHikingBag", 25, 1, 1 },
        { "Base.WaterBottle", 70, 1, 3 }, { "Base.Crisps", 50, 1, 3 }, { "Base.TinnedBeans", 50, 1, 3 },
        { "Base.TinnedSoup", 40, 1, 2 }, { "Base.GranolaBar", 40, 1, 4 }, { "Base.PeanutButter", 20, 1, 1 },
        { "Base.TinOpener", 25, 1, 1 }, { "Base.Bandage", 40, 1, 3 }, { "Base.Pills", 25, 1, 1 },
        { "Base.BathTowel", 30, 1, 2 }, { "Base.ToiletPaper", 30, 1, 2 }, { "Base.Soap2", 25, 1, 1 },
        { "Base.HandTorch", 30, 1, 1 }, { "Base.Battery", 35, 1, 3 }, { "Base.Lighter", 25, 1, 1 },
        { "Base.LugWrench", 50, 1, 1 }, { "Base.Jack", 50, 1, 1 }, { "Base.Doll", 10, 1, 1 },
        { "Base.Photo", 20, 1, 2 }, { "Base.BaseballBat", 10, 1, 1 },
    },
    -- People who packed for a long way.
    group = {
        { "Base.Bag_BigHikingBag", 70, 1, 2 }, { "Base.Bag_NormalHikingBag", 60, 1, 2 }, { "Base.Bag_DuffelBag", 60, 1, 2 },
        { "Base.SleepingBag_Green_Packed", 70, 1, 3 }, { "Base.CampingTentKit2_Packed", 50, 1, 1 },
        { "Base.WaterBottle", 90, 2, 6 }, { "Base.TinnedBeans", 80, 2, 6 }, { "Base.TinnedSoup", 80, 2, 5 },
        { "Base.CannedChili", 60, 1, 4 }, { "Base.CannedCorn", 60, 1, 4 }, { "Base.Rice", 50, 1, 2 },
        { "Base.Pasta", 50, 1, 2 }, { "Base.BeefJerky", 40, 1, 3 }, { "Base.Dogfood", 15, 1, 3 },
        { "Base.TinOpener", 70, 1, 1 }, { "Base.Pot", 50, 1, 1 }, { "Base.KitchenKnife", 40, 1, 1 },
        { "Base.FirstAidKit", 50, 1, 1 }, { "Base.Bandage", 60, 2, 5 }, { "Base.Disinfectant", 40, 1, 1 },
        { "Base.Matches", 60, 1, 2 }, { "Base.HandTorch", 60, 1, 2 }, { "Base.Battery", 60, 2, 6 },
        { "Base.Rope", 40, 1, 2 }, { "Base.DuctTape", 40, 1, 1 }, { "Base.Hammer", 40, 1, 1 },
        { "Base.Screwdriver", 40, 1, 1 }, { "Base.Wrench", 30, 1, 1 }, { "Base.TirePump", 40, 1, 1 },
        { "Base.PetrolCan", 50, 1, 1 }, { "Base.Axe", 20, 1, 1 }, { "Base.BaseballBat", 25, 1, 1 },
        { "Base.Photo", 40, 1, 4 },
    },
}
