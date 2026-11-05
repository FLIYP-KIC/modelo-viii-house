# Additional asset register

No external furniture/texture marketplace packages have been adopted at repository bootstrap. Existing generic objects and materials were generated in Blender; their appearance remains provisional. Original drawing/source rights are described in SOURCES_AND_RIGHTS.md.

For each future external product, texture, HDRI, furniture, plant or audio asset, record:

| Asset / repo path | Original source URL and creator | Version / obtained date | License / allowed users and redistribution | Modifications | Used in |
| --- | --- | --- | --- | --- | --- |
| `/Game/House/Textures/PolyHaven/painted_plaster_wall` (diffuse, DirectX normal, ARM; 2K) | [Poly Haven, Painted Plaster Wall](https://polyhaven.com/a/painted_plaster_wall), by Amal Kumar | Published 2024-01-25; 2K files obtained 2026-11-03 (S10), MD5s in `evidence/lookdev/2026-11-03-s10-texture-downloads.json` | CC0 1.0 ([Poly Haven licence](https://polyhaven.com/license)): any use including commercial, no attribution required, redistribution allowed | Imported into Unreal; tinted to the A-6 white matte paint in `MI_Plaster_WarmWhite` (`proposed`) | Plaster walls and ceilings (S10) |
| `/Game/House/Textures/PolyHaven/concrete_wall_008` (diffuse, DirectX normal, ARM; 2K) | [Poly Haven, Concrete Wall 008](https://polyhaven.com/a/concrete_wall_008), photography Charlotte Baglioni, processing Dario Barresi | Published 2023-01-31; obtained 2026-11-03 (S10) | CC0 1.0, as above | Imported into Unreal | Exposed concrete, slab edges (S10) |
| `/Game/House/Textures/PolyHaven/oak_veneer_01` (diffuse, DirectX normal, ARM; 2K) | [Poly Haven, Oak Veneer 01](https://polyhaven.com/a/oak_veneer_01), by Jenelle van Heerden | Published 2024-03-08; obtained 2026-11-03 (S10) | CC0 1.0, as above | Imported into Unreal; lightened toward pale oak in `MI_Wood_PaleOak` (`proposed`) | Doors, cabinets, vanities (S10) |
| `/Game/House/Textures/PolyHaven/kloofendal_48d_partly_cloudy_puresky` (HDRI, 2K .hdr) | [Poly Haven, Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky), by Greg Zaal (original) and Jarod Guest (sky edits) | Obtained 2026-11-03 (S10) | CC0 1.0, as above | Imported into Unreal as a cube texture | Neutral sky in the look-dev level `L_LookDev` only; it is a South African sky, not the site's (SITE-001) |

Texture files stay out of Git (D013) even though CC0 would allow them: the source downloads are kept in `~/Tools/quarantine/2026-11-03-s10-polyhaven/` and the imported copies travel in the Unreal archives.

Do not assume a free download permits committing source assets to a private repository or forwarding them to another service. If redistribution is restricted, record the source and acquisition steps and keep the restricted asset out of Git; document the resulting missing dependency honestly.
