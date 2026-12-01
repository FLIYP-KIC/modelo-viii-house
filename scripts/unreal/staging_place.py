"""Place the S11 staging (D025, D028) in its own sub-level of L_House. Run inside the Unreal Editor with L_House open
(Output Log, Cmd box):

    py "<repo>/scripts/unreal/staging_place.py"            import the models not yet imported, then place every piece
    py "<repo>/scripts/unreal/staging_place.py" --remove   take away every actor this script placed (assets stay)

From unreal/staging/staging.json, in this order:
1. Checks, before anything changes: every file of every model against its record (a Poly Haven model's .gltf, .bin and
   textures against the record of the download batch it names, a built piece's .glb against its build record,
   SHA-256), so nothing else enters the project; that each model is either not imported yet or was imported from
   these very files (the source's SHA-256 is kept in the mesh's metadata tag); and that the look-dev instances the
   built pieces need exist.
2. Imports each missing model into <content>/<model> through a copy of Interchange's glTF assets pipeline with
   "Combine Static Meshes: All", every mesh forced to a static mesh, no animations and no import offset (made on first
   use, its settings checked on every run), so a model of several parts becomes one mesh with its parts in place
   (a file that animates a part, as the TV console's does, would otherwise bring that part in as a skeletal mesh),
   and checks that mesh's bounds against the model's own: glTF (X, Y, Z) arrives as Unreal (X, Z, Y) x 100 (GLTFCore
   ConversionUtilities.h), the house's frame with Y negated (staging_pieces.py). A failed import or check deletes that
   model's folder again and stops the run before anything is placed.
3. Makes or reuses the staging sub-level (always loaded) and places one static mesh actor per piece, labelled
   "<label_prefix><name>" in the outliner folder "Staging", turned to its facing (staging_pieces.yaw_unreal); a built
   piece's slots get look-dev instances by slot name. Only when every piece is placed are the actors of the previous
   run removed; if a placement fails, the new actors are removed again and the sub-level is left as it was.
4. Saves the sub-level, L_House (which lists its sub-levels) and the new assets without a revision-control checkout
   (IMPORT-001), and makes L_House the current level again.

It never touches the house's imported actors or their sub-levels. verify_house.py needs --allow "Staging" afterwards.

S15 (D045) places the site with the same script: --staging unreal/site/site.json (sub-level L_House_Site, outliner
folder "Site", label prefix "Site | "; two models built by scripts/run_site_build.py in house coordinates, whose
bounds come from their build record: "bounds_from_record"); verify_house.py then needs --allow "Site" as well.
S15 step 3 (D047): a built piece may name its own instance for a slot ("materials": {slot: instance}), so one model
placed many times (the copies of the house on the street's other lots) takes a different paint on each; every slot it
names must be one of the mesh's, and every instance must exist.
S15 step 3 part 3 (D047), the plants (--staging unreal/site/plants.json, sub-level L_House_Plants): a piece may carry a
uniform "scale" (read back like its place and turn), and a Poly Haven model may name imported materials to draw opaque
("opaque_materials": glTF BLEND leaves whose texture has no alpha; each gets a blend-mode override, saved, and then no
material of the model may still draw translucent) and may ask for no collision ("collision": false: its mesh is set to
simple-as-complex with no simple shapes and the NoCollision profile, saved, so its actors are placed without physics
built from millions of leaf triangles). Both run before any piece is placed, on every run. verify_house.py then needs
--allow "Plants" too.
Writes work/staging-place-<mode>-<UTC>.json.
"""

import argparse
import hashlib
import importlib.util
import json
import math
from pathlib import Path
import re
import sys

import unreal

HERE = Path(__file__).resolve().parent
OUTLINER_FOLDER = "Staging"
SOURCE_TAG = "staging_source_sha256"
BOUNDS_TOLERANCE_CM = 1.0
SCALE_TOLERANCE = 1e-4
BOUNDS_RELATIVE = 1e-6  # plus this share of the bound: float32 keeps about 7 digits (the S15 far land reaches 200 km)
COMPONENT_SETTINGS = {"affect_distance_field_lighting", "affect_dynamic_indirect_lighting", "cast_shadow",
                      "visible_in_ray_tracing"}
