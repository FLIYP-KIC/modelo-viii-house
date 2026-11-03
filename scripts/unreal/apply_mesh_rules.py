"""Apply, or check, the house's collision and Nanite rules on imported static meshes (plans S03 and S08).

Run inside the Unreal Editor (Output Log, Cmd box):

    py "<repo>/scripts/unreal/apply_mesh_rules.py" --content /Game/House/<Name>            apply (idempotent)
    py "<repo>/scripts/unreal/apply_mesh_rules.py" --content /Game/House/<Name> --check    read only

Rules:
- every static mesh under --content: exact-shape collision ("Use Complex Collision As Simple"), so walls and
  floors block and door openings stay open. Interchange's import gave these meshes no simple collision at all
  (S07b, S03); its fallback option builds convex hulls, which would fill door and window openings;
- meshes with a translucent material (blend mode translucent, additive or modulate; or a slot named for glass or
  water if the blend mode cannot be read): Nanite off, because Nanite does not render translucent materials;
- meshes named "... door leaf": collision off by default, because the model's doors are closed (D019,
  provisional). This is set on the mesh, not the actor: imported actors use their mesh's default collision
  (bUseDefaultCollision), so a per-actor setting is overridden when the game starts (found in S03).

Run it again after every reimport: meshes a reimport adds arrive with the pipeline's defaults. Applying saves only
the meshes it changes. Both modes write work/unreal-mesh-rules-<apply|check>-<content folder>-<UTC>.json with
every mesh's collision complexity, door-leaf collision and Nanite state; --check reports meshes that break a rule.
"""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys

import unreal

REPO = Path(__file__).resolve().parents[2]
TRANSLUCENT_WORDS = ("glass", "water")
NO_COLLISION_WORDS = ("door leaf",)
meshes_sub = unreal.get_editor_subsystem(unreal.StaticMeshEditorSubsystem)
assets_lib = unreal.EditorAssetLibrary


def static_meshes(content):
    for path in assets_lib.list_assets(content, recursive=True, include_folder=False):
        if str(assets_lib.find_asset_data(path).asset_class_path.asset_name) == "StaticMesh":
            yield assets_lib.load_asset(path)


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
    for slot in mesh.get_editor_property("static_materials"):
        material = slot.get_editor_property("material_interface")
        blend = translucent_blend(material) if material else None
        if blend is None:
            blend = any(word in str(slot.get_editor_property("material_slot_name")).lower() for word in TRANSLUCENT_WORDS)
        if blend:
            return True
    return False


def wants_no_collision(mesh):
    return any(word in mesh.get_name().lower().replace("_", " ") for word in NO_COLLISION_WORDS)


def state(mesh):
    body = mesh.get_editor_property("body_setup")
    complexity = meshes_sub.get_collision_complexity(mesh)
    enabled = body.get_editor_property("default_instance").get_editor_property("collision_enabled")
    return {"collision_complexity": getattr(complexity, "name", str(complexity)),
            "default_collision": getattr(enabled, "name", str(enabled)),
            "nanite": bool(meshes_sub.get_nanite_settings(mesh).get_editor_property("enabled")),
            "translucent": is_translucent(mesh), "door_leaf": wants_no_collision(mesh)}


def breaks(row):
    problems = []
    if row["collision_complexity"] != "CTF_USE_COMPLEX_AS_SIMPLE":
        problems.append("collision not complex-as-simple")
    if row["translucent"] and row["nanite"]:
        problems.append("translucent with Nanite on")
    if row["door_leaf"] and row["default_collision"] != "NO_COLLISION":
        problems.append("door leaf with collision")
    return problems


def apply_rules(mesh):
    """set_editor_property sends the editor's change notifications, which rebuild the body setup's physics data;
    the StaticMeshEditorSubsystem setter rebuilds the mesh after a Nanite change. Returns the rules applied."""
    applied = []
    body = mesh.get_editor_property("body_setup")
    if body.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE:
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_COMPLEX_AS_SIMPLE)
        applied.append("complex_as_simple")
    if wants_no_collision(mesh):
        instance = body.get_editor_property("default_instance")
        if instance.get_editor_property("collision_enabled") != unreal.CollisionEnabled.NO_COLLISION:
            instance.set_editor_property("collision_profile_name", "NoCollision")
            instance.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION)
            body.set_editor_property("default_instance", instance)
            applied.append("no_collision")
    nanite = meshes_sub.get_nanite_settings(mesh)
    if is_translucent(mesh) and nanite.get_editor_property("enabled"):
        nanite.set_editor_property("enabled", False)
        meshes_sub.set_nanite_settings(mesh, nanite, True)
        applied.append("nanite_off")
    if applied:
        assets_lib.save_loaded_asset(mesh)
    return applied


def main():
    parser = argparse.ArgumentParser(prog="apply_mesh_rules.py")
    parser.add_argument("--content", required=True)
    parser.add_argument("--check", action="store_true", help="report only; change nothing")
    args = parser.parse_args(sys.argv[1:])
    if not args.content.startswith("/Game/"):
        raise RuntimeError("--content must be a folder under /Game/")
    applied, meshes = {}, {}
    for mesh in static_meshes(args.content):
        if not args.check:
            applied[mesh.get_name()] = apply_rules(mesh)
        meshes[mesh.get_name()] = row = state(mesh)
        row["breaks"] = breaks(row)
    if not args.check:
        assets_lib.save_directory(args.content, only_if_is_dirty=True, recursive=True)  # also meshes left dirty by an interrupted run
    mode = "check" if args.check else "apply"
    report = {"run_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "mode": mode, "content": args.content,
              "level": unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world().get_path_name().split(".")[0],
              "applied": {k: v for k, v in applied.items() if v}, "meshes": meshes,
              "meshes_breaking_a_rule": sorted(name for name, row in meshes.items() if row["breaks"])}
    stamp = report["run_at_utc"].replace(":", "").replace("-", "").replace("+0000", "Z")
    output = REPO / "work" / f"unreal-mesh-rules-{mode}-{args.content.rstrip('/').split('/')[-1]}-{stamp}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, indent=1) + "\n")
    unreal.log(f"apply_mesh_rules ({mode}): {len(meshes)} meshes, {sum(len(v) for v in applied.values())} rule changes, "
               f"{len(report['meshes_breaking_a_rule'])} breaking a rule; report {output}")


main()
