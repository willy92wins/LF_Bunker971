class CfgPatches
{
    class LF_Bunker971
    {
        units[] = {"Land_lfb971_l01", "Land_lfb971_l02", "Land_lfb971_l03", "Land_lfb971_l04", "Land_lfb971_main", "Land_lfb971_exit"};
        weapons[] = {};
        requiredVersion = 0.1;
        requiredAddons[] = {"DZ_Data","DZ_Structures","DZ_Structures_Furniture","DZ_Structures_Military","DZ_Structures_Residential","DZ_Structures_Bliss_Underground","DZ_Structures_Bliss_Residential"};
    };
};
class CfgVehicles
{
    class HouseNoDestruct;
    class Land_lfb971_l01: HouseNoDestruct
    {
        scope = 2;
        displayName = "971 / 01 Контроль доступа";
        model = "\LF_Bunker971\models\lfb971_l01.p3d";
        autocenter = 0;
        class Doors
        {
            class Door1_Open
            {
                displayName = "Броневая дверь";
                component = "door1_open";
                soundPos = "door1_action";
                animPeriod = 3.60;
                initPhase = 0;
                initOpened = 0;
                soundOpen = "doorMetalGateOpen";
                soundClose = "doorMetalGateClose";
                soundLocked = "doorMetalGateRattle";
                soundOpenABit = "doorMetalGateOpenABit";
            };
        };
    };
    class Land_lfb971_l02: HouseNoDestruct
    {
        scope = 2;
        displayName = "971 / 02 Командный пункт";
        model = "\LF_Bunker971\models\lfb971_l02.p3d";
        autocenter = 0;
    };
    class Land_lfb971_l03: HouseNoDestruct
    {
        scope = 2;
        displayName = "971 / 03 Жилой блок";
        model = "\LF_Bunker971\models\lfb971_l03.p3d";
        autocenter = 0;
    };
    class Land_lfb971_l04: HouseNoDestruct
    {
        scope = 2;
        displayName = "971 / 04 Оружейная";
        model = "\LF_Bunker971\models\lfb971_l04.p3d";
        autocenter = 0;
    };
    class Land_lfb971_main: HouseNoDestruct
    {
        scope = 2;
        displayName = "971 / Главный вход";
        model = "\LF_Bunker971\models\lfb971_main.p3d";
        autocenter = 0;
    };
    class Land_lfb971_exit: HouseNoDestruct
    {
        scope = 2;
        displayName = "971 / Аварийный выход";
        model = "\LF_Bunker971\models\lfb971_exit.p3d";
        autocenter = 0;
        class Doors
        {
            class Door1_Open
            {
                displayName = "Аварийный люк";
                component = "door1_open";
                soundPos = "door1_action";
                animPeriod = 1.95;
                initPhase = 0;
                initOpened = 0;
                soundOpen = "doorMetalSmallOpen";
                soundClose = "doorMetalSmallClose";
                soundLocked = "doorMetalSmallRattle";
                soundOpenABit = "doorMetalSmallOpenABit";
            };
        };
    };
};
