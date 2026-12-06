"""S16 wall art (D051-D053): the nine framed paintings as staging pieces. Pure Python.

The sizes are copied from evidence/v3/s16-art/art-proposal.json (test_staging_s16.py checks the copy). Each piece is a
frame 3 cm deep in pale oak or thin black metal, a white mat board with a window, and the painting behind it. The two
round plates (1 and 6, D053) get a round window: a circle as wide as the frame's opening, showing the plate to just
inside its rim. scripts/art_textures.py writes each painting's texture to fit its canvas() exactly.

A piece's origin is on the wall at the middle of the frame's lower edge: the frame's back is at local y = 0 (the
wall), its front at -0.03, so staging.json's location_m is the point on the wall face under the frame's centre.
"""
from dataclasses import dataclass

from staging_parts import MAT_BOARD, METAL, OAK, Part, Prism, art_material, rectangle_ring

FRAME_DEPTH = 0.03
MAT_Y = (-0.022, -0.019)        # the 3 mm mat board, 8 mm behind the frame's face
CANVAS_Y = (-0.018, -0.016)     # the painting, 1 mm behind the mat
OVERLAP = 0.005                 # the painting runs this far under the mat on every side
MAT_INTO_FRAME = 0.005          # the mat runs this far into the frame's rebate, so no slit shows
WINDOW_INSET = 0.97             # a round window's radius over the plate's rim radius: just inside the rim (D053)
PLATE_FIT_LIMITS = {"rms_px": 10.0, "axis_ratio": 1.08, "centre_shift_px": 40.0}   # art_textures.py's plate fit
ROUND_SEGMENTS = 96
FINISHES = {"pale oak": OAK, "thin black metal": METAL}


@dataclass(frozen=True)
class Art:
    n: int
    source: str          # the checked download in ~/Tools/quarantine/2026-12-04-s16-wall-art (art-downloads.json)
    finish: str
    outer: tuple         # the frame, across x up (m)
    image: tuple         # the mat's window, across x up (m)
    mat: float
    border: float
    round_window: bool = False
    trim_px: tuple = (0, 0, 0, 0)   # px cut from the photo first: left, top, right, bottom

    @property
    def model(self):
        return self.source.removesuffix(".jpg").replace("-", "_")

    @property
    def material(self):
        return art_material(self.n)

    @property
    def window_diameter(self):
        return min(self.image)


ART = (
    Art(1, "art01-hacienda-esmeralda.jpg", "pale oak", (0.8, 0.788), (0.6, 0.588), 0.08, 0.02, round_window=True),
    Art(2, "art02-dama-a-caballo.jpg", "pale oak", (0.489, 0.61), (0.359, 0.48), 0.05, 0.015),
    Art(3, "art03-escuela-maestro-cordero.jpg", "pale oak", (0.8, 0.56), (0.64, 0.4), 0.06, 0.02),
    Art(4, "art04-l-etudiant.jpg", "thin black metal", (0.7, 0.8), (0.5, 0.6), 0.08, 0.02, trim_px=(40, 12, 40, 30)),
    Art(5, "art05-hacienda-aurora.jpg", "pale oak", (0.96, 0.6), (0.8, 0.44), 0.06, 0.02),
    Art(6, "art06-monte-de-los-cabros.jpg", "pale oak", (0.7, 0.688), (0.52, 0.508), 0.07, 0.02, round_window=True),
    Art(7, "art07-hijas-del-gobernador.jpg", "thin black metal", (0.611, 0.82), (0.451, 0.66), 0.06, 0.02),
    Art(8, "art08-hacienda-la-fortuna.jpg", "thin black metal", (0.86, 0.578), (0.7, 0.418), 0.06, 0.02),
    Art(9, "art09-ceiba-de-ponce.jpg", "thin black metal", (0.78, 0.6), (0.62, 0.44), 0.06, 0.02),
)
BY_MODEL = {art.model: art for art in ART}


def canvas(art):
    """The painting's size (across, up) in metres: its window and the overlap under the mat; square for a plate."""
    if art.round_window:
        side = art.window_diameter + 2 * OVERLAP
        return side, side
    return art.image[0] + 2 * OVERLAP, art.image[1] + 2 * OVERLAP


def plate_rim_radius(art):
    """For a round plate: the radius (m) the photo's fitted rim is drawn at, so the window sits just inside it."""
    return art.window_diameter / 2 / WINDOW_INSET


def frame_parts(art):
    w, h, b = art.outer[0], art.outer[1], art.border
    material, bevel = FINISHES[art.finish], 0.002 if art.finish == "pale oak" else 0.001
    y = (-FRAME_DEPTH, 0.0)
    return (Part("frame bottom", material, (-w / 2, y[0], 0.0), (w / 2, y[1], b), bevel),
            Part("frame top", material, (-w / 2, y[0], h - b), (w / 2, y[1], h), bevel),
            Part("frame left", material, (-w / 2, y[0], b), (-w / 2 + b, y[1], h - b), bevel),
            Part("frame right", material, (w / 2 - b, y[0], b), (w / 2, y[1], h - b), bevel))


def mat_parts(art):
    w, h, b = art.outer[0], art.outer[1], art.border
    x_out, z_low, z_high = w / 2 - b + MAT_INTO_FRAME, b - MAT_INTO_FRAME, h - b + MAT_INTO_FRAME
    zc = h / 2
    if art.round_window:
        outline, hole = rectangle_ring(x_out, (z_high - z_low) / 2, art.window_diameter / 2, ROUND_SEGMENTS, (0.0, zc))
        return (Prism("mat", MAT_BOARD, outline, MAT_Y, axis="y", hole=hole),)
    x_in, z_in_low, z_in_high = art.image[0] / 2, zc - art.image[1] / 2, zc + art.image[1] / 2
    return (Part("mat bottom", MAT_BOARD, (-x_out, MAT_Y[0], z_low), (x_out, MAT_Y[1], z_in_low)),
            Part("mat top", MAT_BOARD, (-x_out, MAT_Y[0], z_in_high), (x_out, MAT_Y[1], z_high)),
            Part("mat left", MAT_BOARD, (-x_out, MAT_Y[0], z_in_low), (-x_in, MAT_Y[1], z_in_high)),
            Part("mat right", MAT_BOARD, (x_in, MAT_Y[0], z_in_low), (x_out, MAT_Y[1], z_in_high)))


def canvas_part(art):
    """The painting: a 2 mm board whose front carries the image (staging_build.py maps it 0-1 over this box)."""
    cw, ch = canvas(art)
    zc = art.outer[1] / 2
    return Part("painting", art.material, (-cw / 2, CANVAS_Y[0], zc - ch / 2), (cw / 2, CANVAS_Y[1], zc + ch / 2))


def framed(art):
    return frame_parts(art) + mat_parts(art) + (canvas_part(art),)


PIECES = {art.model: framed(art) for art in ART}