assets_lib = unreal.EditorAssetLibrary
actors_sub = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
levels_sub = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


common = load("house_unreal", HERE / "house_unreal.py")
pieces_lib = load("staging_pieces", HERE.parent / "staging_pieces.py")


def key(name):
    return re.sub(r"[^a-z0-9]", "", str(name).lower())


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def checked_source(data, model, spec):
    """(file to import, its local extent in house metres, files checked) after checking every file against its record."""
    if spec["source"] == "polyhaven":
        batch = pieces_lib.download_batch(data, spec)
        folder = Path(batch["folder"]).expanduser()
        record = json.loads(common.repo_path(batch["evidence"], ".json", "evidence").read_text(encoding="utf-8"))
        rows = [r for r in record["files"] if r["file"].startswith(f"{model}/")]
        if not rows or not all(r["md5_match"] for r in rows) or spec["file"] not in {r["file"] for r in rows}:
            raise RuntimeError(f"{model}: its files are not all checked downloads in {batch['evidence']}")
        source, extent = folder / spec["file"], tuple(map(tuple, spec["local_extent_m"]))
    else:
        record = json.loads(common.repo_path(data["built"]["record"], ".json", "exports").read_text(encoding="utf-8"))
        rows = [r for r in record["pieces"] if r["piece"] == model]
        if record.get("status") != "built" or len(rows) != 1:
            raise RuntimeError(f"{model}: not in {data['built']['record']}; run its build (scripts/run_staging_build.py "
                               "or scripts/run_site_build.py)")
        # a staging piece's extent comes from its boxes; a site model (S15) is built in house coordinates and its
        # record carries its bounds
        if data["built"].get("bounds_from_record"):
            extent = tuple(map(tuple, rows[0]["bounds_m"]))
        else:
            extent = pieces_lib.extent(pieces_lib.PIECES[model])
        folder, source = common.REPO, common.REPO / rows[0]["file"]
    for row in rows:
        path = folder / row["file"]
        if not path.is_file() or sha256(path) != row["sha256"]:
            raise RuntimeError(f"{path} is missing or differs from its record; nothing was changed")
    return source, extent, len(rows)


def meshes_in(folder, kind="StaticMesh"):
    if not assets_lib.does_directory_exist(folder):
        return []
    return [assets_lib.load_asset(p) for p in assets_lib.list_assets(folder, recursive=True, include_folder=False)
            if str(assets_lib.find_asset_data(p).asset_class_path.asset_name) == kind]


def enum_value(enum, words):
    """The member of an Unreal enum whose name ends with these words ("static mesh" finds IFMT_STATIC_MESH)."""
    want = key(words)
    found = [getattr(enum, name) for name in dir(enum) if name.isupper() and key(name).endswith(want)]
    if len(found) != 1:
        raise RuntimeError(f"{enum.__name__} has {len(found)} members ending in '{words}'; nothing was changed")
    return found[0]


def plan_model(data, model, spec):
    """Check one model without changing anything: its files, and whether it is imported already from these files."""
    source, extent, files_checked = checked_source(data, model, spec)
    folder, digest = f"{data['content']}/{model}", sha256(source)
    assets = assets_lib.list_assets(folder, recursive=True, include_folder=False) if assets_lib.does_directory_exist(folder) else []
    meshes = meshes_in(folder)
    if not assets:
        state = "import"
    elif len(meshes) == 1 and assets_lib.get_metadata_tag(meshes[0], SOURCE_TAG) == digest:
        state = "reuse"
    else:
        raise RuntimeError(f"{folder} holds {len(assets)} assets that are not an import of the checked {source.name} "
                           "(an interrupted or older import). Run staging_place.py --remove, delete that folder in the "
                           "Content Browser, then run this again. Nothing was changed")
    return {"model": model, "source": source, "extent": extent, "files_checked": files_checked, "sha256": digest,
            "folder": folder, "state": state, "mesh": meshes[0] if state == "reuse" else None}


