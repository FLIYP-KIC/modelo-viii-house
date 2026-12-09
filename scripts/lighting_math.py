"""Lighting maths for the S11 reference room (plan S11 step 5), shared by the Unreal script
(scripts/unreal/lighting_place.py) and the offline test (scripts/test_lighting.py). Standard library only, no Unreal.

Frames: the house's frame is Blender's, in metres: +X left to right on A-1, +Y from the front (carport) to the rear,
+Z up. Unreal has the same axes with Y negated, in centimetres (PIPE-001, S07b). Compass bearings are degrees
clockwise from true north. `plan_y_bearing_deg` (unreal/lighting/lighting.json) is the bearing the house's +Y (front
to rear) points to on the site.

Unreal conventions used here, read in the UE 5.8.4 source:
- A directional light shines along its actor's forward vector; a rotator's forward vector is
  (cos pitch cos yaw, cos pitch sin yaw, sin pitch). Its intensity is the illuminance outside the atmosphere: with
  "Atmosphere Sun Light" on, the sky atmosphere multiplies it by the transmittance toward the sun
  (DirectionalLightComponent.cpp, GetOuterSpaceIlluminance() * GetAtmosphereTransmittanceTowardSun()).
- A rect light given in lumens has the luminous intensity lumens / pi (RectLightComponent.cpp, ComputeLightBrightness:
  "PI from the cosine distribution"), so its face has the luminance lumens / (pi * width * height).
- A light's colour temperature tints it by FColorSpace::MakeFromColorTemperature (ColorSpace.cpp), a colour of
  luminance 1, so the lumens are kept; temperature_rgb() repeats it for the sRGB working colour space.
- Manual exposure without "Apply Physical Camera Exposure" starts at EV100 0, and the exposure compensation (bias)
  multiplies the image by 2^bias (PostProcessEyeAdaptation.cpp CalculateManualAutoExposure; .usf EyeAdaptationCommon),
  so a scene at EV100 n needs a bias of -n. With r.EyeAdaptation.LensAttenuation 0.78 (the default),
  1 cd/m2 becomes 1.0 at EV100 0.
"""

from datetime import datetime, timezone
import math

SRGB_FROM_XYZ = ((3.2404542, -1.5371385, -0.4985314),
                 (-0.9692660, 1.8760108, 0.0415560),
                 (0.0556434, -0.2040259, 1.0572252))  # BT.709 primaries, D65 white (UE's default working colour space)
LUMINANCE_FROM_SRGB = (0.2126390, 0.7151687, 0.0721923)


def solar_position(latitude_deg, longitude_deg, when):
    """(azimuth, elevation) of the sun in degrees, by NOAA's general solar position equations (Meeus): azimuth clockwise
    from true north, elevation above the geometric horizon (no refraction; it adds under 0.1 degree above 10 degrees).
    `when` must carry its time zone."""
    if when.tzinfo is None:
        raise ValueError("the time needs its time zone, for example 2026-02-15T15:30:00-04:00")
    when = when.astimezone(timezone.utc)
    jd = when.timestamp() / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    mean_long = (280.46646 + t * (36000.76983 + 0.0003032 * t)) % 360.0
    anomaly = math.radians(357.52911 + t * (35999.05029 - 0.0001537 * t))
    eccentricity = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    centre = (math.sin(anomaly) * (1.914602 - t * (0.004817 + 0.000014 * t))
              + math.sin(2 * anomaly) * (0.019993 - 0.000101 * t) + math.sin(3 * anomaly) * 0.000289)
    omega = math.radians(125.04 - 1934.136 * t)
    apparent_long = math.radians(mean_long + centre - 0.00569 - 0.00478 * math.sin(omega))
    obliquity = math.radians(23.0 + (26.0 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60.0) / 60.0
                             + 0.00256 * math.cos(omega))
    declination = math.asin(math.sin(obliquity) * math.sin(apparent_long))
    y = math.tan(obliquity / 2.0) ** 2
    l0 = math.radians(mean_long)
    equation_of_time = 4.0 * math.degrees(
        y * math.sin(2 * l0) - 2 * eccentricity * math.sin(anomaly)
        + 4 * eccentricity * y * math.sin(anomaly) * math.cos(2 * l0)
        - 0.5 * y * y * math.sin(4 * l0) - 1.25 * eccentricity ** 2 * math.sin(2 * anomaly))
    minutes = when.hour * 60.0 + when.minute + when.second / 60.0
    true_solar = (minutes + equation_of_time + 4.0 * longitude_deg) % 1440.0
    hour_angle = math.radians(true_solar / 4.0 - 180.0)
    lat = math.radians(latitude_deg)
    cos_zenith = (math.sin(lat) * math.sin(declination)
                  + math.cos(lat) * math.cos(declination) * math.cos(hour_angle))
    elevation = 90.0 - math.degrees(math.acos(max(-1.0, min(1.0, cos_zenith))))
    azimuth = math.degrees(math.atan2(math.sin(hour_angle),
                                      math.cos(hour_angle) * math.sin(lat) - math.tan(declination) * math.cos(lat)))
    return (azimuth + 180.0) % 360.0, elevation


