"""Apply, or check, the house's collision and Nanite rules on imported static meshes (plans S03 and S08).

Run inside the Unreal Editor (Output Log, Cmd box):

    py "<repo>/scripts/unreal/apply_mesh_rules.py" --content /Game/House/<Name> [<more folders>]            apply (idempotent)
    py "<repo>/scripts/unreal/apply_mesh_rules.py" --content /Game/House/<Name> [<more folders>] --check    read only
    py "<repo>/scripts/unreal/apply_mesh_rules.py" --groups exports/house-v3.1/groups.json [--check]          every group's folder (S08)
    py "<repo>/scripts/unreal/apply_mesh_rules.py" --content /Game/House/Plants --no-collision --preserve-area [--check]
                                                                                                             the S15 plants

Rules:
- every static mesh under --content: exact-shape collision ("Use Complex Collision As Simple"), so walls and
  floors block and door openings stay open. Interchange's import gave these meshes no simple collision at all
  (S07b, S03); its fallback option builds convex hulls, which would fill door and window openings;
- meshes with a translucent material (blend mode translucent, additive or modulate) or a slot named for glass or
  water (since S10: the look-dev glass instance goes on those slots as an actor override): Nanite off, because Nanite
  does not render translucent materials; every other mesh: Nanite on (UNREAL_PROJECT.md). Since S10 the rule works
  both ways, so a mesh wrongly switched off is switched back on;
- the meshes named in NO_NANITE: Nanite off (S15 LOOK-004: the overhead wires, whose material moves their vertices to
  keep them about a pixel wide; Nanite would simplify the thin tubes away first. S16 step 3: the island cooktop's glass
  and its four zone rings, 0.5 mm proud of the glass: with the glass drawn by Nanite the rings did not show, with or
  without Nanite on the rings themselves, and they did with r.Nanite 0; probably Nanite's rounding of positions, which
  on these metre-scale meshes reaches millimetres, as S12's shower floors and S13's slab slit found);
- meshes named "... door leaf": collision off by default, because the model's doors are closed (D019,
  provisional). This is set on the mesh, not the actor: imported actors use their mesh's default collision
  (bUseDefaultCollision), so a per-actor setting is overridden when the game starts (found in S03). The same door's
  "... handle" meshes get no collision too, or they would stand alone in the opening (S08); glass doors, which have
  no "door leaf" mesh, keep their collision.
- with --no-collision (S15 step 3 part 3, D047: the plants): every mesh in those folders gets no collision at all,
  "Use Simple Collision As Complex" with no simple shapes and the NoCollision profile, so the walker passes through
  foliage and no later rebuild builds collision from millions of leaf triangles (staging_place.py sets the same
  before it places the plants: "collision": false). Nanite as above;
- with --preserve-area (the plants): Nanite keeps each mesh's area as it simplifies it with distance (shape
  preservation "Preserve Area"), so a tree seen from far away keeps its leaves; without it Nanite thins the many small
  separate leaves away and the trees read as bare branches (S15 step 3 part 3's first pictures).

Run it again after every reimport: meshes a reimport adds arrive with the pipeline's defaults. Applying saves only
the meshes it changes, and the levels those changes marked as unsaved (S08). Both modes write
work/unreal-mesh-rules-<apply|check>-<content folder>-<UTC>.json with every mesh's collision complexity, door-rule
collision and Nanite state; --check reports meshes that break a rule.
With several folders the report is named after the first, with "-and-<n>-more".
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

import unreal

REPO = Path(__file__).resolve().parents[2]
TRANSLUCENT_WORDS = re.compile(r"(?<![a-z])(glass|water)(?![a-z])")  # whole words: not "Roof_waterproofing" (S10)
NO_NANITE = {
    "site_wires",
    "Kitchen_cooktop_v2", "Kitchen_cooktop_v2___burner", "Kitchen_cooktop_v2___burner_001",
    "Kitchen_cooktop_v2___burner_002", "Kitchen_cooktop_v2___burner_003",
}
DOOR_LEAF = "door_leaf"
HANDLE = "handle"
meshes_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assets_lib = unreal.EditorAssetLibrary


def static_meshes(content):
    for path in assets_lib.list_assets(content, recursive=True, include_folder=False):
        if str(assets_lib.find_asset_data(path).asset_class_path.asset_name) == "StaticMesh":
            yield assets_lib.load_asset(path)


def no_collision_names(meshes):
    """Door leaves, and the handles of those same doors: 'Door_7___powder_room___door_leaf' and
    'Door_7___powder_room___handle' (or '..._handle_001')."""
    names = [m.get_name() for m in meshes]
    doors = {n.lower().split(DOOR_LEAF)[0] for n in names if DOOR_LEAF in n.lower()}
    return {n for n in names if DOOR_LEAF in n.lower() or any(n.lower().startswith(door + HANDLE) for door in doors)}


def translucent_blend(material):
    """True or False from the material's blend mode (a material instance's override first), None if unreadable."""
    try:
        mode = None
        if isinstance(material, unreal.MaterialInstance):
            overrides = material.get_editor_property("base_property_overrides")
            if overrides.get_editor_property("override_blend_mode"):
                mode = overrides.get_editor_property("blend_mode")
        if mode is None:
            mode = material.get_base_material().get_editor_property("blend_mode")
        return mode in (unreal.BlendMode.BLEND_TRANSLUCENT, unreal.BlendMode.BLEND_ADDITIVE, unreal.BlendMode.BLEND_MODULATE)
    except Exception:  # an unexpected material class: fall back to the slot name
        return None


def is_translucent(mesh):
    """A slot named for glass or water counts even when its imported material is opaque: S10's look-dev overrides put
    the translucent glass instance on those slots (actor overrides do not change the mesh's own material), and the
    three WC water surfaces kept Nanite until then because their imported material was opaque."""
    for slot in mesh.get_editor_property("static_materials"):
        if TRANSLUCENT_WORDS.search(str(slot.get_editor_property("material_slot_name")).lower()):
            return True
        material = slot.get_editor_property("material_interface")
        if material and translucent_blend(material):
            return True
    return False


def state(mesh, no_collision, preserve_area=False):
    body = mesh.get_editor_property("body_setup")
    complexity = meshes_sub.get_collision_complexity(mesh)
    enabled = body.get_editor_property("default_instance").get_editor_property("collision_enabled")
    return {"collision_complexity": getattr(complexity, "name", str(complexity)),
            "default_collision": getattr(enabled, "name", str(enabled)),
            "nanite": bool(meshes_sub.get_nanite_settings(mesh).get_editor_property("enabled")),
            "translucent": is_translucent(mesh), "nanite_off_by_name": mesh.get_name() in NO_NANITE,
            "no_collision_by_rule": mesh.get_name() in no_collision,
            # read only where asked (--preserve-area), so the house's own runs never depend on this property
            "nanite_area_kept": area_kept(meshes_sub.get_nanite_settings(mesh)) if preserve_area else None}


def shape_key(settings):
    """The Nanite settings' property that keeps a simplified mesh's area: shape_preservation (an enum, newer engines)
    or preserve_area (a flag)."""
    for name in ("shape_preservation", "preserve_area"):
        try:
            settings.get_editor_property(name)
            return name
        except Exception:  # not a property of this engine's MeshNaniteSettings
            continue
    raise RuntimeError("this engine's Nanite settings have neither shape_preservation nor preserve_area")


def area_kept(settings):
    key = shape_key(settings)
    value = settings.get_editor_property(key)
    return value is True if key == "preserve_area" else getattr(value, "name", str(value)).endswith("PRESERVE_AREA")


def breaks(row, collision_off=False, preserve_area=False):
    problems = []
    if preserve_area and not row["nanite_area_kept"]:
        problems.append("Nanite does not preserve area (--preserve-area)")
    if collision_off:
        if row["collision_complexity"] != "CTF_USE_SIMPLE_AS_COMPLEX" or row["default_collision"] != "NO_COLLISION":
            problems.append("collision not off (--no-collision)")
    elif row["collision_complexity"] != "CTF_USE_COMPLEX_AS_SIMPLE":
        problems.append("collision not complex-as-simple")
    if row["translucent"] and row["nanite"]:
        problems.append("translucent with Nanite on")
    if row["nanite_off_by_name"] and row["nanite"]:
        problems.append("named in NO_NANITE with Nanite on")
    if not row["translucent"] and not row["nanite_off_by_name"] and not row["nanite"]:
        problems.append("opaque with Nanite off")
    if row["no_collision_by_rule"] and row["default_collision"] != "NO_COLLISION":
        problems.append("door leaf or its handle with collision")
    return problems


def apply_rules(mesh, wants_no_collision, collision_off=False, preserve_area=False):
    """set_editor_property sends the editor's change notifications, which rebuild the body setup's physics data;
    the StaticMeshEditorSubsystem setter rebuilds the mesh after a Nanite change. Returns the rules applied. With
    collision_off (--no-collision) the trace flag becomes simple-as-complex before anything else, so a later rebuild
    has no triangles to build collision from."""
    applied = []
    body = mesh.get_editor_property("body_setup")
    flag = unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX if collision_off else unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE
    if body.get_editor_property("collision_trace_flag") != flag:
        body.set_editor_property("collision_trace_flag", flag)
        applied.append("simple_as_complex" if collision_off else "complex_as_simple")
    if wants_no_collision:
        instance = body.get_editor_property("default_instance")
        if instance.get_editor_property("collision_enabled") != unreal.CollisionEnabled.NO_COLLISION:
            instance.set_editor_property("collision_profile_name", "NoCollision")
            instance.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION)
            body.set_editor_property("default_instance", instance)
            applied.append("no_collision")
    nanite = meshes_sub.get_nanite_settings(mesh)
    wants_nanite = not is_translucent(mesh) and mesh.get_name() not in NO_NANITE
    if nanite.get_editor_property("enabled") != wants_nanite:
        nanite.set_editor_property("enabled", wants_nanite)
        meshes_sub.set_nanite_settings(mesh, nanite, True)
        applied.append("nanite_on" if wants_nanite else "nanite_off")
    if preserve_area:
        nanite = meshes_sub.get_nanite_settings(mesh)
        if not area_kept(nanite):
            key = shape_key(nanite)
            nanite.set_editor_property(key, True if key == "preserve_area" else unreal.NaniteShapePreservation.PRESERVE_AREA)
            meshes_sub.set_nanite_settings(mesh, nanite, True)
            applied.append("nanite_preserve_area")
    if applied:
        assets_lib.save_loaded_asset(mesh)
    return applied


def main():
    parser = argparse.ArgumentParser(prog="apply_mesh_rules.py")
    parser.add_argument("--content", nargs="+", default=[])
    parser.add_argument("--groups", help="a house groups.json under exports/: every group's content folder")
    parser.add_argument("--check", action="store_true", help="report only; change nothing")
    parser.add_argument("--no-collision", action="store_true",
                        help="every mesh in these folders gets no collision at all (S15 plants)")
    parser.add_argument("--preserve-area", action="store_true",
                        help="Nanite keeps every mesh's area as it simplifies it (foliage: S15 plants)")
    args = parser.parse_args(sys.argv[1:])
    folders = list(args.content)
    if args.groups:
        groups = (REPO / args.groups).resolve()
        if not groups.is_relative_to(REPO / "exports") or not groups.is_file():
            raise RuntimeError("--groups must name an existing JSON file under exports/")
        folders += [g["content"] for g in json.loads(groups.read_text(encoding="utf-8"))["groups"]]
    if not folders or not all(f.startswith("/Game/") for f in folders):
        raise RuntimeError("give --content folders under /Game/, or --groups")
    dirty_before = {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()}
    applied, meshes = {}, {}
    for content in folders:
        found = list(static_meshes(content))
        no_collision = {m.get_name() for m in found} if args.no_collision else no_collision_names(found)
        for mesh in found:
            name = f"{content.rstrip('/')}/{mesh.get_name()}" if len(folders) > 1 else mesh.get_name()
            if not args.check:
                applied[name] = apply_rules(mesh, mesh.get_name() in no_collision, args.no_collision, args.preserve_area)
            meshes[name] = row = state(mesh, no_collision, args.preserve_area)
            row["breaks"] = breaks(row, args.no_collision, args.preserve_area)
        if not args.check:
            assets_lib.save_directory(content, only_if_is_dirty=True, recursive=True)  # also meshes left dirty by an interrupted run
    saved_levels = []
    if not args.check:
        # Changing a mesh's collision or Nanite marks the levels that use it as changed (S08). Save those, and only
        # those, without a revision-control checkout (IMPORT-001); levels with earlier unsaved changes are left alone.
        caused = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages() if p.get_name() not in dirty_before]
        if caused and not unreal.EditorLoadingAndSavingUtils.save_packages(caused, False):
            raise RuntimeError(f"could not save {[p.get_name() for p in caused]}")
        saved_levels = sorted(p.get_name() for p in caused)
    mode = "check" if args.check else "apply"
    report = {"run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "mode": mode,
              "content": folders[0] if len(folders) == 1 else folders, "no_collision": args.no_collision, "preserve_area": args.preserve_area,
              "level": unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0],
              "applied": {k: v for k, v in applied.items() if v}, "levels_saved": saved_levels, "meshes": meshes,
              "meshes_breaking_a_rule": sorted(name for name, row in meshes.items() if row["breaks"])}
    stamp = report["run_at_utc"].replace(":", "").replace("-", "").replace("+0000", "Z")
    label = folders[0].rstrip("/").split("/")[-1] + (f"-and-{len(folders) - 1}-more" if len(folders) > 1 else "")
    output = REPO / "work" / f"unreal-mesh-rules-{mode}-{label}-{stamp}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=1) + "\n")
    unreal.log(f"apply_mesh_rules ({mode}): {len(meshes)} meshes in {len(folders)} folders, "
               f"{sum(len(v) for v in applied.values())} rule changes, "
               f"{len(report['meshes_breaking_a_rule'])} breaking a rule; report {output}")


main()