def staging_pipelines(data):
    """[the combining copy of the glTF assets pipeline, the glTF material pipeline]; the copy is made on first use."""
    path, made = data["pipeline"], False
    if assets_lib.does_asset_exist(path):
        pipeline = assets_lib.load_asset(path)
    else:
        pipeline = assets_lib.duplicate_asset(data["pipeline_source"].split(".")[0], path)
        if pipeline is None:
            raise RuntimeError(f"could not copy {data['pipeline_source']} to {path}")
        made = True
    mesh = pipeline.get_editor_property("mesh_pipeline")
    common_meshes = pipeline.get_editor_property("common_meshes_properties")
    animation = pipeline.get_editor_property("animation_pipeline")
    wanted = {"combine_static_meshes_behavior": (mesh, unreal.InterchangeCombineStaticMeshesBehavior.ALL),
              # A file that animates a part (the TV console's door paths) would make that part a rigid skeletal mesh,
              # apart from the combined static mesh (S11 family room, first run): every mesh static, no animations.
              "force_all_mesh_as_type": (common_meshes, enum_value(unreal.InterchangeForceMeshType, "static mesh")),
              "import_animations": (animation, False),
              # No import offset: the bounds check and staging_pieces' yaw assume the plain glTF conversion.
              "import_offset_rotation": (pipeline, unreal.Rotator(roll=0.0, pitch=0.0, yaw=0.0)),
              "import_offset_translation": (pipeline, unreal.Vector(0.0, 0.0, 0.0)),
              "import_offset_uniform_scale": (pipeline, 1.0)}
    for name, (owner, value) in wanted.items():
        if owner.get_editor_property(name) != value:
            owner.set_editor_property(name, value)
            made = True
    wrong = [name for name, (owner, value) in wanted.items() if owner.get_editor_property(name) != value]
    if wrong:
        raise RuntimeError(f"{path}: these settings did not stay as set: {wrong}")
    if made:
        assets_lib.save_loaded_asset(pipeline)
    return [pipeline.get_path_name(), data["material_pipeline"]]


def bounds_report(mesh, extent):
    """The mesh's bounds against the model's own (house frame, metres; Unreal has Y negated, centimetres)."""
    (x0, y0, z0), (x1, y1, z1) = extent
    want = ((x0 * 100, -y1 * 100, z0 * 100), (x1 * 100, -y0 * 100, z1 * 100))
    box = mesh.get_bounding_box()
    got = ((box.min.x, box.min.y, box.min.z), (box.max.x, box.max.y, box.max.z))
    drift = max(abs(a - b) for a, b in zip(got[0] + got[1], want[0] + want[1]))
    allowed = BOUNDS_TOLERANCE_CM + BOUNDS_RELATIVE * max(abs(v) for v in want[0] + want[1])
    if drift > allowed:
        raise RuntimeError(f"{mesh.get_name()}: bounds {got} differ from the model's {want} by {drift:.2f} cm "
                           f"(allowed {allowed:.2f})")
    return {"bounds_cm": [list(got[0]), list(got[1])], "bounds_drift_cm": round(drift, 3)}


def import_model(item, pipelines):
    """Import one model; on any failure its folder is deleted again, so a later run starts clean."""
    folder = item["folder"]
    try:
        manager = unreal.InterchangeManager.get_interchange_manager_scripted()
        # The Blueprint-callable ImportAsset has an out parameter (OutImportedObjects), so Python gets (ok, objects)
        # back (InterchangeManager.h); a bare tuple would always count as true.
        result = manager.import_asset(folder, unreal.InterchangeManager.create_source_data(str(item["source"])),
                                      common.import_params(pipelines=pipelines))
        if not (bool(result[0]) if isinstance(result, tuple) else bool(result)):
            raise RuntimeError(f"{item['model']}: Interchange did not import {item['source']}; see the Output Log")
        meshes, skeletal = meshes_in(folder), meshes_in(folder, "SkeletalMesh")
        if len(meshes) != 1 or skeletal:
            raise RuntimeError(f"{item['model']}: {len(meshes)} static and {len(skeletal)} skeletal meshes in {folder}, "
                               "expected one combined static mesh")
        checked = bounds_report(meshes[0], item["extent"])
        assets_lib.set_metadata_tag(meshes[0], SOURCE_TAG, item["sha256"])
        common.save_content(folder)
        if not assets_lib.save_loaded_asset(meshes[0], False):  # the tag must be on disk even if the import saved already
            raise RuntimeError(f"{item['model']}: could not save {meshes[0].get_path_name()}")
    except Exception:
        if assets_lib.does_directory_exist(folder):
            assets_lib.delete_directory(folder)
        raise
    return meshes[0], checked