def parse_time(text):
    return datetime.fromisoformat(text)


def toward_sun_house(azimuth_deg, elevation_deg, plan_y_bearing_deg):
    """Unit vector from the house toward the sun, in the house's frame. A bearing b lies (b - plan_y_bearing)
    clockwise from +Y in plan, and clockwise from +Y is toward +X."""
    plan = math.radians(azimuth_deg - plan_y_bearing_deg)
    up = math.radians(elevation_deg)
    return (math.cos(up) * math.sin(plan), math.cos(up) * math.cos(plan), math.sin(up))


def bearing_of_house_direction(x, y, plan_y_bearing_deg):
    """Compass bearing of a plan direction (x, y) in the house's frame, for reports: +Y is plan_y_bearing."""
    return (math.degrees(math.atan2(x, y)) + plan_y_bearing_deg) % 360.0


def sun_rotation_unreal(azimuth_deg, elevation_deg, plan_y_bearing_deg):
    """(pitch, yaw) in degrees of an Unreal directional light shining from the sun: its forward vector is the
    direction the light travels, from the sun toward the house, with Y negated for Unreal."""
    x, y, z = toward_sun_house(azimuth_deg, elevation_deg, plan_y_bearing_deg)
    forward = (-x, y, -z)  # negate to travel away from the sun, then negate Y for Unreal: (-x, -(-y), -z)
    pitch = math.degrees(math.asin(max(-1.0, min(1.0, forward[2]))))
    yaw = math.degrees(math.atan2(forward[1], forward[0]))
    return pitch, yaw


def forward_from_rotation(pitch_deg, yaw_deg):
    pitch, yaw = math.radians(pitch_deg), math.radians(yaw_deg)
    return (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))


def temperature_rgb(kelvin):
    """Linear sRGB colour of luminance 1 for a black body at this temperature, as Unreal tints a light
    (FColorSpace::MakeFromColorTemperature: Krystek's Planckian-locus fit in CIE 1960 UCS, clamped to 1000-15000 K)."""
    t = min(max(float(kelvin), 1000.0), 15000.0)
    u = (0.860117757 + 1.54118254e-4 * t + 1.28641212e-7 * t * t) / (1.0 + 8.42420235e-4 * t + 7.08145163e-7 * t * t)
    v = (0.317398726 + 4.22806245e-5 * t + 4.20481691e-8 * t * t) / (1.0 - 2.89741816e-5 * t + 1.61456053e-7 * t * t)
    x = 3.0 * u / (2.0 * u - 8.0 * v + 4.0)
    y = 2.0 * v / (2.0 * u - 8.0 * v + 4.0)
    xyz = (x / y, 1.0, (1.0 - x - y) / y)
    return tuple(max(0.0, sum(m * c for m, c in zip(row, xyz))) for row in SRGB_FROM_XYZ)


def luminance(rgb):
    return sum(w * c for w, c in zip(LUMINANCE_FROM_SRGB, rgb))


def rect_luminance_nits(lumens, width_m, height_m):
    """Luminance of a flat Lambertian emitter giving `lumens` from one face: L = lumens / (pi * area)."""
    return lumens / (math.pi * width_m * height_m)


def exposure_bias(ev100):
    """Unreal's exposure compensation for manual exposure at this EV100 (physical camera exposure off)."""
    return -float(ev100)


def illuminance_below(lumens, distance_m):
    """Illuminance (lux) straight below a Lambertian emitter at this distance: (lumens / pi) / d^2."""
    return lumens / math.pi / distance_m ** 2


def housing_bounds(record, fixture_id):
    """The Blender bounds (metres) of the E-sheet housing whose object name starts with '<id> |' in group 12's record."""
    found = [o for o in record["objects"] if o["name"].split(" | ")[0] == fixture_id]
    if len(found) != 1:
        raise ValueError(f"{fixture_id}: {len(found)} housings in the lighting group's export record, expected 1")
    return found[0]["name"], found[0]["bounds_m"]


def all_fixtures(data):
    """The E-sheet fixtures, then the site's (S15, D047: the street lights; lighting.json site_fixtures)."""
    return data["fixtures"] + data.get("site_fixtures", [])


