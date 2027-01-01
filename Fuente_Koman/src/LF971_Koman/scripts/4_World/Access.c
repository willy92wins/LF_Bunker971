// Only the server touches the profile. Clients need non-zero hold times to
// identify the two controlled doors, but never schedule a close or spend uses.
class LF971_AccessConfig
{
    int DoorOpenSeconds = 600;
    int HatchOpenSeconds = 60;
    int PunchedCardUses = 1;
    bool ShowRemainingUses = true;
}

class LF971_AccessSettings
{
    protected static ref LF971_AccessConfig s_Config;

    static LF971_AccessConfig Get()
    {
        if (!s_Config)
            s_Config = new LF971_AccessConfig;
        return s_Config;
    }

    protected static int Checked(string field, int value, int maximum, int fallback)
    {
        if (value >= 1 && value <= maximum)
            return value;
        Print(string.Format("[LFB971] Invalid %1=%2 (expected 1..%3), using %4", field, value, maximum, fallback));
        return fallback;
    }

    static void Load()
    {
        if (!g_Game.IsServer())
            return;

        string path = "$profile:Bunker971.json";
        string error;
        s_Config = new LF971_AccessConfig;
        if (FileExist(path))
        {
            LF971_AccessConfig loaded = new LF971_AccessConfig;
            if (JsonFileLoader<LF971_AccessConfig>.LoadFile(path, loaded, error) && loaded)
            {
                loaded.DoorOpenSeconds = Checked("DoorOpenSeconds", loaded.DoorOpenSeconds, 86400, s_Config.DoorOpenSeconds);
                loaded.HatchOpenSeconds = Checked("HatchOpenSeconds", loaded.HatchOpenSeconds, 86400, s_Config.HatchOpenSeconds);
                loaded.PunchedCardUses = Checked("PunchedCardUses", loaded.PunchedCardUses, 100, s_Config.PunchedCardUses);
                s_Config = loaded;
            }
            else
                Print(string.Format("[LFB971] Cannot load %1. Using defaults, file left untouched. %2", path, error));
        }
        else if (!JsonFileLoader<LF971_AccessConfig>.SaveFile(path, s_Config, error))
            Print(string.Format("[LFB971] Cannot create %1. Using defaults. %2", path, error));
        else
            Print(string.Format("[LFB971] Created %1", path));

        Print(string.Format("[LFB971] DoorOpenSeconds=%1 HatchOpenSeconds=%2 PunchedCardUses=%3 ShowRemainingUses=%4", s_Config.DoorOpenSeconds, s_Config.HatchOpenSeconds, s_Config.PunchedCardUses, s_Config.ShowRemainingUses));
    }
}

