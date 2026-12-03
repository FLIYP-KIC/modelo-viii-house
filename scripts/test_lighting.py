#!/usr/bin/env python3
"""Offline checks of the S11 step 5 lighting: unreal/lighting/lighting.json and the maths in scripts/lighting_math.py
that scripts/unreal/lighting_place.py uses in Unreal. Run in CI:

    python3 scripts/test_lighting.py -v

The sun's position is compared with an independent, lower-accuracy method (Spencer's 1971 Fourier series for the
declination and the equation of time), so a slip in either would show. Unreal-side results (placement, read-back
checks, pictures) are in the session's reports.
"""

from datetime import datetime, timedelta, timezone
import json
import math
from pathlib import Path
import re
import unittest

import lighting_math as lm

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "unreal/lighting/lighting.json").read_text(encoding="utf-8"))
RECORD = json.loads((ROOT / DATA["export_record"]).read_text(encoding="utf-8"))
GROUPS = json.loads((ROOT / "exports/house-v3.1/groups.json").read_text(encoding="utf-8"))
RECORD_GROUP_01 = json.loads((ROOT / "exports/house-v3.1/01-gf-shell/export-record.json").read_text(encoding="utf-8"))
# Every E-1 fixture is lit: S11 step 5, S12 step 3 and, outside (porch, carport, rear, the pier), S13 step 3. The site's
# street lights (S15 step 3 part 2, D047) are lighting.json's site_fixtures; scripts/test_site.py checks their places.
ROWS = {f["id"]: f for f in lm.all_fixtures(DATA)}
TEMPLATE_SWITCHES = {"DirectionalLight": "affects_world", "SkyLight": "affects_world", "ExponentialHeightFog": "visible"}
ASSET_NAME = re.compile(r"^[A-Za-z0-9_]+$")


def spencer(latitude, longitude, when):
    """(azimuth, elevation) by Spencer's series (about 0.1-0.5 degree), independent of lighting_math's Meeus terms."""
    when = when.astimezone(timezone.utc)
    day = when.timetuple().tm_yday
    gamma = 2 * math.pi / 365 * (day - 1 + (when.hour - 12) / 24)
    eqtime = 229.18 * (0.000075 + 0.001868 * math.cos(gamma) - 0.032077 * math.sin(gamma)
                       - 0.014615 * math.cos(2 * gamma) - 0.040849 * math.sin(2 * gamma))
    decl = (0.006918 - 0.399912 * math.cos(gamma) + 0.070257 * math.sin(gamma) - 0.006758 * math.cos(2 * gamma)
            + 0.000907 * math.sin(2 * gamma) - 0.002697 * math.cos(3 * gamma) + 0.00148 * math.sin(3 * gamma))
    minutes = when.hour * 60 + when.minute + when.second / 60
    hour_angle = math.radians((minutes + eqtime + 4 * longitude) / 4 - 180)
    lat = math.radians(latitude)
    cos_zenith = math.sin(lat) * math.sin(decl) + math.cos(lat) * math.cos(decl) * math.cos(hour_angle)
    zenith = math.acos(cos_zenith)
    elevation = 90 - math.degrees(zenith)
    north = (math.sin(decl) - math.sin(lat) * cos_zenith) / (math.cos(lat) * math.sin(zenith))
    azimuth = math.degrees(math.acos(max(-1.0, min(1.0, north))))
    return (azimuth if hour_angle <= 0 else 360 - azimuth), elevation


def angle_gap(a, b):
    return abs((a - b + 180) % 360 - 180)