def staging_level(world, path):
    """The staging sub-level, made current: reused if it is in the world, created (always loaded) otherwise."""
    levels = common.world_levels(world)
    if path in levels:
        if not levels_sub.set_current_level_by_name(path.rsplit("/", 1)[-1]):
            raise RuntimeError(f"could not make {path} the current level")
        return levels[path], False
    if assets_lib.does_asset_exist(path):
        raise RuntimeError(f"{path} exists but is not a sub-level of this world; add it or delete it, then run this again")
    streaming = unreal.EditorLevelUtils.create_new_streaming_level(unreal.LevelStreamingAlwaysLoaded, path, False)
    level = streaming.get_loaded_level() if streaming else None
    if not level:
        raise RuntimeError(f"could not create the sub-level {path}")
    unreal.EditorLevelUtils.make_level_current(streaming)
    return level, True


def placed_actors(data):
    """Actors whose label starts with the staging prefix: (in the staging sub-level, anywhere else)."""
    found = [a for a in actors_sub.get_all_level_actors() if a.get_actor_label().startswith(data["label_prefix"])]
    inside = [a for a in found if common.package_name(a) == data["sublevel"]]
    return inside, [a for a in found if a not in inside]


def place(data, piece, mesh, built_materials, new):
    """Spawn and dress one piece. The actor joins `new` as soon as it exists, so a failure while dressing it still
    lets the caller take it away again."""
    location = unreal.Vector(*pieces_lib.location_unreal(piece["location_m"]))
    rotation = unreal.Rotator(roll=0.0, pitch=0.0, yaw=pieces_lib.yaw_unreal(piece["facing_deg"]))
    actor = actors_sub.spawn_actor_from_object(mesh, location, rotation)
    if actor is None:
        raise RuntimeError(f"could not place {piece['name']}")
    new.append(actor)
    scale = piece_scale(piece)
    if scale != 1.0:
        actor.set_actor_scale3d(unreal.Vector(scale, scale, scale))
    return dress(data, piece, actor, location, built_materials)


def piece_scale(piece):
    scale = float(piece.get("scale", 1.0))
    if not 0.01 <= scale <= 100.0:
        raise RuntimeError(f"{piece['name']}: scale {scale} is not a size this script places")
    return scale


