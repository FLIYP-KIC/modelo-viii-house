"""Put the look-dev material instances on the house's imported actors, check them, or take them off (plan S10).
Run inside the Unreal Editor with L_House open (Output Log, Cmd box):

    py "<repo>/scripts/unreal/lookdev_assign.py" --apply     set each slot's override to its instance (idempotent)
    py "<repo>/scripts/unreal/lookdev_assign.py" --check     read only: does every slot show its instance?
    py "<repo>/scripts/unreal/lookdev_assign.py" --remove    clear the overrides this script sets (back to the imports)

The instance for a slot comes from its Blender material: the mesh's material slot name (Interchange names slots after
the Blender materials), else the name of the mesh asset's own material there, compared without case or punctuation
with the "blender" names in unreal/lookdev/materials.json. Each match must be one of the materials the group's export
record lists for that object, so a wrong match cannot pass silently. The file's object_overrides then put a room
variant (a child instance with no "blender" name, LOOKDEV.md) on the slots of one Blender material on named objects,
for example satin steel on the kitchen's sink bowls; an override that matches no slot stops --apply and --check
before any change, while --remove still takes off every room variant it finds.

Why actor overrides: S09 proved that a material set on an imported actor survives import_house.py --reimport (each
group's sub-level opened on its own, D021). The imported materials (44 per-group copies of 14 Blender materials) are
left untouched for comparison. A reimport that adds or renames an object brings an actor without an override, so run
--apply again after every reimport (UPDATE_RUNBOOK.md), then --check.

Before applying it looks for overrides it did not set (another material than the import's or an instance's) and
stops, listing them, unless --force is given: those would otherwise be replaced, and --remove would not restore them.
The same apply/check/remove cycle manages a component-level Nanite fallback (FLOOR_FALLBACKS) on the two thin
floor-tile sheets, the group 01 ground floor finish (S11 floor comparison) and the group 02 upper floor finish (S12
step 4: with Nanite on, the 16 m sheet drew over the 2 cm shower floors and their drains), and on the three concrete
slabs (S13 step 4: with Nanite on, a slit showed along every facade where a slab meets the walls). Only the record's
objects are touched; the 1 m scale cube (SCALE_REF_1m_cube, the engine's grid material) is left as the only
expected slot without an instance. Applying and removing save only the sub-levels they changed, without a
revision-control checkout (IMPORT-001), plus any look-dev instance left unsaved because Unreal switched on its
Nanite usage flag when it was first used on a Nanite mesh. Writes work/lookdev-assign-<mode>-<UTC>.json.
"""

import argparse
from collections import Counter
import importlib.util
import json
from pathlib import Path
import re
import sys

import unreal