class SunTests(unittest.TestCase):
    def test_matches_an_independent_method_through_the_year(self):
        site = DATA["site"]
        start = datetime(2026, 1, 1, 7, 0, tzinfo=timezone(timedelta(hours=-4)))
        for step in range(0, 365 * 24, 37):  # every 37 hours: all seasons and times of day
            when = start + timedelta(hours=step)
            azimuth, elevation = lm.solar_position(site["latitude_deg"], site["longitude_deg"], when)
            if elevation < 5:
                continue
            ref_azimuth, ref_elevation = spencer(site["latitude_deg"], site["longitude_deg"], when)
            self.assertLess(abs(elevation - ref_elevation), 0.6, when)
            if elevation < 80:  # near the zenith a small error swings the azimuth
                self.assertLess(angle_gap(azimuth, ref_azimuth), 1.5, when)

    def test_noon_elevation_at_the_equinox(self):
        # On 2026-03-20 the declination is close to 0, so the noon sun stands at 90 - latitude in the south.
        lat, lon = DATA["site"]["latitude_deg"], DATA["site"]["longitude_deg"]
        best = max((lm.solar_position(lat, lon, datetime(2026, 3, 20, 16, m, tzinfo=timezone.utc)) for m in range(0, 60)),
                   key=lambda r: r[1])
        self.assertAlmostEqual(best[1], 90 - lat, delta=0.6)
        self.assertLess(angle_gap(best[0], 180), 3)

    def test_needs_a_time_zone(self):
        with self.assertRaises(ValueError):
            lm.solar_position(18.0, -66.0, datetime(2026, 2, 15, 15, 30))

    def test_every_look_is_in_daylight_or_civil_twilight_at_the_site(self):
        for name, look in DATA["looks"].items():
            when = lm.parse_time(look["time_local"])
            self.assertIsNotNone(when.tzinfo, name)
            self.assertEqual(when.utcoffset(), timedelta(hours=-4), f"{name}: Puerto Rico keeps AST, UTC-4, all year")
            elevation = lm.solar_position(DATA["site"]["latitude_deg"], DATA["site"]["longitude_deg"], when)[1]
            if look.get("twilight"):  # S14 (D043): after sunset, while the sky is still lit (civil twilight, to -6 degrees)
                self.assertTrue(-6 < elevation < 0, f"{name}: {elevation:.1f} degrees")
                self.assertTrue(look["fixtures_on"], f"{name}: a twilight look has every light on")
            else:
                self.assertGreater(elevation, 5, name)


