"""Build the house's look-dev material system in Unreal (plan S10). Run inside the Unreal Editor (Output Log, Cmd box):

    py "<repo>/scripts/unreal/lookdev_build.py" [--materials unreal/lookdev/materials.json] [--reimport-textures]

From unreal/lookdev/materials.json it:
1. imports the approved texture files (ASSET_SOURCES.md: the S10 Poly Haven sets, S11's ambientCG stone) from the
   quarantine folder named there, after checking each file's SHA-256 against its download record (a set's "evidence",
   by default evidence/lookdev/2026-11-03-s10-texture-downloads.json), so only the registered downloads can enter the
   project. A set may name its own "source_folder", "evidence" and "unreal_folder", and may leave out a map (the
   stone has no ARM). A texture already imported is reused unless --reimport-textures.
   Colour maps stay sRGB; normal maps are set to "Normalmap" compression (DirectX, as downloaded); ARM maps (R = AO,
   G = roughness, B = metallic) are linear "Masks"; the .hdr becomes a cube texture (Interchange's default for .hdr);
2. rebuilds the master materials (lookdev_graph.py; S15 added the plants' foliage and the wires) and the sky material, and stops on any error found
   while translating a graph. The Metal shaders then compile in the background: their errors, if any, appear later in
   the Output Log, so "passed" here does not yet prove the shaders compiled;
3. creates or updates one material instance per row of the file, clearing its values and setting them again, so the
   file stays the single source of every value, then reads every value back. A texture set fills BaseColorTex/NormalTex/ARMTex, TextureScale_m
   (its covers_m) and TextureMean (its linear_mean); target_colour sets BaseTint = target / the texture's linear mean;
   base_colour sets BaseColor.

It never touches the house's levels or the imported materials. Writes work/lookdev-build-<UTC>.json.
"""

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

import unreal

assets_lib = unreal.EditorAssetLibrary
mel = unreal.MaterialEditingLibrary
EVIDENCE = "evidence/lookdev/2026-11-03-s10-texture-downloads.json"
SKY_MATERIAL = "M_LookDev_SkyBackdrop"
ROLES = {  # role: (sRGB, compression, sampler type)
    "BaseColor": (True, unreal.TextureCompressionSettings.TC_DEFAULT, unreal.MaterialSamplerType.SAMPLERTYPE_COLOR),
    "Normal": (False, unreal.TextureCompressionSettings.TC_NORMALMAP, unreal.MaterialSamplerType.SAMPLERTYPE_NORMAL),
    "ARM": (False, unreal.TextureCompressionSettings.TC_MASKS, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),
}
# a plant's leaves: the colour photo undecoded, because it is divided by the transparency map first (build_foliage)
FOLIAGE_ROLES = {**ROLES, "Alpha": (False, unreal.TextureCompressionSettings.TC_MASKS, unreal.MaterialSamplerType.SAMPLERTYPE_MASKS),
                 "BaseColor": (False, unreal.TextureCompressionSettings.TC_DEFAULT, unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)}


def roles_of(texture_set):
    return FOLIAGE_ROLES if "Alpha" in texture_set["files"] else ROLES


