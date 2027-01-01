// Koman, ChernarusPlus. No settings, saves, mission or terrain files written.
modded class MissionServer
{
    protected bool m_LFB971KomanStarted;

    protected void LFB971Koman_Spawn(string cls, float x, float y, float z)
    {
        ITEM_SpawnerObject row = new ITEM_SpawnerObject();
        row.name = cls;
        row.pos[0] = x;
        row.pos[1] = y;
        row.pos[2] = z;
        row.ypr[0] = -90;
        if (cls == "Land_lfb971_reader")
            row.ypr[0] = 90;
        row.ypr[1] = 0;
        row.ypr[2] = 0;
        row.scale = 1;
        row.enableCEPersistency = false;
        ObjectSpawnerHandler.SpawnObject(row);
        Print(string.Format("[LFB971] wanted %1 %2 %3 %4", cls, x, y, z));
    }

    protected void LFB971Koman_Rim(string label, float x, float z)
    {
        float inner = 3.70;
        float outer = 3.80;
        bool insideX = g_Game.SurfaceIsHole(x - inner, z) && g_Game.SurfaceIsHole(x + inner, z);
        bool insideZ = g_Game.SurfaceIsHole(x, z - inner) && g_Game.SurfaceIsHole(x, z + inner);
        bool outsideX = g_Game.SurfaceIsHole(x - outer, z) || g_Game.SurfaceIsHole(x + outer, z);
        bool outsideZ = g_Game.SurfaceIsHole(x, z - outer) || g_Game.SurfaceIsHole(x, z + outer);
        Print(string.Format("[LFB971] rim %1 xIn=%2 zIn=%3 xOut=%4 zOut=%5", label, insideX, insideZ, outsideX, outsideZ));
    }

    override void OnMissionStart()
    {
        super.OnMissionStart();
        if (m_LFB971KomanStarted)
            return;
        m_LFB971KomanStarted = true;
        LF971_AccessSettings.Load();
        string world;
        g_Game.GetWorldName(world);
        world.ToLower();
        if (world != "chernarusplus")
            return;
        Print(string.Format("[LFB971] World %1", world));
        // Local +X is north. Both 8.36 m aprons overlap the 7.5 m ground cuts.
        float x = 1743.75;
        float a = 7451.25;
        float b = 7488.75;
        float mid = 7470.0;
        float h = 290.988;
        bool ha = g_Game.SurfaceIsHole(x,a);
        bool hb = g_Game.SurfaceIsHole(x,b);
        bool hm = g_Game.SurfaceIsHole(x,mid);
        bool control = g_Game.SurfaceIsHole(x + 7.5,a);
        Print(string.Format("[LFB971] holes a=%1 b=%2 middle=%3 control=%4", ha, hb, hm, control));
        LFB971Koman_Rim("A", x, a);
        LFB971Koman_Rim("B", x, b);
        bool mounted = g_Game.ConfigIsExisting("CfgVehicles Land_lfb971_l01") && g_Game.ConfigIsExisting("CfgVehicles Land_lfb971_shed") && g_Game.ConfigIsExisting("CfgVehicles Land_lfb971_reader");
        Print(string.Format("[LFB971] mounted=%1", mounted));
        Print(string.Format("[LFB971] levels %1 %2 %3 %4 datum=%5",g_Game.SurfaceY(x - 4.1,a),g_Game.SurfaceY(x + 4.1,a),g_Game.SurfaceY(x - 4.1,b),g_Game.SurfaceY(x + 4.1,b),h));
        Print(string.Format("[LFB971] cross %1 %2 %3 %4",g_Game.SurfaceY(x,a - 4.1),g_Game.SurfaceY(x,a + 4.1),g_Game.SurfaceY(x,b - 4.1),g_Game.SurfaceY(x,b + 4.1)));
        if (!mounted || !ha || !hb || hm || control)
        {
            Print("[LFB971] Koman placement aborted. Check the model and ChernarusPlus tile configuration.");
            return;
        }
        LFB971Koman_Spawn("Land_lfb971_l01",x,h - 4.8,mid);
        LFB971Koman_Spawn("Land_lfb971_l02",x,h - 9.0,mid);
        LFB971Koman_Spawn("Land_lfb971_l03",x,h - 13.2,mid);
        LFB971Koman_Spawn("Land_lfb971_l04",x,h - 17.4,mid);
        LFB971Koman_Spawn("Land_lfb971_main",x,h,a);
        LFB971Koman_Spawn("Land_lfb971_exit",x,h,b);
        LFB971Koman_Spawn("Land_lfb971_shed",x,h,b);
        // Right-hand jamb when approaching from the steps. Same installation origin as reader_station in L01.
        LFB971Koman_Spawn("Land_lfb971_reader",x + 0.816,h - 4.8 + 1.446,mid - 13.016);
        Print("[LFB971] Spawner finished");
    }
}
