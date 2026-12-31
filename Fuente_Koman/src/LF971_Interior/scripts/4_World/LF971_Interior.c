// LF971_Interior. Local sources, in metres relative to each 971 building.
// Vanilla references: scriptedlightbase.c, EntranceLight, WarheadStorageLight.
#ifndef SERVER
#ifndef NO_GUI
class LF971_Bounce : PointLightBase
{
    void LF971_Bounce()
    {
        SetVisibleDuringDaylight(true);
        SetFlareVisible(false);
    }
}

class LF971_Beam : SpotLightBase
{
    void LF971_Beam()
    {
        SetVisibleDuringDaylight(true);
        SetFlareVisible(false);
    }
}

class LF971_Fixture
{
    bool m_LF971OnRamp;
    protected vector m_Pos;
    protected vector m_Aim;
    protected vector m_Tint;
    protected float m_Range;
    protected float m_Power;
    protected float m_DarkAtSq;
    protected float m_BlendSq;
    protected float m_Cone;
    protected float m_ShadowSq;
    protected float m_Last;
    protected bool m_Shadow;
    protected ScriptedLightBase m_Emitter;

    void LF971_Fixture(vector pos, vector aim, vector tint, float radius, float power, float cone, float cutoff, float shadowDistance)
    {
        m_Pos = pos;
        m_Aim = aim;
        m_Tint = tint;
        m_Range = radius;
        m_Power = power;
        m_Cone = cone;
        m_ShadowSq = shadowDistance * shadowDistance;
        m_DarkAtSq = cutoff * cutoff;
        m_BlendSq = m_DarkAtSq - (cutoff - 2.4) * (cutoff - 2.4);
    }

    protected void StartLight(float amount)
    {
        if (m_Cone > 0)
            m_Emitter = ScriptedLightBase.CreateLight(LF971_Beam, m_Pos);
        else
            m_Emitter = ScriptedLightBase.CreateLight(LF971_Bounce, m_Pos);
        if (!m_Emitter)
            return;

        if (m_Cone > 0)
        {
            m_Emitter.SetOrientation(m_Aim);
            m_Emitter.SetSpotLightAngle(m_Cone);
        }
        m_Emitter.SetCastShadow(m_Shadow);
        m_Emitter.SetRadiusTo(m_Range);
        if (m_Cone > 0)
            m_Emitter.SetAmbientColorV(m_Tint * 0.17);
        else
            m_Emitter.SetAmbientColorV(m_Tint * 0.085);
        m_Emitter.SetDiffuseColorV(m_Tint);
        m_Emitter.SetBrightnessTo(amount);
        m_Emitter.FadeIn(0.22);
        m_Last = amount;
    }

    void Clear()
    {
        if (m_Emitter && g_Game)
            m_Emitter.Destroy();
        m_Emitter = null;
        m_Last = 0;
    }

    void Refresh(vector eye, float blend)
    {
        float dd = vector.DistanceSq(eye, m_Pos);
        float attenuation = Math.Clamp((m_DarkAtSq - dd) / m_BlendSq, 0.0, 1.0);
        float amount = m_Power * blend * attenuation;
        if (amount < 0.001)
        {
            if (m_Emitter)
            {
                m_Emitter.FadeOut(0.20);
                m_Emitter = null;
            }
            m_Last = 0;
            return;
        }
        bool shadow = dd < m_ShadowSq;
        if (m_Shadow && m_ShadowSq > 0 && dd < m_ShadowSq + 10)
            shadow = true;
        if (shadow != m_Shadow)
        {
            m_Shadow = shadow;
            if (m_Emitter)
                m_Emitter.SetCastShadow(shadow);
        }
        if (!m_Emitter)
            StartLight(amount);
        else if (Math.AbsFloat(amount - m_Last) > 0.004)
        {
            m_Emitter.FadeBrightnessTo(amount, 0.18);
            m_Last = amount;
        }
    }
}
#endif
#endif

// The registered Land_* classes match the existing 971 models. Nothing is spawned by a dedicated server.
class LF971_ZoneHouse : House
{
#ifndef SERVER
#ifndef NO_GUI
    protected ref array<ref LF971_Fixture> m_LF971Lights;
    protected ref array<UndergroundTrigger> m_LF971Zones;
    protected bool m_LF971Floor;
    protected bool m_LF971Ready;
    protected bool m_LF971JsonSeen;

    override void EEInit()
    {
        super.EEInit();
        if (g_Game && (!g_Game.IsServer() || !g_Game.IsMultiplayer()))
            g_Game.GetCallQueue(CALL_CATEGORY_SYSTEM).CallLater(LF971_Update, 300);
    }

    override void EEDelete(EntityAI parent)
    {
        if (g_Game)
        {
            g_Game.GetCallQueue(CALL_CATEGORY_SYSTEM).Remove(LF971_Update);
            LF971_Release();
        }
        super.EEDelete(parent);
    }