def load_module(name):
    path = Path(__file__).with_name(f"{name}.py")
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def sha256(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def approved_files(common, evidence):
    """{file name: sha256} for the checked downloads in one download record: a matching MD5 from Poly Haven (S10), or
    "checked" where the source publishes no checksum (ambientCG, S11: the archive size matched its API)."""
    record = json.loads((common.REPO / evidence).read_text(encoding="utf-8"))
    return {Path(row["file"]).name: row["sha256"] for row in record["files"] if row.get("md5_match") or row.get("checked")}


def import_texture(source, folder, name, force):
    path = f"{folder}/{name}"
    if assets_lib.does_asset_exist(path) and not force:
        return assets_lib.load_asset(path), False
    task = unreal.AssetImportTask()
    task.set_editor_property("filename", str(source))
    task.set_editor_property("destination_path", folder)
    task.set_editor_property("destination_name", name)
    task.set_editor_property("replace_existing", True)
    task.set_editor_property("automated", True)
    task.set_editor_property("save", True)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not assets_lib.does_asset_exist(path):
        raise RuntimeError(f"importing {source} did not create {path}; see the Output Log")
    return assets_lib.load_asset(path), True


def import_textures(common, data, force):
    """Returns ({set: {role: texture}}, report rows)."""
    records, found, rows = {}, {}, []
    for set_name, texture_set in data["textures"].items():
        destination = f"{texture_set.get('unreal_folder', data['folders']['textures'])}/{set_name}"
        for role, relative in texture_set["files"].items():
            # a role may come from a later download of its own (the plants' transparency maps, S15 LOOK-005)
            origin = {**texture_set, **texture_set.get("role_sources", {}).get(role, {})}
            folder = Path(origin.get("source_folder", data["texture_source_folder"])).expanduser()
            evidence = origin.get("evidence", EVIDENCE)
            if evidence not in records:
                records[evidence] = approved_files(common, evidence)
            approved, file_name = records[evidence], Path(relative).name
            source = folder / set_name / relative
            if file_name not in approved:
                raise RuntimeError(f"{file_name} is not in {evidence}: register and check it before use (TOOLING_SECURITY.md)")
            if not source.is_file() or sha256(source) != approved[file_name]:
                raise RuntimeError(f"{source} is missing or differs from the checked download ({evidence})")
            texture, imported = import_texture(source, destination, f"T_{set_name}_{role}", force)
            if role in roles_of(texture_set):
                srgb, compression, _ = roles_of(texture_set)[role]
                flip = role == "Normal" and texture_set.get("normal_format") == "opengl"  # a glTF's normal map: green up
                for prop, value in (("srgb", srgb), ("compression_settings", compression), ("virtual_texture_streaming", False),
                                    ("flip_green_channel", flip)):
                    if texture.get_editor_property(prop) != value:
                        texture.set_editor_property(prop, value)
                assets_lib.save_loaded_asset(texture)
            elif not isinstance(texture, unreal.TextureCube):
                raise RuntimeError(f"{file_name} came in as {texture.get_class().get_name()}, not a cube texture")
            found.setdefault(set_name, {})[role] = texture
            rows.append({"set": set_name, "role": role, "asset": texture.get_path_name(), "class": texture.get_class().get_name(),
                         "imported_now": imported, "source_sha256": approved[file_name]})
    return found, rows


def create(name, folder, asset_class, factory):
    path = f"{folder}/{name}"
    if assets_lib.does_asset_exist(path):
        asset = assets_lib.load_asset(path)
        if not isinstance(asset, asset_class):
            raise RuntimeError(f"{path} exists but is a {asset.get_class().get_name()}")
        return asset
    asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, asset_class, factory)
    if asset is None:
        raise RuntimeError(f"could not create {path}")
    return asset


def build_masters(graph, data, textures):
    defaults = textures[data["default_texture_set"]]
    sources = {role: (defaults[role], ROLES[role][2]) for role in ROLES}
    leaves = textures[data["default_foliage_set"]]
    leaf_sources = {role: (leaves[role], FOLIAGE_ROLES[role][2]) for role in FOLIAGE_ROLES}
    masters, report = {}, {}
    for name, spec in data["masters"].items():
        material = create(name, data["folders"]["masters"], unreal.Material, unreal.MaterialFactoryNew())
        if spec["kind"] == "glass":
            errors = graph.rebuild(material, graph.build_glass, data["parameters"])
        elif spec["kind"] == "foliage":
            errors = graph.rebuild(material, graph.build_foliage, data["parameters"], leaf_sources)
        elif spec["kind"] == "wire":
            errors = graph.rebuild(material, graph.build_wire, data["parameters"])
        else:
            errors = graph.rebuild(material, graph.build_opaque, spec, data["parameters"], sources)
        masters[name] = material
        report[name] = {"asset": material.get_path_name(), "expressions": mel.get_num_material_expressions(material), "errors": errors}
    sky_cube = next(t["HDRI"] for t in textures.values() if "HDRI" in t)
    sky = create(SKY_MATERIAL, data["folders"]["lookdev"], unreal.Material, unreal.MaterialFactoryNew())
    report[SKY_MATERIAL] = {"asset": sky.get_path_name(), "errors": graph.rebuild(sky, graph.build_sky, sky_cube)}
    masters[SKY_MATERIAL] = sky
    for material in masters.values():
        assets_lib.save_loaded_asset(material)
    return masters, report


def instance_values(row, data, textures):
    """(switches, scalars, vectors, textures) for one instance row, derived values included."""
    scalars, vectors, maps = dict(row.get("scalars", {})), dict(row.get("vectors", {})), {}
    texture_set = row.get("texture_set")
    if texture_set:
        spec = data["textures"][texture_set]
        if "Alpha" in spec["files"]:  # a plant's leaves (M_Plant_Foliage): the photos as they are, on the model's own UVs
            return row.get("switches", {}), scalars, vectors, {f"{role}Tex": textures[texture_set][role] for role in FOLIAGE_ROLES}
        maps = {f"{role}Tex": textures[texture_set][role] for role in ROLES if role in textures[texture_set]}
        lacking = [role for role in ROLES if row.get("switches", {}).get(f"Use{role}Tex") and role not in textures[texture_set]]
        if lacking:
            raise RuntimeError(f"{row['name']} switches on {lacking} but its texture set {texture_set} has no such map")
        scalars.setdefault("TextureScale_m", spec["covers_m"])
        if "aspect" in spec:  # a photo that is not square: its V repeat over its U repeat (S13)
            scalars.setdefault("TextureAspect", spec["aspect"])
        vectors["TextureMean"] = spec["linear_mean"]  # TextureContrast scales the photo around it
        if "target_colour" in row:
            vectors["BaseTint"] = [round(t / m, 4) for t, m in zip(row["target_colour"], spec["linear_mean"])]
    if "base_colour" in row:
        vectors["BaseColor"] = row["base_colour"]
    return row.get("switches", {}), scalars, vectors, maps