# The thin tile sheets that draw from their fallback mesh instead of Nanite (LOOKDEV.md, Floor tile rendering).
FLOOR_FALLBACKS = (
    {"group": "01", "object": "Ground floor finish", "level": "/Game/House/Maps/L_House_01_GF_Shell",
     "mesh": "/Game/House/Architecture/01_GF_Shell/Ground_floor_finish.Ground_floor_finish"},
    {"group": "02", "object": "Upper floor finish", "level": "/Game/House/Maps/L_House_02_UF_Shell",
     "mesh": "/Game/House/Architecture/02_UF_Shell/Upper_floor_finish.Upper_floor_finish"},
    # S13 step 4: with Nanite on, the 16 m slabs' edges drew about 2 cm short of the walls, a slit along every facade
    {"group": "01", "object": "Ground slab | footprint A-1", "level": "/Game/House/Maps/L_House_01_GF_Shell",
     "mesh": "/Game/House/Architecture/01_GF_Shell/Ground_slab___footprint_A-1.Ground_slab___footprint_A-1"},
    {"group": "02", "object": "Upper floor slab | 6 in", "level": "/Game/House/Maps/L_House_02_UF_Shell",
     "mesh": "/Game/House/Architecture/02_UF_Shell/Upper_floor_slab___6_in.Upper_floor_slab___6_in"},
    {"group": "03", "object": "Roof slab | 5 in nominal", "level": "/Game/House/Maps/L_House_03_Roof",
     "mesh": "/Game/House/Architecture/03_Roof/Roof_slab___5_in_nominal.Roof_slab___5_in_nominal"},
)
EXPECTED_WITHOUT_INSTANCE = {"SCALE_REF_1m_cube"}
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def load_common():
    path = Path(__file__).with_name("house_unreal.py")
    spec = importlib.util.spec_from_file_location("house_unreal", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def key(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def instance_table(data):
    """{key(blender material): instance asset path} for the house instances. A room variant (a child instance with
    no "blender" name, LOOKDEV.md) is not matched by material name, so it is skipped here."""
    folder = data["folders"]["instances"]
    table = {}
    for row in (r for r in data["instances"] if r.get("blender")):
        path = f"{folder}/{row['name']}.{row['name']}"
        if not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"{path} does not exist; run lookdev_build.py first")
        table[key(row["blender"])] = path
    return table


def override_table(data, group_ids, need_assets):
    """{(group id, object name, key(blender material)): room variant asset path} from object_overrides, for the
    selected groups. Each override must name a room variant (an instance row without a "blender" name) whose parent
    is the house instance of the overridden Blender material. need_assets: the variants must exist (not for --remove,
    which must still clear them when the file and the project disagree)."""
    folder = data["folders"]["instances"]
    variants = {r["name"]: r for r in data["instances"] if not r.get("blender")}
    house = {key(r["blender"]): r["name"] for r in data["instances"] if r.get("blender")}
    table = {}
    for row in data.get("object_overrides", []):
        if row["instance"] not in variants:
            raise RuntimeError(f"object_overrides: {row['instance']} is not a room variant in materials.json")
        if variants[row["instance"]]["parent"] != house.get(key(row["blender"])):
            raise RuntimeError(f"object_overrides: {row['instance']} is not a child of the house instance for "
                               f"'{row['blender']}'; it would land on the wrong material's slots")
        if row["group"] not in group_ids:
            continue
        path = f"{folder}/{row['instance']}.{row['instance']}"
        if need_assets and not unreal.EditorAssetLibrary.does_asset_exist(path):
            raise RuntimeError(f"{path} does not exist; run lookdev_build.py first")
        for name in row["objects"]:
            slot = (row["group"], name, key(row["blender"]))
            if slot in table:
                raise RuntimeError(f"object_overrides: {row['group']} {name} ({row['blender']}) is listed twice")
            table[slot] = path
    return table


def slot_material_key(component, index):
    """The slot's Blender material, as a key: from the slot name, else from the mesh's own material there."""
    names = component.get_material_slot_names()
    if index < len(names) and str(names[index]) not in ("", "None"):
        return key(names[index])
    own = component.static_mesh.get_material(index)
    return key(own.get_name()) if own else ""


def plan(groups, table, overrides):
    """Rows of (group id, object name, actor, component, slot index, wanted instance path or None, reason), the
    problems found, and the override keys that matched a slot."""
    by_key = {}
    for actor in actors_sub.get_all_level_actors():
        by_key.setdefault(key(actor.get_actor_label()), []).append(actor)
    rows, problems, used = [], [], set()
    for group in groups:
        for obj in (o for o in group["record"]["objects"] if o["type"] == "MESH"):
            found = by_key.get(key(obj["name"]), [])
            if len(found) != 1:
                problems.append(f"{group['id']} {obj['name']}: {len(found)} actors")
                continue
            allowed = {key(m) for m in obj.get("materials", [])}
            for component in found[0].get_components_by_class(unreal.StaticMeshComponent):
                if not component.static_mesh:
                    continue
                for index in range(component.get_num_materials()):
                    slot = slot_material_key(component, index)
                    override = (group["id"], obj["name"], slot)
                    wanted = None
                    if slot in allowed:
                        wanted = overrides.get(override) or table.get(slot)
                        if override in overrides:
                            used.add(override)
                    reason = None if wanted else ("expected: scale reference" if obj["name"] in EXPECTED_WITHOUT_INSTANCE
                                                  else f"slot '{slot}' not in the record's {sorted(allowed)} or without an instance")
                    rows.append((group["id"], obj["name"], found[0], component, index, wanted, reason))
    return rows, problems, used


def current(component, index):
    material = component.get_material(index)
    return material.get_path_name() if material else None


def foreign_overrides(rows, ours):
    """Slots whose material is neither the mesh's own (imported) material nor one of these instances: an override
    someone set by hand or another script. --apply would replace it and --remove would not bring it back."""
    found = []
    for group_id, name, _, component, index, _, _ in rows:
        own = component.static_mesh.get_material(index)
        now = current(component, index)
        if now not in ours and now != (own.get_path_name() if own else None):
            found.append({"group": group_id, "object": name, "slot": index, "material": now})
    return found


def floor_components(rows, common, levels):
    """Resolve the floor sheets' fallback targets before changing any materials or level packages: (spec, actor,
    component) for each FLOOR_FALLBACKS row whose sub-level is in the groups file."""
    found = []
    for spec in FLOOR_FALLBACKS:
        if spec["level"] not in levels:
            continue
        targets = {(actor, component) for group, name, actor, component, *_ in rows
                   if group == spec["group"] and name == spec["object"]}
        if len(targets) != 1:
            raise RuntimeError(f"expected one group {spec['group']} {spec['object']} component, found {len(targets)}")
        actor, component = targets.pop()
        if common.package_name(actor) != spec["level"] or component.static_mesh.get_path_name() != spec["mesh"]:
            raise RuntimeError(f"unexpected {spec['object']} asset or sub-level")
        found.append((spec, actor, component))
    return found


def floor_override(mode, actor, component):
    before = bool(component.disallow_nanite)
    wanted = mode != "remove"
    if mode != "check" and before != wanted:
        actor.modify()
        component.modify()
        component.set_editor_property("disallow_nanite", wanted)
    actual = bool(component.disallow_nanite)
    return {"actor": actor.get_path_name(), "before": before, "actual": actual, "expected": wanted,
            "changed": before != actual, "passed": actual == wanted}


def run(mode, rows, ours):
    changed, mismatched = [], []
    for group_id, name, actor, component, index, wanted, _ in rows:
        now = current(component, index)
        if mode == "apply" and wanted and now != wanted:
            actor.modify()  # set_material() alone does not mark the actor's level as changed
            component.set_material(index, unreal.EditorAssetLibrary.load_asset(wanted))
            changed.append(f"{group_id} {name} [{index}]")
        elif mode == "remove" and now in ours:
            actor.modify()
            component.set_material(index, None)  # back to the mesh's own (imported) material
            changed.append(f"{group_id} {name} [{index}]")
        elif mode == "check" and wanted and now != wanted:
            mismatched.append({"group": group_id, "object": name, "slot": index, "expected": wanted, "actual": now})
    return changed, mismatched


def main():
    common = load_common()
    parser = argparse.ArgumentParser(prog="lookdev_assign.py")
    mode = parser.add_mutually_exclusive_group(required=True)
    for name in ("apply", "check", "remove"):
        mode.add_argument(f"--{name}", action="store_true")
    parser.add_argument("--groups", default="exports/house-v3.1/groups.json")
    parser.add_argument("--materials", default="unreal/lookdev/materials.json")
    parser.add_argument("--force", action="store_true", help="with --apply: replace other overrides found on these slots")
    args = parser.parse_args(sys.argv[1:])
    selected = "apply" if args.apply else "check" if args.check else "remove"
    house, groups = common.load_groups(args.groups)
    world = common.editor_world()
    if common.package_name(world) != house["persistent_level"]:
        raise RuntimeError(f"open {house['persistent_level']} first; the editor has {common.package_name(world)} open")
    missing_levels = sorted(g["level"] for g in groups if g["level"] not in common.world_levels(world))
    if missing_levels:
        raise RuntimeError(f"house sub-levels not loaded: {missing_levels}")
    if selected != "check":
        common.refuse_unsaved_levels()
    data = json.loads(common.repo_path(args.materials, ".json", "unreal").read_text(encoding="utf-8"))
    table = instance_table(data)
    overrides = override_table(data, {g["id"] for g in groups}, need_assets=selected != "remove")
    # Every room variant in the file counts as ours, used or not, so one left on a slot after its override was
    # dropped is still taken off by --remove and replaced by --apply instead of blocking it as someone else's.
    instances = data["folders"]["instances"]
    ours = set(table.values()) | {f"{instances}/{r['name']}.{r['name']}" for r in data["instances"] if not r.get("blender")}
    rows, problems, used = plan(groups, table, overrides)
    if problems:
        raise RuntimeError(f"actors not matched once: {problems[:10]} ({len(problems)} in all); run verify_house.py")
    unused = sorted(set(overrides) - used)
    if unused and selected != "remove":  # --remove clears every variant it finds, matched or not
        raise RuntimeError(f"object_overrides that match no slot (renamed object or material?): {unused[:10]}; "
                           "nothing was changed. Fix unreal/lookdev/materials.json")
    foreign = foreign_overrides(rows, ours)
    if foreign and selected == "apply" and not args.force:
        raise RuntimeError(f"{len(foreign)} slots already carry another override, for example {foreign[:3]}; "
                           "nothing was changed. Rerun with --force to replace them")
    # Find the floor components before anything changes, but change them only after the materials went through, so a
    # failure in run() cannot leave the flag flipped in an unsaved sub-level.
    floor_targets = floor_components(rows, common, {g["level"] for g in groups})
    changed, mismatched = run(selected, rows, ours)
    floors = {}
    try:
        for spec, actor, component in floor_targets:
            floors[spec["object"]] = floor_override(selected, actor, component)
    except Exception:  # keep the changes made so far consistent on disk, then stop
        if changed or any(f["changed"] for f in floors.values()):
            common.save_packages(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
        raise
    if changed or any(f["changed"] for f in floors.values()):
        common.save_packages(unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages())
    # The first use of an instance on a Nanite mesh switches on its Nanite usage flag, which marks the instance as
    # unsaved (S10: 13 of the 15). Save those material packages too, and only those.
    materials = tuple(f"{folder}/" for folder in (data["folders"]["instances"], data["folders"]["lookdev"]))
    dirty_materials = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if p.get_name().startswith(materials)]
    if selected != "check" and dirty_materials:
        common.save_packages(dirty_materials)
    without = [{"group": g, "object": n, "slot": i, "reason": r} for g, n, _, _, i, w, r in rows if not w]
    unexpected = [row for row in without if row["object"] not in EXPECTED_WITHOUT_INSTANCE]
    report = {"run_at_utc": common.now_utc(), "mode": selected, "groups_file": args.groups, "materials_file": args.materials,
              "floor_fallbacks": floors, "slots": len(rows), "slots_with_an_instance": len(rows) - len(without),
              "per_instance": dict(Counter(w.rsplit(".", 1)[-1] for *_, w, _ in rows if w)),
              "per_group": dict(Counter(g for g, *_ in rows)),
              "without_instance": without, "other_overrides_found": foreign, "changed": len(changed),
              "material_packages_saved" if selected != "check" else "material_packages_unsaved": sorted(p.get_name() for p in dirty_materials), "changed_slots": changed[:50], "mismatched": mismatched}
    floor_failed = any(not f["passed"] for f in floors.values())
    report["status"] = "failed" if unexpected or floor_failed or (selected == "check" and mismatched) else "passed"
    unchecked = [spec["object"] for spec in FLOOR_FALLBACKS if spec["object"] not in floors]
    if unchecked:
        report["floor_fallbacks_not_checked"] = unchecked
        unreal.log_warning(f"lookdev_assign: the Nanite fallback of {unchecked} was not checked: their sub-levels are "
                           f"not in {args.groups}")
    floor_result = f"{sum(f['passed'] for f in floors.values())}/{len(FLOOR_FALLBACKS)} as expected"
    output = common.write_report("lookdev-assign", selected, report)
    unreal.log(f"lookdev_assign ({selected}): {report['status']}; {report['slots_with_an_instance']}/{len(rows)} slots have an "
               f"instance, {len(changed)} changed, {len(mismatched)} mismatched; floor fallback {floor_result}; report {output}")


main()
