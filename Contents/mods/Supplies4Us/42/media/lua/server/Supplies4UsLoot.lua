-- What people and planes carried, unless the server owner has a file of their own (Supplies4UsLootFile.lua): { item, chance in percent, smallest number, largest number }.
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
    -- The cargo of a large plane, for each of its crates.
    planeMedical = {
        { "Base.BandageBox", 50, 1, 2 }, { "Base.AlcoholBandage", 60, 2, 6 }, { "Base.AlcoholWipes", 50, 1, 3 },
        { "Base.Disinfectant", 50, 1, 2 }, { "Base.Antibiotics", 45, 1, 3 }, { "Base.Pills", 60, 1, 3 },
        { "Base.PillsVitamins", 30, 1, 2 }, { "Base.PillsBeta", 20, 1, 1 }, { "Base.PillsSleepingTablets", 20, 1, 1 },
        { "Base.SutureNeedle", 50, 1, 4 }, { "Base.SutureNeedleHolder", 30, 1, 1 }, { "Base.Tweezers", 30, 1, 1 },
        { "Base.Splint", 30, 1, 2 }, { "Base.Scalpel", 25, 1, 2 }, { "Base.Stethoscope", 10, 1, 1 },
        { "Base.FirstAidKit_Military", 40, 1, 1 },
    },
    -- Few weapons, more to feed them with.
    planeWeapons = {
        { "Base.AssaultRifle", 12, 1, 1 }, { "Base.AssaultRifle2", 6, 1, 1 }, { "Base.Pistol", 25, 1, 2 },
        { "Base.Shotgun", 10, 1, 1 }, { "Base.556Clip", 35, 1, 3 }, { "Base.M14Clip", 12, 1, 2 },
        { "Base.9mmClip", 35, 1, 3 }, { "Base.556Box", 45, 1, 3 }, { "Base.308Box", 25, 1, 2 },
        { "Base.Bullets9mmBox", 45, 1, 3 }, { "Base.ShotgunShellsBox", 30, 1, 2 }, { "Base.FightingKnife", 20, 1, 2 },
        { "Base.Vest_BulletArmy", 15, 1, 1 }, { "Base.Hat_Army", 20, 1, 1 }, { "Base.HolsterSimple_Green", 20, 1, 1 },
        { "Base.Bag_ALICEpack_Army", 15, 1, 1 },
    },
    -- Food and other things that somebody waited for.
    planeGoods = {
        { "Base.WaterRationCan", 70, 3, 8 }, { "Base.TinnedBeans", 50, 2, 6 }, { "Base.CannedBolognese", 45, 2, 5 },
        { "Base.CannedChili", 45, 2, 5 }, { "Base.CannedCorn", 40, 2, 4 }, { "Base.TunaTin", 40, 2, 5 },
        { "Base.Rice", 35, 1, 3 }, { "Base.Sugar", 25, 1, 2 }, { "Base.Coffee2", 35, 1, 2 },
        { "Base.TinOpener", 35, 1, 2 }, { "Base.Soap2", 35, 1, 4 }, { "Base.ToiletPaper", 35, 2, 4 },
        { "Base.Matches", 35, 1, 4 }, { "Base.Candle", 30, 1, 4 }, { "Base.Battery", 40, 2, 6 },
        { "Base.HandTorch", 30, 1, 2 }, { "Base.SleepingBag_Camo_Packed", 25, 1, 2 }, { "Base.Tarp", 25, 1, 2 },
    },
    -- For machines and radios.
    planeParts = {
        { "Base.ElectronicsScrap", 70, 3, 10 }, { "Base.ElectricWire", 40, 1, 3 }, { "Base.Amplifier", 25, 1, 2 },
        { "Base.RadioReceiver", 30, 1, 2 }, { "Base.RadioTransmitter", 25, 1, 2 }, { "Base.Battery", 40, 2, 6 },
        { "Base.EngineParts", 40, 3, 10 }, { "Base.CarBattery2", 25, 1, 1 }, { "Base.SmallSheetMetal", 45, 2, 5 },
        { "Base.SheetMetal", 30, 1, 3 }, { "Base.MetalPipe", 35, 1, 3 }, { "Base.Wire", 35, 1, 2 },
        { "Base.ScrewsBox", 40, 1, 2 }, { "Base.WeldingRods", 30, 1, 2 }, { "Base.PropaneTank", 15, 1, 1 },
        { "Base.BlowTorch", 25, 1, 1 }, { "Base.WeldingMask", 20, 1, 1 }, { "Base.Wrench", 30, 1, 1 },
        { "Base.PipeWrench", 20, 1, 1 }, { "Base.Toolbox", 20, 1, 1 },
    },
    -- Around a large plane.
    planeDebris = {
        { "Base.ScrapMetal", 80, 2, 6 }, { "Base.SmallSheetMetal", 50, 1, 3 }, { "Base.Extinguisher", 50, 1, 1 },
        { "Base.DuctTape", 35, 1, 2 }, { "Base.Tarp", 30, 1, 1 }, { "Base.WaterRationCan", 35, 1, 3 },
        { "Base.SleepingBag_Green_Packed", 20, 1, 1 },
        { "Base.Clipboard", 35, 1, 1 }, { "Base.Headphones", 30, 1, 1 }, { "Base.ManPackRadio", 8, 1, 1 },
        { "Base.Rope", 25, 1, 1 },
    },
    -- In the bags of the crew.
    planeBag = {
        { "Base.WaterRationCan", 60, 1, 3 }, { "Base.BeefJerky", 40, 1, 2 }, { "Base.GranolaBar", 45, 1, 4 },
        { "Base.HandTorch", 50, 1, 1 }, { "Base.Battery", 50, 1, 4 }, { "Base.WalkieTalkie5", 35, 1, 1 },
        { "Base.AlcoholBandage", 40, 1, 3 }, { "Base.Map", 40, 1, 1 }, { "Base.CompassDirectional", 30, 1, 1 },
        { "Base.Pistol", 15, 1, 1 }, { "Base.9mmClip", 25, 1, 2 }, { "Base.FightingKnife", 20, 1, 1 },
        { "Base.Rope", 25, 1, 1 }, { "Base.DuctTape", 30, 1, 1 }, { "Base.Screwdriver", 30, 1, 1 },
    },
    -- On the bodies.
    planeCrew = {
        { "Base.Glasses_Aviators", 35, 1, 1 }, { "Base.Pistol", 20, 1, 1 }, { "Base.9mmClip", 20, 1, 2 },
        { "Base.WalkieTalkie5", 25, 1, 1 }, { "Base.HandTorch", 35, 1, 1 }, { "Base.Lighter", 25, 1, 1 },
        { "Base.Notebook", 20, 1, 1 }, { "Base.Photo", 25, 1, 1 },
    },
    -- The small plane of somebody who was paid to look.
    scout = {
        { "Base.Pistol", 12, 1, 1 }, { "Base.9mmClip", 12, 1, 1 },
        { "Base.CameraExpensive", 80, 1, 1 }, { "Base.CameraFilm", 80, 2, 5 }, { "Base.MuldraughMap", 40, 1, 1 },
        { "Base.WestpointMap", 40, 1, 1 }, { "Base.RiversideMap", 30, 1, 1 }, { "Base.RosewoodMap", 30, 1, 1 },
        { "Base.LouisvilleMap1", 20, 1, 1 }, { "Base.Notebook", 70, 1, 2 }, { "Base.Pen", 60, 1, 2 },
        { "Base.Clipboard", 50, 1, 1 }, { "Base.CompassDirectional", 60, 1, 1 }, { "Base.WalkieTalkie4", 50, 1, 1 },
        { "Base.RadioReceiver", 30, 1, 1 }, { "Base.ElectronicsScrap", 40, 1, 4 }, { "Base.Battery", 50, 1, 4 },
        { "Base.AlcoholBandage", 50, 1, 3 }, { "Base.Pills", 40, 1, 1 }, { "Base.CanteenMilitaryFull", 50, 1, 1 },
        { "Base.Extinguisher", 50, 1, 1 }, { "Base.Wrench", 30, 1, 1 },
    },
    scoutBody = {
        { "Base.Glasses_Aviators", 40, 1, 1 }, { "Base.HandTorch", 35, 1, 1 }, { "Base.Lighter", 25, 1, 1 },
        { "Base.Notebook", 30, 1, 1 }, { "Base.Pen", 30, 1, 1 }, { "Base.Photo", 25, 1, 1 },
    },
    firstAidKit = {
        { "Base.AlcoholBandage", 90, 2, 4 }, { "Base.Disinfectant", 60, 1, 1 }, { "Base.SutureNeedle", 60, 1, 3 },
        { "Base.Antibiotics", 40, 1, 2 }, { "Base.Pills", 50, 1, 1 }, { "Base.Tweezers", 40, 1, 1 },
    },
    -- The small plane of somebody who should not have been here.
    explorerBody = {
        { "Base.Pistol", 25, 1, 1 }, { "Base.9mmClip", 30, 1, 2 }, { "Base.HuntingKnife", 40, 1, 1 },
        { "Base.HandTorch", 40, 1, 1 }, { "Base.Lighter", 35, 1, 1 }, { "Base.Photo", 25, 1, 1 },
    },
    explorer = {
        { "Base.Shotgun", 40, 1, 1 }, { "Base.ShotgunShellsBox", 55, 1, 2 }, { "Base.HuntingRifle", 15, 1, 1 },
        { "Base.308Box", 20, 1, 1 }, { "Base.Bullets9mmBox", 25, 1, 1 },
        { "Base.Camera", 70, 1, 1 }, { "Base.CameraFilm", 60, 1, 3 }, { "Base.Map", 50, 1, 1 },
        { "Base.WaterBottle", 80, 1, 3 }, { "Base.TinnedBeans", 60, 1, 3 }, { "Base.GranolaBar", 60, 1, 4 },
        { "Base.BeefJerky", 50, 1, 3 }, { "Base.Crisps", 40, 1, 2 }, { "Base.TinOpener", 40, 1, 1 },
        { "Base.Rope", 50, 1, 1 }, { "Base.Crowbar", 40, 1, 1 }, { "Base.HuntingKnife", 40, 1, 1 },
        { "Base.SleepingBag_Green_Packed", 50, 1, 1 }, { "Base.HandTorch", 60, 1, 1 }, { "Base.Battery", 50, 1, 3 },
        { "Base.Bandage", 50, 1, 3 }, { "Base.Whistle", 30, 1, 1 }, { "Base.ElectronicsScrap", 30, 1, 3 },
        { "Base.Extinguisher", 40, 1, 1 }, { "Base.DuctTape", 40, 1, 1 },
    },
}
