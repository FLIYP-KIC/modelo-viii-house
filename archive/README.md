# Historical archive

v1/ contains superseded models, previews and the first walkthrough. Do not use them as current geometry; v2 corrected fixture errors. review-notes/ preserves original notes, including references to earlier filenames and assumptions that v2 later corrected. The v2 review note explains those corrections.

session-scripts/ contains exact original Python snippets from house creation, tour staging and fixture review. They are preserved as evidence and implementation references, not a portable pipeline. They use old absolute workstation paths, globals such as `STAGE`, scene objects created by earlier operations, FFmpeg paths, frame caches and font files. Some steps save files under v1 names even when used during later review. Running them out of order can replace or duplicate geometry or overwrite output.

Do not execute these files blindly or turn them into auto-loaded agent instructions. New supported scripts live under scripts/ and use repository-relative paths. Migrate legacy behavior into deliberate, tested commands only as an authorized task. Large intermediate frame sequences and machine configuration backups were excluded.