class DirectionTests(unittest.TestCase):
    def test_rotation_round_trip(self):
        for azimuth in range(0, 360, 15):
            for elevation in (5, 30, 60, 85):
                for bearing in (0.0, 6.0, 186.0):
                    pitch, yaw = lm.sun_rotation_unreal(azimuth, elevation, bearing)
                    forward = lm.forward_from_rotation(pitch, yaw)
                    x, y, z = lm.toward_sun_house(azimuth, elevation, bearing)
                    for got, want in zip(forward, (-x, y, -z)):  # away from the sun, Y negated for Unreal
                        self.assertAlmostEqual(got, want, places=9)

    def test_known_directions(self):
        # North along +Y (bearing 0): an eastern sun lies along +X, so its light travels along Unreal -X (yaw 180).
        pitch, yaw = lm.sun_rotation_unreal(90, 0, 0.0)
        self.assertAlmostEqual(pitch, 0, places=9)
        self.assertAlmostEqual(abs(yaw), 180, places=9)
        # A southern sun lies along the house's -Y (Unreal +Y), so its light travels along Unreal -Y (yaw -90).
        self.assertAlmostEqual(lm.sun_rotation_unreal(180, 0, 0.0)[1], -90, places=9)
        self.assertAlmostEqual(lm.sun_rotation_unreal(180, 40, 0.0)[0], -40, places=9)

    def test_light_enters_from_the_sun_side_of_the_house(self):
        # Checked against the plan, not the formula: with the front to the north (bearing 188, S15 / D045), a western
        # sun shines in through the house's right (+X, carport) side, so its light travels along -X; a southern sun
        # shines in through the rear (the house's +Y), so its light travels toward the front, the house's -Y, which is
        # Unreal +Y.
        bearing = DATA["site"]["plan_y_bearing_deg"]
        self.assertAlmostEqual(bearing, 188.0, places=6)
        west = lm.forward_from_rotation(*lm.sun_rotation_unreal(270, 30, bearing))
        self.assertLess(west[0], -0.85)
        self.assertLess(west[2], 0)
        south = lm.forward_from_rotation(*lm.sun_rotation_unreal(188, 30, bearing))
        self.assertGreater(south[1], 0.85)
        # The default look's afternoon sun (south-west) comes in through the rear-right: toward -X and the front.
        plan = lm.look_plan(DATA, RECORD)
        sun = lm.forward_from_rotation(plan["sun_rotation"]["pitch"], plan["sun_rotation"]["yaw"])
        self.assertTrue(sun[0] < 0 and sun[1] > 0 and sun[2] < 0, sun)

    def test_orientation_matches_the_site_grid(self):
        # The rear points along the street grid's bearing turned half round: the carport faces the new street (D045).
        site = json.loads((ROOT / "unreal/site/site.json").read_text(encoding="utf-8"))
        self.assertAlmostEqual(DATA["site"]["plan_y_bearing_deg"], (site["layout"]["grid_bearing_deg"] + 180) % 360, places=6)
        self.assertAlmostEqual(lm.bearing_of_house_direction(0, -1, DATA["site"]["plan_y_bearing_deg"]), 8.0, places=6)

    def test_azimuth_wraps_smoothly(self):
        a = lm.forward_from_rotation(*lm.sun_rotation_unreal(359.5, 40, 6.0))
        b = lm.forward_from_rotation(*lm.sun_rotation_unreal(0.5, 40, 6.0))
        self.assertLess(math.dist(a, b), 0.02)

    def test_site_orientation(self):
        bearing = DATA["site"]["plan_y_bearing_deg"]
        self.assertTrue(0 <= bearing < 360)
        # The documented reading (D045): front about 8, the living and dining side windows (the house's -X) about 98.
        self.assertAlmostEqual(lm.bearing_of_house_direction(0, -1, bearing), (bearing + 180) % 360, places=9)
        self.assertAlmostEqual(lm.bearing_of_house_direction(-1, 0, bearing), (bearing + 270) % 360, places=9)

    def test_site_is_in_puerto_rico(self):
        site = DATA["site"]
        self.assertTrue(17.8 <= site["latitude_deg"] <= 18.6 and -67.3 <= site["longitude_deg"] <= -65.2)
        for key in ("latitude_deg", "longitude_deg"):
            self.assertEqual(round(site[key], 3), site[key], "kept at neighbourhood precision (0.001 degree)")


class LightUnitTests(unittest.TestCase):
    def test_temperature_colour_keeps_the_luminance(self):
        for kelvin in range(2000, 10001, 500):
            self.assertAlmostEqual(lm.luminance(lm.temperature_rgb(kelvin)), 1.0, delta=2e-3, msg=kelvin)

    def test_temperature_colours(self):
        r, g, b = lm.temperature_rgb(3000)
        self.assertTrue(r > g > b, "3000 K is warm")
        for channel in lm.temperature_rgb(6500):
            self.assertAlmostEqual(channel, 1.0, delta=0.06)

    def test_luminance_and_exposure(self):
        self.assertAlmostEqual(lm.rect_luminance_nits(math.pi, 1.0, 1.0), 1.0)
        self.assertAlmostEqual(lm.illuminance_below(math.pi, 1.0), 1.0)
        self.assertEqual(lm.exposure_bias(8.5), -8.5)
        # Unreal's manual exposure (physical camera off) scales by 2^bias from EV100 0: a surface of 2^n cd/m2 at EV100 n
        # comes out as 1.0, as a camera exposed for it would.
        for ev100 in (6.0, 8.5, 12.0):
            self.assertAlmostEqual(2 ** ev100 * 2 ** lm.exposure_bias(ev100), 1.0)

    def test_face_instances_follow_type_and_output(self):
        names = {}
        for fixture in lm.all_fixtures(DATA):
            key = (fixture["type"], fixture["lumens"])
            names.setdefault(lm.diffuser_instance_name(DATA, fixture), set()).add(key)
        self.assertTrue(all(len(keys) == 1 for keys in names.values()), "one face instance per type and output")