    protected void LF971_Release()
    {
        if (!m_LF971Ready)
            return;
        m_LF971Ready = false;
        foreach (LF971_Fixture lamp : m_LF971Lights)
            lamp.Clear();
        m_LF971Lights.Clear();
        PlayerBase player = PlayerBase.Cast(g_Game.GetPlayer());
        foreach (UndergroundTrigger zone : m_LF971Zones)
        {
            if (!zone || zone.IsSetForDeletion())
                continue;
            // Normal streaming removes this well outside the boxes. Also handle manual removal while occupied.
            if (player && zone.m_insiders)
            {
                foreach (TriggerInsider person : zone.m_insiders)
                {
                    if (person && person.GetObject() == player)
                    {
                        UndergroundHandlerClient handler = player.GetUndergroundHandler();
                        if (handler)
                            handler.OnTriggerLeave(zone);
                        break;
                    }
                }
            }
            zone.Delete();
        }
        m_LF971Zones.Clear();
    }

    protected bool LF971_Existing(vector center)
    {
        // Respect the original 971 placement JSON, if the map author already installed it.
        JsonUndergroundTriggers mapZones = UndergroundAreaLoader.m_JsonData;
        if (!mapZones || !mapZones.Triggers)
            return false;
        foreach (JsonUndergroundAreaTriggerData data : mapZones.Triggers)
        {
            if (!data || data.CustomSpawn || data.Comment.IndexOf("971 / ") != 0)
                continue;
            if (!data.Position || !data.Size || data.Position.Count() < 3 || data.Size.Count() < 3)
                continue;
            vector delta = data.GetPosition() - center;
            vector halfSize = data.GetSize() * 0.5;
            if (Math.AbsFloat(delta[0]) <= halfSize[0] && Math.AbsFloat(delta[1]) <= halfSize[1] && Math.AbsFloat(delta[2]) <= halfSize[2])
                return true;
        }
        return false;
    }

    protected void LF971_Values(array<float> values, vector p)
    {
        values.Insert(p[0]);
        values.Insert(p[1]);
        values.Insert(p[2]);
    }

    protected void LF971_Mark(JsonUndergroundAreaTriggerData data, vector point, float eye, bool inside)
    {
        JsonUndergroundAreaBreadcrumb crumb = new JsonUndergroundAreaBreadcrumb();
        crumb.Position = new array<float>;
        LF971_Values(crumb.Position, ModelToWorld(point));
        crumb.EyeAccommodation = eye;
        crumb.Radius = -1;
        crumb.LightLerp = inside;
        data.Breadcrumbs.Insert(crumb);
    }

    protected void LF971_Volume(vector midpoint, vector size, int entry = 0)
    {
        vector center = ModelToWorld(midpoint);
        if (LF971_Existing(center))
            return;
        JsonUndergroundAreaTriggerData data = new JsonUndergroundAreaTriggerData();
        data.Position = new array<float>;
        data.Orientation = new array<float>;
        data.Size = new array<float>;
        LF971_Values(data.Position, center);
        LF971_Values(data.Orientation, GetOrientation());
        LF971_Values(data.Size, size);
        data.EyeAccommodation = 0.18;
        data.InterpolationSpeed = 4;
        data.AmbientSoundSet = "Underground_SoundSet";
        data.Breadcrumbs = new array<ref JsonUndergroundAreaBreadcrumb>;
        if (entry == 1)
        {
            data.UseLinePointFade = true;
            LF971_Mark(data, "-2.15 -0.26 0", 1.0, false);
            LF971_Mark(data, "1.85 -2.72 0", 0.68, false);
            LF971_Mark(data, "3.68 -3.76 0", data.EyeAccommodation, true);
        }
        else if (entry == 2)
        {
            data.UseLinePointFade = true;
            LF971_Mark(data, "0 -0.25 0", 1.0, false);
            LF971_Mark(data, "0 -1.32 0", 0.65, false);
            LF971_Mark(data, "0 -2.92 0", data.EyeAccommodation, true);
        }
        UndergroundTrigger zone = UndergroundTrigger.Cast(g_Game.CreateObjectEx("UndergroundTrigger", center, ECE_LOCAL));
        if (zone)
        {
            zone.SetOrientation(GetOrientation());
            zone.Init(data);
            zone.SetTriggerParentObject(this);
            m_LF971Zones.Insert(zone);
        }
    }

    protected void LF971_Deck()
    {
        m_LF971Floor = true;
        LF971_Volume("0 1.77 1.50", "25.24 4.36 13.43");
    }

    protected void LF971_Add(vector at, vector tint, float radius, float power, float cutoff, float shadow = 0, float cone = 0, vector toward = "0 -1 0.02")
    {
        vector pos = ModelToWorld(at);
        vector aim;
        if (cone > 0)
        {
            vector direction = ModelToWorld(at + toward) - pos;
            aim = direction.VectorToAngles();
        }
        LF971_Fixture light = new LF971_Fixture(pos, aim, tint, radius, power, cone, cutoff, shadow);
        // The lamps on the inclined duct follow the ramp instead of either landing.
        light.m_LF971OnRamp = m_LF971Floor && at[2] > 8.20;
        m_LF971Lights.Insert(light);
    }