def read_back(instance, switches, scalars, vectors, maps):
    """Names whose value on the instance differs from what was set."""
    failed = [n for n, v in switches.items() if mel.get_material_instance_static_switch_parameter_value(instance, n) != bool(v)]
    failed += [n for n, v in scalars.items() if abs(mel.get_material_instance_scalar_parameter_value(instance, n) - float(v)) > 1e-4]
    for name, value in vectors.items():
        got = mel.get_material_instance_vector_parameter_value(instance, name)
        if max(abs(a - b) for a, b in zip((got.r, got.g, got.b), value)) > 1e-4:
            failed.append(name)
    for name, texture in maps.items():
        got = mel.get_material_instance_texture_parameter_value(instance, name)
        if not got or got.get_path_name() != texture.get_path_name():
            failed.append(name)
    return failed


def build_instance(row, data, textures, made):
    folder = data["folders"]["lookdev" if row["name"].startswith("MI_LookDev_") else "instances"]
    instance = create(row["name"], folder, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew())
    parent = made.get(row["parent"])
    if parent is None:
        raise RuntimeError(f"{row['name']}: parent {row['parent']} is not built (an instance's parent must come first)")
    mel.set_material_instance_parent(instance, parent)
    mel.clear_all_material_instance_parameters(instance)
    switches, scalars, vectors, maps = instance_values(row, data, textures)
    # The set_* calls return False even when they work (MaterialEditingLibrary.cpp: bResult is never set), so each
    # value is read back after the update instead; a parameter the master lacks reads back as its default.
    for name, value in switches.items():
        mel.set_material_instance_static_switch_parameter_value(instance, name, bool(value))
    for name, value in scalars.items():
        mel.set_material_instance_scalar_parameter_value(instance, name, float(value))
    for name, value in vectors.items():
        mel.set_material_instance_vector_parameter_value(instance, name, unreal.LinearColor(*value, 1.0))
    for name, texture in maps.items():
        mel.set_material_instance_texture_parameter_value(instance, name, texture)
    mel.update_material_instance(instance)
    failed = read_back(instance, switches, scalars, vectors, maps)
    if failed:
        raise RuntimeError(f"{row['name']}: these values did not stick on {row['parent']}: {failed}")
    assets_lib.save_loaded_asset(instance)
    made[row["name"]] = instance
    return {"asset": instance.get_path_name(), "parent": parent.get_path_name(), "blender": row.get("blender"),
            "status": row.get("status", "look-dev helper"), "switches": switches, "scalars": scalars, "vectors": vectors,
            "textures": {k: v.get_path_name() for k, v in maps.items()}}


def main():
    common, graph = load_module("house_unreal"), load_module("lookdev_graph")
    parser = argparse.ArgumentParser(prog="lookdev_build.py")
    parser.add_argument("--materials", default="unreal/lookdev/materials.json")
    parser.add_argument("--reimport-textures", action="store_true")
    args = parser.parse_args(sys.argv[1:])
    data = json.loads(common.repo_path(args.materials, ".json", "unreal").read_text(encoding="utf-8"))
    report = {"run_at_utc": common.now_utc(), "engine_version": unreal.SystemLibrary.get_engine_version(), "materials_file": args.materials}
    textures, report["textures"] = import_textures(common, data, args.reimport_textures)
    made, report["masters"] = build_masters(graph, data, textures)
    broken = {name: row["errors"] for name, row in report["masters"].items() if row["errors"]}
    if not broken:
        report["instances"] = [build_instance(row, data, textures, made) for row in data["instances"] + data["lookdev_instances"]]
    report["status"] = "failed" if broken else "passed"
    output = common.write_report("lookdev-build", "materials", report)
    if broken:
        raise RuntimeError(f"compile errors (no instances were changed): {broken}; report {output}")
    unreal.log(f"lookdev_build: {len(report['masters'])} masters, {len(report['instances'])} instances, "
               f"{len(report['textures'])} textures; report {output}. Shaders finish compiling in the background: "
               "look for red shader errors in the Output Log over the next minute")


main()