class DataTests(unittest.TestCase):
    def test_places(self):
        self.assertTrue(DATA["sublevel"].startswith("/Game/House/Maps/L_House_"))
        self.assertTrue(DATA["content"].startswith("/Game/House/"))
        self.assertEqual(DATA["status"], "approved")  # with the S11 look, LOOK-001 (D034)
        self.assertTrue(DATA["label_prefix"].strip())

    def test_no_house_actor_shares_the_label_prefix(self):
        # verify_house.py --allow "Lighting" leaves out mesh actors whose label starts with the prefix (ignoring case and
        # punctuation); no house object may start that way, or the check could hide it.
        key = re.sub(r"[^a-z0-9]", "", DATA["label_prefix"].lower())
        for group in GROUPS["groups"]:
            spec = json.loads((ROOT / group["spec"]).read_text(encoding="utf-8"))
            record = json.loads((ROOT / spec["output_record"]).read_text(encoding="utf-8"))
            for obj in record["objects"]:
                self.assertFalse(re.sub(r"[^a-z0-9]", "", obj["name"].lower()).startswith(key), obj["name"])

    def test_physical_ranges(self):
        self.assertTrue(100000 <= DATA["sun"]["illuminance_lux"] <= 135000, "sunlight outside the atmosphere")
        self.assertAlmostEqual(DATA["sun"]["source_angle_deg"], 0.5357, delta=0.01)
        self.assertTrue(0.5 <= DATA["sky_light"]["intensity"] <= 2.0)
        for name, look in DATA["looks"].items():
            self.assertTrue(3 <= look["ev100"] <= 16, f"{name}: an EV100 a camera would use")
            self.assertIsInstance(look["fixtures_on"], bool)
        self.assertIn(DATA["default_look"], DATA["looks"])

    def test_template_actors(self):
        self.assertEqual({t["class"]: t["switch"] for t in DATA["template_actors"]}, TEMPLATE_SWITCHES)

    def test_fixture_types(self):
        keys = [t["asset_key"] for t in DATA["fixture_types"].values()]
        self.assertEqual(len(keys), len(set(keys)))
        for name, kind in DATA["fixture_types"].items():
            self.assertTrue(ASSET_NAME.match(kind["asset_key"]), name)
            self.assertTrue(1800 <= kind["temperature_k"] <= 6500, name)
            self.assertTrue(all(0.05 <= m <= 1.2 for m in kind["face_m"]), name)
            self.assertTrue(0 < kind["face_below_housing_cm"] <= 1 and 0 < kind["light_below_face_cm"] <= 1, name)
            self.assertGreaterEqual(kind["attenuation_radius_cm"], 500, f"{name}: reaches across its room")
            self.assertTrue(kind["cast_shadows"], f"{name}: without shadows a light passes through walls")
            self.assertTrue("RFI-007" in kind["status"] or "D047" in kind["status"],
                            f"{name}: an assumption (the E-sheets' RFI-007, the street's D047), not a scheduled fixture")


