class CfgPatches
{
    class LF971_Interior
    {
        units[] = {};
        weapons[] = {};
        requiredVersion = 0.1;
        requiredAddons[] = {"DZ_Data","DZ_Scripts","LF_Bunker971"};
    };
};
class CfgMods
{
    class LF971_Interior
    {
        dir = "LF971_Interior";
        name = "971 / Внутреннее освещение";
        hideName = 1;
        hidePicture = 1;
        type = "mod";
        dependencies[] = {"World"};
        class defs
        {
            class worldScriptModule
            {
                value = "";
                files[] = {"LF971_Interior/scripts/4_World"};
            };
        };
    };
};