    protected void LF971_Layout() {}

    protected float LF971_FloorGain(vector eye)
    {
        if (!m_LF971Floor)
            return 1.0;
        vector localEye = WorldToModel(eye);
        float h = localEye[1];
        // The two floors overlap by exactly one fade interval at the stair landing.
        float lower = Math.Clamp((h + 0.38) / 0.80, 0.0, 1.0);
        float upper = Math.Clamp((4.62 - h) / 0.80, 0.0, 1.0);
        return lower * upper;
    }

    protected void LF971_Update()
    {
        if (!g_Game || IsSetForDeletion())
            return;
        DayZPlayer host = g_Game.GetPlayer();
        float separation = 99999;
        if (host)
            separation = vector.DistanceSq(host.GetPosition(), GetPosition());
        if (separation > 2025)
        {
            LF971_Release();
            g_Game.GetCallQueue(CALL_CATEGORY_SYSTEM).CallLater(LF971_Update, 1450);
            return;
        }
        // A mission may send pre-existing 971 triggers after our streamed buildings.
        if (!m_LF971JsonSeen && UndergroundAreaLoader.m_JsonData)
        {
            m_LF971JsonSeen = true;
            if (m_LF971Ready)
            {
                bool duplicate = false;
                foreach (UndergroundTrigger existing : m_LF971Zones)
                {
                    if (existing && LF971_Existing(existing.GetPosition()))
                    {
                        duplicate = true;
                        break;
                    }
                }
                if (duplicate)
                    LF971_Release();
            }
        }
        if (!m_LF971Ready)
        {
            m_LF971Lights = new array<ref LF971_Fixture>;
            m_LF971Zones = new array<UndergroundTrigger>;
            LF971_Layout();
            m_LF971Ready = true;
        }
        vector eye = g_Game.GetCurrentCameraPosition();
        float gain = LF971_FloorGain(eye);
        foreach (LF971_Fixture lamp : m_LF971Lights)
        {
            if (lamp.m_LF971OnRamp)
                lamp.Refresh(eye, 1.0);
            else
                lamp.Refresh(eye, gain);
        }
        g_Game.GetCallQueue(CALL_CATEGORY_SYSTEM).CallLater(LF971_Update, 220);
    }
#endif
#endif
}

class Land_lfb971_l01 : LF971_ZoneHouse
{
#ifndef SERVER
#ifndef NO_GUI
    override protected void LF971_Layout()
    {
        LF971_Deck();
        // Intake corridor
        LF971_Add("-5.04 3.39 1.12", "1 0.035 0.014", 3.35, 0.235, 10.5, 6.5);
    }
#endif
#endif
}

class Land_lfb971_l02 : LF971_ZoneHouse
{
#ifndef SERVER
#ifndef NO_GUI
    override protected void LF971_Layout()
    {
        LF971_Deck();
        LF971_Volume("0 -1.25 10.42", "22.04 6.36 4.51");
        // Command room
        LF971_Add("0 3.33 -4.4", "1 0.035 0.014", 3.25, 0.208, 10.5, 6.5);
    }
#endif
#endif
}

class Land_lfb971_l03 : LF971_ZoneHouse
{
#ifndef SERVER
#ifndef NO_GUI
    override protected void LF971_Layout()
    {
        LF971_Deck();
        // Infirmary corner
        LF971_Add("5.04 3.39 1.12", "1 0.035 0.014", 3.14, 0.211, 10.5, 6.5);
    }
#endif
#endif
}

class Land_lfb971_l04 : LF971_ZoneHouse
{
#ifndef SERVER
#ifndef NO_GUI
    override protected void LF971_Layout()
    {
        LF971_Deck();
        // Armoury door
        LF971_Add("2.639 3.177 0", "1 0.035 0.014", 3.06, 0.259, 10.5, 6.5);
        // Low pressure manifold
        LF971_Add("-5.449 1.584 6.161", "1 0.035 0.014", 2.41, 0.196, 10.5, 6.5);
    }
#endif
#endif
}

class Land_lfb971_main : LF971_ZoneHouse
{
#ifndef SERVER
#ifndef NO_GUI
    override protected void LF971_Layout()
    {
        LF971_Volume("0.62 -2.34 0", "6.56 4.20 2.50", 1);
        LF971_Volume("4.85 -3.48 0", "2.74 3.40 2.52");
    }
#endif
#endif
}

class Land_lfb971_exit : LF971_ZoneHouse
{
#ifndef SERVER
#ifndef NO_GUI
    override protected void LF971_Layout()
    {
        LF971_Volume("0 -1.63 0", "4.55 2.72 3.97", 2);
        LF971_Volume("-1.855 -10.21 0", "8.63 15.14 3.98");
    }
#endif
#endif
}