class FixtureTests(unittest.TestCase):
    def test_every_fixture_is_lit_once(self):
        drawn = {o["name"].split(" | ")[0] for o in RECORD["objects"]
                 if o["name"].split(" | ")[1] in ("ceiling light fixture", "wall light fixture (sconce)")}
        ids = [f["id"] for f in DATA["fixtures"]]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(set(ids), drawn)

    def test_fixture_rows(self):
        for fixture in DATA["fixtures"]:
            name, _ = lm.housing_bounds(RECORD, fixture["id"])
            self.assertEqual(name.split(" | ")[2], fixture["room"], fixture["id"])
            self.assertIn(fixture["type"], DATA["fixture_types"])
            is_sconce = name.split(" | ")[1] == "wall light fixture (sconce)"
            self.assertEqual(fixture["type"] == "wall_sconce_led", is_sconce, f"{fixture['id']}: type follows the E-1 symbol")
            self.assertTrue(200 <= fixture["lumens"] <= 5000, fixture["id"])
            self.assertTrue(ASSET_NAME.match(lm.diffuser_instance_name(DATA, fixture)), fixture["id"])

    def test_plan_places_each_light_under_its_housing(self):
        for name in DATA["looks"]:
            plan = lm.look_plan(DATA, RECORD, name)
            self.assertEqual(plan["fixtures_on"], DATA["looks"][name]["fixtures_on"])
            self.assertEqual([f["id"] for f in plan["fixtures"]], list(ROWS))
            for fixture in plan["fixtures"]:
                row = ROWS[fixture["id"]]
                _, ((x0, y0, z0), (x1, y1, _)) = lm.fixture_housing(RECORD, row)
                face, light = fixture["face_location_cm"], fixture["light_location_cm"]
                self.assertAlmostEqual(face[0], (x0 + x1) * 50, places=6)
                self.assertAlmostEqual(face[1], -(y0 + y1) * 50, places=6, msg="Y negated for Unreal")
                self.assertTrue(z0 * 100 - 1 < face[2] < z0 * 100, "just under the housing's bottom face")
                self.assertTrue(face[2] - 1 < light[2] < face[2], "the light just under the face")
                self.assertEqual(light[:2], face[:2])
                self.assertTrue(all(f <= h for f, h in zip(fixture["face_m"], fixture["housing_m"])), "face fits the housing")
                self.assertAlmostEqual(fixture["face_luminance_nits"],
                                       fixture["lumens"] / (math.pi * fixture["face_m"][0] * fixture["face_m"][1]), places=2)
                if "on_in_looks" in row:  # a street light: on in the looks it names only, whatever the look's switch
                    self.assertEqual(fixture["on"], name in row["on_in_looks"], f"{fixture['id']} in {name}")
                else:
                    self.assertEqual(fixture["on"], plan["fixtures_on"])

    def test_street_lights(self):
        site = DATA["site_fixtures"]
        self.assertTrue(site, "S15 step 3 part 2 (D047): the street lights")
        ids = [f["id"] for f in site]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertFalse(set(ids) & {f["id"] for f in DATA["fixtures"]})
        for fixture in site:
            self.assertTrue(fixture["id"].startswith("S15-SL") and ASSET_NAME.match(fixture["id"].replace("-", "_")))
            self.assertEqual(fixture["type"], "cobra_head_led")
            self.assertTrue(1000 <= fixture["lumens"] <= 20000, fixture["id"])
            self.assertEqual(fixture["on_in_looks"], ["twilight"], "D047: lit only in the twilight look")
            self.assertTrue(DATA["looks"]["twilight"].get("twilight"))
            (x0, y0, z0), (x1, y1, z1) = fixture["housing_bounds_m"]
            self.assertTrue(x0 < x1 and y0 < y1 and z0 < z1, fixture["id"])
            self.assertLess(y1, 0.0, f"{fixture['id']}: over the street, in front of the house")
            self.assertTrue(ASSET_NAME.match(lm.diffuser_instance_name(DATA, fixture)), fixture["id"])
        for name, look in DATA["looks"].items():
            on = [f["id"] for f in lm.look_plan(DATA, RECORD, name)["fixtures"] if f["id"] in ids and f["on"]]
            self.assertEqual(on, ids if name == "twilight" else [], name)

    def test_a_misspelt_look_in_on_in_looks_is_refused(self):
        data = json.loads(json.dumps(DATA))
        data["site_fixtures"][0]["on_in_looks"] = ["twilght"]
        with self.assertRaises(ValueError):
            lm.look_plan(data, RECORD, "day")
        for fixture in lm.all_fixtures(DATA):
            self.assertTrue(set(fixture.get("on_in_looks", [])) <= set(DATA["looks"]), fixture["id"])

    def test_unknown_look_is_refused(self):
        with self.assertRaises(ValueError):
            lm.look_plan(DATA, RECORD, "no-such-look")