def dress(data, piece, actor, location, built_materials):
    actor.set_actor_label(f"{data['label_prefix']}{piece['name']}")
    actor.set_folder_path(data.get("outliner_folder", OUTLINER_FOLDER))
    slots, by_slot, by_name = {}, *built_materials
    overrides = piece.get("materials", {})
    if data["models"][piece["model"]]["source"] == "built":
        component, used = actor.static_mesh_component, set()
        for index, slot in enumerate(component.get_material_slot_names()):
            own = next((s for s in overrides if key(s) == key(slot)), None)
            match = by_name[overrides[own]] if own else next((m for s, m in by_slot.items() if key(s) == key(slot)), None)
            if match is None:
                raise RuntimeError(f"{piece['name']}: slot '{slot}' has no look-dev instance in staging.json")
            component.set_material(index, match)
            slots[str(slot)] = match.get_name()
            used.update({own} - {None})
        if set(overrides) - used:
            raise RuntimeError(f"{piece['name']}: its materials name slots the mesh lacks: {sorted(set(overrides) - used)}")
    elif overrides:
        raise RuntimeError(f"{piece['name']}: only a built piece's slots take instances by name")
    settings = component_settings(piece, actor.static_mesh_component)
    got = actor.get_actor_location()
    if max(abs(a - b) for a, b in zip((got.x, got.y, got.z), (location.x, location.y, location.z))) > 0.01:
        raise RuntimeError(f"{piece['name']} did not land where it was placed")
    # its turn too, by the direction it faces (any of a rotator's equal forms gives the same vector)
    yaw, forward = math.radians(pieces_lib.yaw_unreal(piece["facing_deg"])), actor.get_actor_forward_vector()
    if max(abs(forward.x - math.cos(yaw)), abs(forward.y - math.sin(yaw)), abs(forward.z)) > 1e-4:
        raise RuntimeError(f"{piece['name']} did not turn to its facing")
    scale, got_scale = piece_scale(piece), actor.get_actor_scale3d()
    if max(abs(v - scale) for v in (got_scale.x, got_scale.y, got_scale.z)) > SCALE_TOLERANCE:
        raise RuntimeError(f"{piece['name']} did not take its scale {scale}")
    placed = {"label": actor.get_actor_label(), "model": piece["model"], "location_cm": [round(v, 2) for v in (got.x, got.y, got.z)],
              "yaw": round(actor.get_actor_rotation().yaw, 3), "materials": slots}
    if settings:
        placed["component"] = settings
    if scale != 1.0:
        placed["scale"] = scale
    return placed


def component_settings(piece, component):
    """A piece's own mesh-component settings (site.json "component", the S15 far land): only those in
    COMPONENT_SETTINGS, each read back."""
    wanted = piece.get("component", {})
    unknown = sorted(set(wanted) - COMPONENT_SETTINGS)
    if unknown:
        raise RuntimeError(f"{piece['name']}: component settings {unknown} are not ones this script sets")
    for name, value in wanted.items():
        component.set_editor_property(name, value)
        if component.get_editor_property(name) != value:
            raise RuntimeError(f"{piece['name']}: {name} did not take the value {value}")
    return dict(wanted)


TRANSLUCENT_MODES = ("BLEND_TRANSLUCENT", "BLEND_ADDITIVE", "BLEND_MODULATE", "BLEND_ALPHA_COMPOSITE", "BLEND_ALPHA_HOLDOUT")


def model_materials(data, model):
    """{name: [material or instance assets]} in a model's own content folder."""
    folder, found = f"{data['content']}/{model}", {}
    for path in assets_lib.list_assets(folder, recursive=True, include_folder=False):
        if str(assets_lib.find_asset_data(path).asset_class_path.asset_name) in ("MaterialInstanceConstant", "Material"):
            asset = assets_lib.load_asset(path)
            found.setdefault(asset.get_name(), []).append(asset)
    return found


def drawn_blend(material):
    """The blend mode the material draws with now (UMaterialInterface.GetBlendMode, which a material instance takes
    from its applied overrides), as a name; None where this engine does not expose it to Python."""
    getter = getattr(material, "get_blend_mode", None)
    return getattr(getter(), "name", str(getter())) if getter else None


def opaque_materials(data, model, spec):
    """The imported materials a model names under "opaque_materials" (S15 plants), set to draw opaque by a blend-mode
    override (an instance) or its blend mode (a material) and saved; then no material of the model may draw
    translucent. [their paths]. Each name must be one material of the model's own folder."""
    names = spec.get("opaque_materials", [])
    if not names:
        return []
    found = model_materials(data, model)
    missing = sorted(n for n in names if len(found.get(n, [])) != 1)
    if missing:
        raise RuntimeError(f"{model}: opaque_materials {missing} are not one material each in "
                           f"{data['content']}/{model}; nothing was placed")
    done = []
    for name in names:
        material = found[name][0]
        if isinstance(material, unreal.MaterialInstanceConstant):
            overrides = material.get_editor_property("base_property_overrides")
            changed = not (overrides.get_editor_property("override_blend_mode")
                           and overrides.get_editor_property("blend_mode") == unreal.BlendMode.BLEND_OPAQUE)
            if changed:  # the struct comes back as a copy: change it, then set it back
                overrides.set_editor_property("override_blend_mode", True)
                overrides.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
                material.set_editor_property("base_property_overrides", overrides)
                unreal.MaterialEditingLibrary.update_material_instance(material)
        else:
            changed = material.get_editor_property("blend_mode") != unreal.BlendMode.BLEND_OPAQUE
            if changed:
                material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_OPAQUE)
                unreal.MaterialEditingLibrary.recompile_material(material)
        if changed:
            common.save_packages([material.get_outermost()])
        done.append(material.get_path_name())
    still = sorted(f"{name} ({mode})" for name, assets in found.items() for a in assets
                   for mode in [drawn_blend(a)] if mode in TRANSLUCENT_MODES)
    if still:
        raise RuntimeError(f"{model}: still drawn translucent after the overrides: {still}; nothing was placed")
    if any(drawn_blend(found[name][0]) is None for name in names):
        unreal.log_warning(f"staging_place: {model}: this engine does not report a material's drawn blend mode to "
                           "Python; the overrides were set and saved but not read back from the drawn material")
    return done