// 971 / Koman. Door state and collision stay on the native DayZ building.
// Only the two relevant ZoneHouse subtypes opt in. The shed is an ordinary House.
modded class LF971_ZoneHouse
{
    protected bool m_LFB971TimerArmed;
    protected bool m_LFB971Requested;

    override void DeferredInit()
    {
        super.DeferredInit();
        if (g_Game && g_Game.IsServer() && LFB971_HoldMs() && GetDoorCount() == 1 && !m_LFB971Requested && !IsDoorClosed(0))
            CloseDoor(0);
    }

    int LFB971_HoldMs()
    {
        return 0;
    }

    bool LFB971_IsInterior(PlayerBase player)
    {
        return false;
    }

    void LFB971_SetPassage(bool passable)
    {
    }

    bool LFB971_Ready()
    {
        return GetDoorCount() == 1 && IsDoorClosed(0) && !IsDoorOpen(0) && !IsDoorLocked(0) && !m_LFB971TimerArmed;
    }

    override bool DoorsDirectionalCheck(PlayerBase player, int componentIdx)
    {
        if (!LFB971_HoldMs())
            return super.DoorsDirectionalCheck(player, componentIdx);
        return player && IsActionComponentPartOfSelection(componentIdx, "door1_open", "view") && LFB971_IsInterior(player);
    }

    // ActionOpenDoors also checks this with the actual caller on the server.
    override bool CanDoorBeOpened(notnull DoorManipulationParams params)
    {
        if (!LFB971_HoldMs())
            return super.CanDoorBeOpened(params);
        PlayerBase player = PlayerBase.Cast(params.m_Caller);
        if (!player || params.m_DoorIndex != 0 || !params.m_CheckIfLocked || !LFB971_Ready())
            return false;
        if (!LFB971_IsInterior(player) || !super.CanDoorBeOpened(params))
            return false;
        // The native server action calls this immediately before OpenDoor.
        if (g_Game.IsServer())
            m_LFB971Requested = true;
        return true;
    }

    override bool CanDoorBeClosed(int doorIndex)
    {
        if (LFB971_HoldMs())
            return false;
        return super.CanDoorBeClosed(doorIndex);
    }

    override bool CanDoorBeClosed(int doorIndex, Object caller)
    {
        if (LFB971_HoldMs())
            return false;
        return super.CanDoorBeClosed(doorIndex, caller);
    }

    override bool CanDoorBeLocked(int doorIndex)
    {
        if (LFB971_HoldMs())
            return false;
        return super.CanDoorBeLocked(doorIndex);
    }

    override int GetLockCompatibilityType(int doorIdx)
    {
        if (LFB971_HoldMs())
            return 0;
        return super.GetLockCompatibilityType(doorIdx);
    }

    override void OnDoorOpenFinish(DoorFinishParams params)
    {
        super.OnDoorOpenFinish(params);
        if (!g_Game || !g_Game.IsServer() || params.param1 != 0 || !LFB971_HoldMs() || m_LFB971TimerArmed || !IsDoorOpen(0))
            return;

        // A randomized initial state must never grant a free cycle.
        if (!m_LFB971Requested)
        {
            Print(string.Format("[LFB971] %1 reset unrequested opening", GetType()));
            CloseDoor(0);
            return;
        }
        m_LFB971Requested = false;
        m_LFB971TimerArmed = true;
        g_Game.GetCallQueue(CALL_CATEGORY_SYSTEM).CallLater(LFB971_Close, LFB971_HoldMs(), false);
        LFB971_SetPassage(true);
        Print(string.Format("[LFB971] %1 fully-open t=%2 hold=%3", GetType(), g_Game.GetTime(), LFB971_HoldMs()));
    }

    protected void LFB971_Close()
    {
        if (!g_Game || !g_Game.IsServer() || !m_LFB971TimerArmed)
            return;
        if (IsDoorOpen(0))
            CloseDoor(0);
    }

    override void OnDoorCloseStart(DoorStartParams params)
    {
        super.OnDoorCloseStart(params);
        if (!g_Game || !g_Game.IsServer() || params.param1 != 0 || !LFB971_HoldMs())
            return;
        g_Game.GetCallQueue(CALL_CATEGORY_SYSTEM).Remove(LFB971_Close);
        m_LFB971Requested = false;
        m_LFB971TimerArmed = false;
        LFB971_SetPassage(false);
        Print(string.Format("[LFB971] %1 closing t=%2", GetType(), g_Game.GetTime()));
    }

    override void EEDelete(EntityAI parent)
    {
        if (g_Game && m_LFB971TimerArmed)
            g_Game.GetCallQueue(CALL_CATEGORY_SYSTEM).Remove(LFB971_Close);
        super.EEDelete(parent);
    }
}

modded class Land_lfb971_exit
{
    override int LFB971_HoldMs()
    {
        LF971_AccessConfig settings = LF971_AccessSettings.Get();
        return settings.HatchOpenSeconds * 1000;
    }

    override bool LFB971_IsInterior(PlayerBase player)
    {
        vector here = WorldToModel(player.GetPosition());
        if (here[1] < -5.23 || here[1] > -4.11 || here[2] <= -1.48 || !MemoryPointExists("release_lower"))
            return false;
        vector key = GetMemoryPointPos("release_lower");
        key[1] = -4.8;
        return vector.DistanceSq(here, key) < 2.89;
    }
}

modded class Land_lfb971_l01
{
    override int LFB971_HoldMs()
    {
        LF971_AccessConfig settings = LF971_AccessSettings.Get();
        return settings.DoorOpenSeconds * 1000;
    }

    override bool LFB971_IsInterior(PlayerBase player)
    {
        vector here = WorldToModel(player.GetPosition());
        if (here[0] <= -12.14 || here[1] < -0.36 || here[1] > 0.67 || !MemoryPointExists("release_inside"))
            return false;
        vector key = GetMemoryPointPos("release_inside");
        key[1] = 0;
        return vector.DistanceSq(here, key) < 2.89;
    }

    bool LFB971_OpenByCard()
    {
        if (!g_Game.IsServer() || !LFB971_Ready())
            return false;
        m_LFB971Requested = true;
        OpenDoor(0);
        if (IsDoorOpen(0))
            return true;
        m_LFB971Requested = false;
        return false;
    }

    bool LFB971_Matches(Land_lfb971_reader panel)
    {
        if (!panel || !MemoryPointExists("reader_station"))
            return false;
        return vector.DistanceSq(panel.GetPosition(), ModelToWorld(GetMemoryPointPos("reader_station"))) < 0.09;
    }

    override void LFB971_SetPassage(bool passable)
    {
        array<Object> nearby = {};
        g_Game.GetObjectsAtPosition3D(ModelToWorld(GetMemoryPointPos("reader_station")), 1.0, nearby, null);
        foreach (Object entity : nearby)
        {
            Land_lfb971_reader panel = Land_lfb971_reader.Cast(entity);
            if (LFB971_Matches(panel))
                panel.LFB971_SetLight(passable);
        }
    }
}

