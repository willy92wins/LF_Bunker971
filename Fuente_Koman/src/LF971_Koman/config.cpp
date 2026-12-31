class CfgPatches
{
    class LF971_Koman
    {
        units[]={"Land_lfb971_shed","Land_lfb971_reader"};
        weapons[]={};
        requiredVersion=0.1;
        requiredAddons[]={"DZ_Data","DZ_Scripts","DZ_Structures_Bliss_Underground","DZ_Worlds_Chernarusplus_World","LF_Bunker971","LF971_Interior"};
    };
};
class CfgVehicles
{
    class HouseNoDestruct;
    class Land_lfb971_reader: HouseNoDestruct
    {
        scope=2;
        displayName="Считыватель перфокарт";
        model="\DZ\structures_bliss\Underground\Entrance\Underground_Panel.p3d";
        hiddenSelections[]={"LED_Red","LED_Green"};
    };
    class Land_lfb971_shed: HouseNoDestruct
    {
        scope=2;
        displayName="Лесной сарай";
        model="\LF971_Koman\models\lfb971_shed.p3d";
        autocenter=0;
        class Doors
        {
            class Door1
            {
                displayName="Дверь сарая";
                component="door1";
                soundPos="door1_action";
                animPeriod=1.22;
                initPhase=0;
                initOpened=0;
                soundOpen="doorWoodSmallOpen";
                soundClose="doorWoodSmallClose";
                soundLocked="doorWoodSmallRattle";
                soundOpenABit="doorWoodSmallOpenABit";
            };
        };
        class DamageSystem
        {
            class GlobalHealth
            {
                class Health {hitpoints=1000;};
            };
            class GlobalArmor
            {
                class Projectile
                {
                    class Health {damage=0;};
                    class Blood {damage=0;};
                    class Shock {damage=0;};
                };
                class Melee
                {
                    class Health {damage=0;};
                    class Blood {damage=0;};
                    class Shock {damage=0;};
                };
            };
            class DamageZones
            {
                class Door1
                {
                    class Health {hitpoints=1000; transferToGlobalCoef=0;};
                    componentNames[]={"door1"};
                    fatalInjuryCoef=-1;
                };
            };
        };
    };
};
class CfgWorlds
{
    class CAWorld;
    class ChernarusPlus: CAWorld
    {
        class Holes
        {
            class LF971_Koman_232_993
            {
                tiles[]={{232,993},{232,998}};
            };
        };
    };
};

class CfgMods
{
    class LF971_Koman
    {
        dir = "LF971_Koman";
        name = "971 / Koman";
        hideName = 1;
        hidePicture = 1;
        type = "mod";
        dependencies[] = {"World","Mission"};
        class defs
        {
            class worldScriptModule
            {
                value = "";
                files[] = {"LF971_Koman/scripts/4_World"};
            };
            class missionScriptModule
            {
                value = "";
                files[] = {"LF971_Koman/scripts/5_Mission"};
            };
        };
    };
};