OUTDOOR = {"E1-024", "E1-034", "E1-035", "E1-036", "E1-037"}  # rear overhang, porch, carport, carport pier (S13, D041)


def inside_boxes_holding(point_m):
    return [b["name"] for b in DATA["exposure"]["inside"] if all(b["min_m"][i] <= point_m[i] <= b["max_m"][i] for i in range(3))]


class ExposureAreaTests(unittest.TestCase):
    """S14 (D043): an outside exposure (the unbound volume) and an inside one (a bound volume per box)."""

    def test_every_look_has_both_exposures(self):
        for name, look in DATA["looks"].items():
            self.assertTrue(3 <= look["ev100_outside"] <= 16, name)
            self.assertGreaterEqual(look["ev100_outside"], look["ev100"], f"{name}: outside is the brighter scene")
            plan = lm.look_plan(DATA, RECORD, name)
            self.assertEqual(plan["exposure_bias_outside"], -look["ev100_outside"])
            self.assertEqual(len(plan["inside_volumes"]), len(DATA["exposure"]["inside"]))

    def test_boxes_lie_within_the_house_and_blend_a_little(self):
        slab = next(o for o in RECORD_GROUP_01["objects"] if o["name"] == "Ground slab | footprint A-1")["bounds_m"]
        for box in DATA["exposure"]["inside"]:
            for axis in (0, 1):
                self.assertGreaterEqual(box["min_m"][axis], slab[0][axis] - 0.16, box["name"])
                self.assertLessEqual(box["max_m"][axis], slab[1][axis] + 1e-3, box["name"])
        self.assertTrue(0 < DATA["exposure"]["inside_blend_radius_cm"] <= 100)

    def test_indoor_lights_are_inside_and_outdoor_lights_outside(self):
        # A point 30 cm under each E-1 housing stands in the room it lights: the boxes must follow the walls.
        for fixture in DATA["fixtures"]:
            _, ((x0, y0, z0), (x1, y1, _)) = lm.housing_bounds(RECORD, fixture["id"])
            holding = inside_boxes_holding(((x0 + x1) / 2, (y0 + y1) / 2, z0 - 0.3))
            if fixture["id"] in OUTDOOR:
                self.assertEqual(holding, [], fixture["id"])
            else:
                self.assertTrue(holding, f"{fixture['id']} ({fixture['room']}) is in no inside box")
        for fixture in DATA["site_fixtures"]:  # the street lights stand outside, under the outside exposure
            (x0, y0, z0), (x1, y1, _) = fixture["housing_bounds_m"]
            self.assertEqual(inside_boxes_holding(((x0 + x1) / 2, (y0 + y1) / 2, z0 - 0.3)), [], fixture["id"])

    def test_unreal_boxes_negate_y(self):
        for box, plan in zip(DATA["exposure"]["inside"], lm.inside_volume_plan(DATA)):
            self.assertAlmostEqual(plan["centre_cm"][1], -(box["min_m"][1] + box["max_m"][1]) * 50, places=2)
            self.assertTrue(all(h > 0 for h in plan["half_size_cm"]), box["name"])

    def test_a_sun_below_the_horizon_lights_no_surface(self):
        for name, look in DATA["looks"].items():
            plan = lm.look_plan(DATA, RECORD, name)
            self.assertEqual(plan["sun_surface_scale"], 0.0 if plan["sun_elevation_deg"] <= 0 else 1.0, name)
            self.assertEqual(plan["twilight"], bool(look.get("twilight")), name)
        self.assertEqual(lm.look_plan(DATA, RECORD, "twilight")["sun_surface_scale"], 0.0)

    def test_inverted_box_is_refused(self):
        bad = {"exposure": {"inside": [{"name": "x", "min_m": [1, 0, 0], "max_m": [0, 1, 1]}]}}
        with self.assertRaises(ValueError):
            lm.inside_volume_plan(bad)


if __name__ == "__main__":
    unittest.main()