class Land_lfb971_reader : House
{
    protected Land_lfb971_l01 m_LFB971Gate;
    protected bool m_LFB971Green;

    void Land_lfb971_reader()
    {
        RegisterNetSyncVariableBool("m_LFB971Green");
    }

    override void EEInit()
    {
        super.EEInit();
        if (g_Game && g_Game.IsServer())
            g_Game.RegisterNetworkStaticObject(this);
        LFB971_Draw();
    }

    void LFB971_SetLight(bool green)
    {
        if (!g_Game.IsServer() || m_LFB971Green == green)
            return;
        m_LFB971Green = green;
        SetSynchDirty();
        LFB971_Draw();
    }

    override void OnVariablesSynchronized()
    {
        super.OnVariablesSynchronized();
        LFB971_Draw();
    }

    protected void LFB971_Draw()
    {
        if (!g_Game || g_Game.IsDedicatedServer())
            return;
        string off = "#(argb,8,8,3)color(0,0,0,1.0,co)";
        if (m_LFB971Green)
        {
            SetObjectTexture(0, off);
            SetObjectTexture(1, "#(argb,8,8,3)color(0,1,0,1.0,co)");
        }
        else
        {
            SetObjectTexture(0, "#(argb,8,8,3)color(1,0,0,1.0,co)");
            SetObjectTexture(1, off);
        }
    }

    protected Land_lfb971_l01 LFB971_Link()
    {
        if (m_LFB971Gate && m_LFB971Gate.LFB971_Matches(this))
            return m_LFB971Gate;
        array<Object> nearby = {};
        g_Game.GetObjectsAtPosition3D(GetPosition(), 15.0, nearby, null);
        foreach (Object entity : nearby)
        {
            Land_lfb971_l01 gate = Land_lfb971_l01.Cast(entity);
            if (gate && gate.LFB971_Matches(this))
            {
                m_LFB971Gate = gate;
                return gate;
            }
        }
        return null;
    }

    bool LFB971_CanRead(PlayerBase player, ItemBase item)
    {
        PunchedCard card = PunchedCard.Cast(item);
        if (!player || !card || card.IsDamageDestroyed() || player.GetItemInHands() != card)
            return false;
        Land_lfb971_l01 gate = LFB971_Link();
        if (!gate || !gate.LFB971_Ready())
            return false;
        vector here = gate.WorldToModel(player.GetPosition());
        if (here[0] >= -12.67 || here[1] < -0.35 || here[1] > 1.06 || here[2] < -1.075 || here[2] > 1.075)
            return false;
        // The panel has an auto-centred model. Compare its footprint with the player's feet.
        vector panelOrigin = GetPosition();
        vector position = player.GetPosition();
        panelOrigin[1] = position[1];
        return vector.DistanceSq(position, panelOrigin) < 2.56;
    }

    void LFB971_Swipe(PlayerBase player, ItemBase item)
    {
        if (!g_Game.IsServer() || !LFB971_CanRead(player, item))
            return;
        if (!m_LFB971Gate.LFB971_OpenByCard())
            return;

        // Quantize absolute wear to avoid accumulating floating point error.
        // Health travels with the card through transfers and vanilla saves.
        LF971_AccessConfig settings = LF971_AccessSettings.Get();
        int limit = settings.PunchedCardUses;
        int remaining = Math.Clamp(Math.Round(item.GetHealth01() * limit), 1, limit) - 1;
        if (remaining == 0)
            item.SetHealth(0);
        else
            item.SetHealth01("", "", (remaining * 1.0) / limit);

        if (settings.ShowRemainingUses && limit > 1)
            player.MessageStatus(string.Format("Bunker 971 | Card uses left %1/%2", remaining, limit));
        Print(string.Format("[LFB971] PunchedCard ruined=%1 t=%2 remaining=%3/%4", item.IsDamageDestroyed(), g_Game.GetTime(), remaining, limit));
    }
}

// The action is already on PunchedCard. Every other target keeps the shipped handler.
modded class ActionUseUndergroundPanel
{
    override bool ActionCondition(PlayerBase player, ActionTarget target, ItemBase item)
    {
        if (!target || !item)
            return false;
        Land_lfb971_reader panel = Land_lfb971_reader.Cast(target.GetObject());
        if (panel)
            return panel.LFB971_CanRead(player, item);
        return super.ActionCondition(player, target, item);
    }

    override void OnStartServer(ActionData action_data)
    {
        if (!action_data || !action_data.m_Target)
            return;
        Land_lfb971_reader panel = Land_lfb971_reader.Cast(action_data.m_Target.GetObject());
        if (panel)
        {
            panel.LFB971_Swipe(action_data.m_Player, action_data.m_MainItem);
            return;
        }
        super.OnStartServer(action_data);
    }
}