def collision_off(model, spec, mesh):
    """A model with "collision": false (S15 plants): before any of its actors is placed, its mesh gets simple-as-complex
    collision with no simple shapes (nothing to build from its triangles) and the NoCollision profile, read back and
    saved. True if it changed. apply_mesh_rules.py --no-collision checks the same afterwards."""
    if spec.get("collision", True):
        return False
    body = mesh.get_editor_property("body_setup")
    changed = False
    if body.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX:
        body.set_editor_property("collision_trace_flag", unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX)
        changed = True
    instance = body.get_editor_property("default_instance")
    if instance.get_editor_property("collision_enabled") != unreal.CollisionEnabled.NO_COLLISION:
        instance.set_editor_property("collision_profile_name", "NoCollision")
        instance.set_editor_property("collision_enabled", unreal.CollisionEnabled.NO_COLLISION)
        body.set_editor_property("default_instance", instance)
        changed = True
    back = body.get_editor_property("default_instance").get_editor_property("collision_enabled")
    if (body.get_editor_property("collision_trace_flag") != unreal.CollisionTraceFlag.CTF_USE_SIMPLE_AS_COMPLEX
            or back != unreal.CollisionEnabled.NO_COLLISION):
        raise RuntimeError(f"{model}: its mesh did not take 'no collision'; nothing was placed")
    if changed and not assets_lib.save_loaded_asset(mesh, False):
        raise RuntimeError(f"could not save {mesh.get_path_name()}")
    return changed


def save_levels(world, level, persistent):
    common.save_packages([level.get_outermost()])
    if persistent in {p.get_name() for p in unreal.EditorLoadingAndSavingUtils.get_dirty_map_packages()}:
        common.save_packages([world.get_outermost()])
    if not levels_sub.set_current_level_by_name(persistent.rsplit("/", 1)[-1]):
        unreal.log_warning(f"staging_place: could not make {persistent} current again")


def built_instances(data):
    """(({slot: look-dev instance}, {instance name: instance} for the pieces' own "materials"), the instances' folder)."""
    lookdev = json.loads(common.repo_path("unreal/lookdev/materials.json", ".json", "unreal").read_text(encoding="utf-8"))
    folder = lookdev["folders"]["instances"]
    names = set(data.get("built", {}).get("materials", {}).values())
    names.update(n for piece in data["pieces"] for n in piece.get("materials", {}).values())
    loaded = {}
    for name in sorted(names):
        path = f"{folder}/{name}.{name}"
        if not assets_lib.does_asset_exist(path):
            raise RuntimeError(f"{path} does not exist; run lookdev_build.py first. Nothing was changed")
        loaded[name] = assets_lib.load_asset(path)
    by_slot = {slot: loaded[name] for slot, name in data.get("built", {}).get("materials", {}).items()}
    return (by_slot, loaded), folder