def fixture_housing(record, fixture):
    """(name, bounds in house metres) of what a fixture hangs under: its E-sheet housing in group 12's record, or, for
    a site fixture, the bounds its row gives (a street light's lens, from scripts/site_street.py)."""
    if "housing_bounds_m" in fixture:
        return f"{fixture['id']} | {fixture['where']}", fixture["housing_bounds_m"]
    return housing_bounds(record, fixture["id"])


def fixture_on(fixture, look_name, look):
    """A fixture that names its looks (on_in_looks) is on in exactly those; every other follows the look's
    fixtures_on."""
    if "on_in_looks" in fixture:
        return look_name in fixture["on_in_looks"]
    return bool(look["fixtures_on"])


def fixture_plan(data, record, look_name, look):
    """Each fixture's light and glowing face: Unreal locations (cm) under the centre of its housing's bottom face, and
    whether it is on in this look."""
    plans = []
    for fixture in all_fixtures(data):
        kind = data["fixture_types"][fixture["type"]]
        name, ((x0, y0, z0), (x1, y1, _)) = fixture_housing(record, fixture)
        width_m, height_m = kind["face_m"]
        cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
        face_z = z0 * 100.0 - kind["face_below_housing_cm"]
        plans.append({
            "id": fixture["id"], "room": fixture["room"], "housing": name, "type": fixture["type"],
            "lumens": float(fixture["lumens"]), "temperature_k": float(kind["temperature_k"]),
            "face_m": [width_m, height_m], "housing_m": [round(x1 - x0, 4), round(y1 - y0, 4)],
            "face_location_cm": [cx * 100.0, -cy * 100.0, face_z],
            "light_location_cm": [cx * 100.0, -cy * 100.0, face_z - kind["light_below_face_cm"]],
            "face_rgb": [round(c, 6) for c in temperature_rgb(kind["temperature_k"])],
            "face_luminance_nits": round(rect_luminance_nits(fixture["lumens"], width_m, height_m), 3),
            "on": fixture_on(fixture, look_name, look),
        })
    return plans


def diffuser_instance_name(data, fixture):
    kind = data["fixture_types"][fixture["type"]]
    return f"{data['diffuser']['instance_prefix']}{kind['asset_key']}_{int(round(fixture['lumens']))}lm"


def turn_local(local_xy, facing_deg):
    """A staging piece's local plan offset (x across it, y away from its front) in house metres: turned
    counter-clockwise by facing + 90 degrees, as scripts/staging_pieces.py turns a piece (plan_rotation, footprint)."""
    a = math.radians(facing_deg + 90.0)
    x, y = local_xy
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def shade_instance_name(data, kind):
    return f"{data['diffuser']['instance_prefix']}{kind['asset_key']}_{int(round(kind['shade_luminance_nits']))}nits"


def slot_key(name):
    return "".join(c for c in str(name).lower() if c.isalnum())  # as staging_place.py compares slot names


def lamp_types(data, staging):
    """lighting.json's lamp types, each checked against the staging: it names a staging model, and a glowing slot
    has a staging instance to go back to."""
    types = data.get("lamps", {}).get("types", {})
    unknown = sorted(set(types) - set(staging["models"]))
    if unknown:  # a misspelt model would leave its lamps dark without a word
        raise ValueError(f"lamp types {unknown} name no staging model; models: {sorted(staging['models'])}")
    for name, kind in types.items():
        slot = kind.get("glowing_slot")
        if slot and slot_key(slot) not in {slot_key(s) for s in staging["built"]["materials"]}:
            raise ValueError(f"lamp type {name}: its glowing slot {slot!r} is not one of the staging's slots")
    return types


