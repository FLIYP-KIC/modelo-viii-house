# Unreal project location

The project is [ModelVIII/ModelVIII.uproject](ModelVIII/ModelVIII.uproject): UE 5.8.4, Third Person template plus the First Person pack. It was moved here from the repository root in plan S02.

Git holds only the `.uproject` and `Config/` (D013). `Content/` and the generated folders (DerivedDataCache, Intermediate, Saved, Binaries) are ignored. Content is kept in dated iCloud Drive archives made by `scripts/archive_unreal.py`; [archives.json](archives.json) records each archive's hash.

Settings, layout, and the archive and restore steps are in [docs/UNREAL_PROJECT.md](../docs/UNREAL_PROJECT.md).