def run_place(data, world, persistent, report):
    plans = {model: plan_model(data, model, spec) for model, spec in data["models"].items()}  # nothing changes yet
    built, instances_folder = built_instances(data)
    pipelines = staging_pipelines(data) if any(p["state"] == "import" for p in plans.values()) else None
    meshes, models = {}, {}
    for model, item in plans.items():
        if item["state"] == "import":
            mesh, checked = import_model(item, pipelines)
        else:
            mesh, checked = item["mesh"], bounds_report(item["mesh"], item["extent"])
        meshes[model] = mesh
        models[model] = {"source": str(item["source"]), "files_checked": item["files_checked"],
                         "imported_now": item["state"] == "import", "mesh": mesh.get_path_name(), **checked}
        opaque = opaque_materials(data, model, data["models"][model])
        if opaque:
            models[model]["opaque_materials"] = opaque
        if not data["models"][model].get("collision", True):
            models[model]["collision_off_set_now"] = collision_off(model, data["models"][model], mesh)
    old, _ = placed_actors(data)
    level, created = staging_level(world, data["sublevel"])
    new, pieces = [], []
    try:
        for piece in data["pieces"]:
            pieces.append(place(data, piece, meshes[piece["model"]], built, new))
    except Exception as error:  # put the sub-level back as it was: the previous run's actors are still there
        for actor in new:
            actors_sub.destroy_actor(actor)
        try:
            save_levels(world, level, persistent)
        except Exception as cleanup:  # keep the first error; say the levels may hold unsaved changes
            unreal.log_error(f"staging_place: placing failed ({error}), and saving the clean-up failed too ({cleanup}): "
                             "close L_House without saving, then run this again")
        raise
    for actor in old:
        actors_sub.destroy_actor(actor)
    save_levels(world, level, persistent)
    # An instance's first use on a Nanite mesh switches on its Nanite usage flag and marks it unsaved (S10, and the
    # two staging fabrics in S11 step 4); save those instances, and only those, as lookdev_assign.py does.
    dirty = [p for p in unreal.EditorLoadingAndSavingUtils.get_dirty_content_packages() if p.get_name().startswith(f"{instances_folder}/")]
    if dirty:
        common.save_packages(dirty)
    report.update({"removed": len(old), "sublevel_created": created, "models": models, "pieces": pieces, "placed": len(pieces),
                   "material_packages_saved": sorted(p.get_name() for p in dirty)})


def main():
    parser = argparse.ArgumentParser(prog="staging_place.py")
    parser.add_argument("--staging", default="unreal/staging/staging.json")
    parser.add_argument("--remove", action="store_true", help="take away every actor this script placed")
    args = parser.parse_args(sys.argv[1:])
    data = json.loads(common.repo_path(args.staging, ".json", "unreal").read_text(encoding="utf-8"))
    house, _ = common.load_groups("exports/house-v3.1/groups.json")
    persistent, world = house["persistent_level"], common.editor_world()
    if common.package_name(world) != persistent:
        raise RuntimeError(f"open {persistent} first; the editor has {common.package_name(world)} open")
    common.refuse_unsaved_levels()
    inside, elsewhere = placed_actors(data)
    if elsewhere:
        raise RuntimeError(f"staging-labelled actors outside {data['sublevel']}: "
                           f"{[a.get_actor_label() for a in elsewhere][:10]}; move or delete them first")
    mode = "remove" if args.remove else "place"
    report = {"run_at_utc": common.now_utc(), "mode": mode, "staging_file": args.staging, "sublevel": data["sublevel"]}
    if mode == "place":
        run_place(data, world, persistent, report)
    elif data["sublevel"] in common.world_levels(world):
        level = common.world_levels(world)[data["sublevel"]]
        for actor in inside:
            actors_sub.destroy_actor(actor)
        save_levels(world, level, persistent)
        report["removed"] = len(inside)
    else:
        report.update({"removed": 0, "note": "no staging sub-level in this world: nothing to remove"})
    report["status"] = "passed"
    output = common.write_report("staging-place", mode, report)
    imported = sum(1 for m in report.get("models", {}).values() if m["imported_now"])
    unreal.log(f"staging_place ({mode}): passed; {report.get('placed', 0)} pieces placed, {report['removed']} removed, "
               f"{imported} models imported now; report {output}")


main()