def lamp_plan(data, staging, look_name, look):
    """Each staging lamp (S19, LOOK-007): its point light at the bulb, in Unreal cm (Y negated), and, for a type with a
    glowing slot, the instance that slot of its staging actor shows in this look: the glowing shade while the lamp is
    on, the staging's own instance (the piece's, else the set's) while it is off. Lamps follow the look's fixtures_on."""
    types = lamp_types(data, staging)
    built = {slot_key(s): m for s, m in staging["built"]["materials"].items()}
    plans = []
    for piece in staging["pieces"]:
        kind = types.get(piece["model"])
        if kind is None:
            continue
        bx, by, bz = kind["bulb_local_m"]
        dx, dy = turn_local((bx, by), piece["facing_deg"])
        x, y, z = piece["location_m"]
        bulb = (x + dx, y + dy, z + bz)
        on = bool(look["fixtures_on"])
        plan = {
            "id": piece["name"], "room": piece["room"], "model": piece["model"], "look": look_name,
            "staging_label": staging["label_prefix"] + piece["name"],
            "bulb_m": [round(v, 5) for v in bulb],
            "light_location_cm": [round(bulb[0] * 100.0, 3), round(-bulb[1] * 100.0, 3), round(bulb[2] * 100.0, 3)],
            "lumens": float(kind["lumens"]), "temperature_k": float(kind["temperature_k"]),
            "source_radius_cm": float(kind["source_radius_cm"]),
            "attenuation_radius_cm": float(kind["attenuation_radius_cm"]), "cast_shadows": bool(kind["cast_shadows"]),
            "on": on, "glowing_slot": kind.get("glowing_slot"),
        }
        if plan["glowing_slot"]:
            slot = slot_key(plan["glowing_slot"])
            own = {slot_key(s): m for s, m in piece.get("materials", {}).items()}.get(slot)
            glow = shade_instance_name(data, kind)
            plan.update({"shade_instance_on": glow, "shade_instance_off": own or built[slot],
                         "shade_instance": glow if on else (own or built[slot]),
                         "face_rgb": [round(c, 6) for c in temperature_rgb(kind["temperature_k"])],
                         "face_luminance_nits": float(kind["shade_luminance_nits"])})
        plans.append(plan)
    return plans


def inside_volume_plan(data):
    """Each inside exposure box (house metres, +Y to the rear) as an Unreal centre and half size in cm (Y negated)."""
    plans = []
    for box in data["exposure"]["inside"]:
        (x0, y0, z0), (x1, y1, z1) = box["min_m"], box["max_m"]
        if not (x0 < x1 and y0 < y1 and z0 < z1):
            raise ValueError(f"inside exposure box {box['name']!r}: min_m must be below max_m on every axis")
        plans.append({"name": box["name"],
                      "centre_cm": [round((x0 + x1) * 50.0, 3), round(-(y0 + y1) * 50.0, 3), round((z0 + z1) * 50.0, 3)],
                      "half_size_cm": [round((x1 - x0) * 50.0, 3), round((y1 - y0) * 50.0, 3), round((z1 - z0) * 50.0, 3)]})
    return plans


def look_plan(data, record, name=None, staging=None):
    """Everything the Unreal script sets for one look, worked out without Unreal. The bedside lamps (lighting.json
    "lamps", S19) come from the staging's pieces, so a file with lamps needs the staging data (staging.json)."""
    if data.get("lamps") and staging is None:
        raise ValueError("lighting.json has lamps: give the staging data (its lamps.staging file) too")
    name = name or data["default_look"]
    if name not in data["looks"]:
        raise ValueError(f"no look named {name!r}; looks: {sorted(data['looks'])}")
    for fixture in all_fixtures(data):
        unknown = sorted(set(fixture.get("on_in_looks", [])) - set(data["looks"]))
        if unknown:  # a misspelt look would leave the fixture dark in every look
            raise ValueError(f"{fixture['id']}: on_in_looks names no look {unknown}; looks: {sorted(data['looks'])}")
    look = data["looks"][name]
    site = data["site"]
    when = parse_time(look["time_local"])
    azimuth, elevation = solar_position(site["latitude_deg"], site["longitude_deg"], when)
    pitch, yaw = sun_rotation_unreal(azimuth, elevation, site["plan_y_bearing_deg"])
    return {
        "look": name, "time_local": look["time_local"], "sun_azimuth_deg": round(azimuth, 3),
        "sun_elevation_deg": round(elevation, 3), "sun_rotation": {"pitch": round(pitch, 4), "yaw": round(yaw, 4)},
        # Below the horizon the sun still lights the sky atmosphere (twilight), but Unreal's ground-level transmittance
        # ignores the planet (SkyAtmosphereCommonData.cpp, TransmittanceMinLightElevationAngle -90), so it would light
        # the house from below: its diffuse and specular scales go to 0 (S14, D043).
        "sun_surface_scale": 1.0 if elevation > 0 else 0.0, "twilight": bool(look.get("twilight")),
        "ev100": float(look["ev100"]), "exposure_bias": exposure_bias(look["ev100"]),
        "ev100_outside": float(look["ev100_outside"]), "exposure_bias_outside": exposure_bias(look["ev100_outside"]),
        "inside_volumes": inside_volume_plan(data),
        "fixtures_on": bool(look["fixtures_on"]), "fixtures": fixture_plan(data, record, name, look),
        "lamps": lamp_plan(data, staging, name, look) if staging is not None else [],
    }
