"""Material-graph building for the house's look-dev master materials (plan S10). Not run on its own: lookdev_build.py
loads it by path.

Each master is rebuilt from scratch on every run (all its expressions are deleted, see clear(), then recreated), so
the graph always matches this file and unreal/lookdev/materials.json. Instances keep their own values:
lookdev_build.py sets them after the masters compile.

The project has Substrate on (r.Substrate=True, UNREAL_PROJECT.md). These masters use the classic inputs (Base Color,
Roughness, Normal...): UE 5.8 converts them to a Substrate slab when it compiles the shader ("hidden material asset
conversion", RenderUtils.cpp IsHiddenMaterialAssetConversionEnabled, true in 5.8.4), so no Substrate nodes are needed.

Only stock expressions are used. Python cannot give a Custom (HLSL) node its inputs: FCustomInput is not exposed to
scripting (PyGenUtil.cpp ShouldExportStruct). World position goes through Truncate LWC first, so the arithmetic
after it is plain float, which is exact near the house.
"""

import unreal

mel = unreal.MaterialEditingLibrary
HASH = (12.9898, 78.233)  # the usual sine hash, for one random value per tile


class Graph:
    """Creates expressions in one material and wires them, raising on any failed connection. An operand is an
    expression, an (expression, output name) pair, or a number (made into a constant)."""

    def __init__(self, material):
        self.material = material
        self.row = 0

    def node(self, cls, **props):
        self.row += 1
        expression = mel.create_material_expression(self.material, cls, -800, self.row * 40)
        if expression is None:
            raise RuntimeError(f"could not create {cls.__name__} in {self.material.get_name()}")
        for name, value in props.items():
            expression.set_editor_property(name, value)
        return expression

    def source(self, operand):
        if isinstance(operand, tuple):
            return operand
        if isinstance(operand, (int, float)):
            return self.node(unreal.MaterialExpressionConstant, r=float(operand)), ""
        return operand, ""

    def link(self, operand, target, target_input=""):
        expression, output = self.source(operand)
        if not mel.connect_material_expressions(expression, output, target, target_input):
            raise RuntimeError(f"{self.material.get_name()}: could not connect {expression.get_name()}.{output or 'out'}"
                               f" -> {target.get_name()}.{target_input or 'in'}")

    def out(self, operand, prop):
        expression, output = self.source(operand)
        if not mel.connect_material_property(expression, output, prop):
            raise RuntimeError(f"{self.material.get_name()}: could not connect {expression.get_name()} to {prop}")

    # parameters and constants
    def scalar(self, name, spec):
        return self.node(unreal.MaterialExpressionScalarParameter, parameter_name=name, default_value=float(spec["default"]),
                         group=spec.get("group", "None"), slider_min=float(spec["range"][0]), slider_max=float(spec["range"][1]))

    def vector(self, name, spec):
        return self.node(unreal.MaterialExpressionVectorParameter, parameter_name=name,
                         default_value=unreal.LinearColor(*spec["default"], 1.0), group=spec.get("group", "None"))

    def vec2(self, x, y):
        return self.node(unreal.MaterialExpressionConstant2Vector, r=float(x), g=float(y))

    def vec3(self, x, y, z):
        return self.node(unreal.MaterialExpressionConstant3Vector, constant=unreal.LinearColor(x, y, z, 0.0))

    def texture(self, name, texture, sampler, uv):
        node = self.node(unreal.MaterialExpressionTextureSampleParameter2D, parameter_name=name, texture=texture,
                         sampler_type=sampler, group="5 Textures")
        self.link(uv, node, "UVs")
        return node

    def switch(self, name, default, when_true, when_false):
        node = self.node(unreal.MaterialExpressionStaticSwitchParameter, parameter_name=name, default_value=default,
                         group="0 Switches")
        self.link(when_true, node, "True")
        self.link(when_false, node, "False")
        return node

    # arithmetic
    def binary(self, cls, a, b):
        node = self.node(cls)
        self.link(a, node, "A")
        self.link(b, node, "B")
        return node

    def add(self, a, b): return self.binary(unreal.MaterialExpressionAdd, a, b)
    def sub(self, a, b): return self.binary(unreal.MaterialExpressionSubtract, a, b)
    def mul(self, a, b): return self.binary(unreal.MaterialExpressionMultiply, a, b)
    def div(self, a, b): return self.binary(unreal.MaterialExpressionDivide, a, b)
    def min(self, a, b): return self.binary(unreal.MaterialExpressionMin, a, b)
    def max(self, a, b): return self.binary(unreal.MaterialExpressionMax, a, b)
    def dot(self, a, b): return self.binary(unreal.MaterialExpressionDotProduct, a, b)
    def append(self, a, b): return self.binary(unreal.MaterialExpressionAppendVector, a, b)

    def unary(self, cls, operand, /, **props):  # positional-only: mask() passes a component flag named "a"
        node = self.node(cls, **props)
        self.link(operand, node)
        return node

    def mask(self, a, channels):
        return self.unary(unreal.MaterialExpressionComponentMask, a, r="R" in channels, g="G" in channels,
                          b="B" in channels, a="A" in channels)

    def lerp(self, a, b, alpha):
        node = self.node(unreal.MaterialExpressionLinearInterpolate)
        self.link(a, node, "A")
        self.link(b, node, "B")
        self.link(alpha, node, "Alpha")
        return node

    def choose(self, a, b, greater_or_equal, less):
        """a >= b ? greater_or_equal : less (an If node). Its pins are matched by their short labels
        (MaterialGraphNode.cpp GetShortenPinName: AGreaterThanB -> "A > B")."""
        node = self.node(unreal.MaterialExpressionIf)
        self.link(a, node, "A")
        self.link(b, node, "B")
        self.link(greater_or_equal, node, "A > B")
        self.link(greater_or_equal, node, "A == B")
        self.link(less, node, "A < B")
        return node

    def smoothstep(self, low, high, value):
        node = self.node(unreal.MaterialExpressionSmoothStep)
        self.link(low, node, "Min")
        self.link(high, node, "Max")
        self.link(value, node, "Value")
        return node


def mapping(g, sc, rotate):
    """UV in metres (UVs times UVToMetres, or a world box projection when WorldAligned is 1), and the texture UV
    (that divided by TextureScale_m across and TextureScale_m x TextureAspect along, turned 90 degrees when rotate is 1).
    Returns (uv_m, texture_uv)."""
    uv_m = g.mul(g.node(unreal.MaterialExpressionTextureCoordinate, coordinate_index=0), sc["UVToMetres"])
    world = g.mul(g.unary(unreal.MaterialExpressionTruncateLWC, g.node(unreal.MaterialExpressionWorldPosition)), 0.01)
    x, y, z = (g.mask(world, c) for c in "RGB")
    minus_y, minus_z = g.mul(y, -1.0), g.mul(z, -1.0)
    top, front, side = g.append(x, minus_y), g.append(x, minus_z), g.append(minus_y, minus_z)
    normal = g.unary(unreal.MaterialExpressionAbs, g.node(unreal.MaterialExpressionVertexNormalWS))
    nx, ny, nz = (g.mask(normal, c) for c in "RGB")
    box = g.choose(nz, g.max(nx, ny), top, g.choose(ny, nx, front, side))
    uv_m = g.lerp(uv_m, box, sc["WorldAligned"])
    photo_m = uv_m
    if rotate is not None:  # turn the metres first, so the photo's own U and V keep their repeats
        turned = g.append(g.mask(uv_m, "G"), g.mul(g.mask(uv_m, "R"), -1.0))
        photo_m = g.choose(rotate, 0.5, turned, uv_m)
    # TextureAspect: the texture's V repeat over its U repeat (1 for a square photo; 0.5 for a 2:1 one, S13)
    texture_uv = g.div(photo_m, g.append(sc["TextureScale_m"], g.mul(sc["TextureScale_m"], sc["TextureAspect"])))
    return uv_m, texture_uv


def tile_grid(g, ts, uv_m):
    """Returns (joint mask: 1 on a grout joint, 0 on a tile, smoothed over about a pixel; a random value per tile)."""
    cm = g.sub(g.mul(uv_m, 100.0), g.append(ts["TileOffsetU_cm"], ts["TileOffsetV_cm"]))
    size = g.append(ts["TileSizeU_cm"], ts["TileSizeV_cm"])
    cells = g.div(cm, size)
    cell = g.unary(unreal.MaterialExpressionFloor, cells)
    inside = g.mul(g.unary(unreal.MaterialExpressionFrac, cells), size)
    to_joint = g.min(inside, g.sub(size, inside))
    half_grout = g.mul(ts["GroutWidth_mm"], 0.05)
    pixel = g.max(g.add(g.unary(unreal.MaterialExpressionAbs, g.unary(unreal.MaterialExpressionDDX, cm)),
                        g.unary(unreal.MaterialExpressionAbs, g.unary(unreal.MaterialExpressionDDY, cm))), 0.0001)
    on_tile = g.smoothstep(g.sub(half_grout, pixel), g.add(half_grout, pixel), to_joint)
    joint = g.unary(unreal.MaterialExpressionOneMinus, g.min(g.mask(on_tile, "R"), g.mask(on_tile, "G")))
    random = g.unary(unreal.MaterialExpressionFrac,
                     g.mul(g.unary(unreal.MaterialExpressionSine, g.dot(cell, g.vec2(*HASH))), 43758.5453))
    return joint, random


def build_opaque(material, flags, params, textures):
    """M_Arch_Opaque, _Wood, _Metal and _Ceramic. flags: tile_grid, metallic, grain. textures: {role: (texture, sampler)}."""
    g = Graph(material)
    sc = {name: g.scalar(name, spec) for name, spec in params["opaque"]["scalars"].items()}
    vec = {name: g.vector(name, spec) for name, spec in params["opaque"]["vectors"].items()}
    switches = params["opaque"]["switches"]
    rotate = g.scalar("GrainRotate90", params["grain"]["scalars"]["GrainRotate90"]) if flags["grain"] else None
    uv_m, texture_uv = mapping(g, sc, rotate)

    # Base colour: the photo texture, its figure scaled around its average (TextureContrast), times its tint; or a flat
    # colour; then tiles; then the macro variation. The average stays put, so BaseTint = target / average still holds.
    photo = g.texture("BaseColorTex", *textures["BaseColor"], texture_uv)
    mean = vec["TextureMean"]
    figure = g.max(g.add(mean, g.mul(g.sub((photo, "RGB"), mean), sc["TextureContrast"])), 0.0)
    colour = g.switch("UseBaseColorTex", switches["UseBaseColorTex"], g.mul(figure, vec["BaseTint"]), vec["BaseColor"])
    joint = None
    if flags["tile_grid"]:
        grid = params["tile_grid"]
        ts = {name: g.scalar(name, spec) for name, spec in grid["scalars"].items()}
        joint, random = tile_grid(g, ts, uv_m)
        spread = g.add(1.0, g.mul(g.sub(random, 0.5), g.mul(ts["TileTintVariation"], 2.0)))
        tiled = g.lerp(g.mul(colour, spread), g.vector("GroutColor", grid["vectors"]["GroutColor"]), joint)
        colour = g.switch("TileGrid", grid["switches"]["TileGrid"], tiled, colour)
    world_m = g.mul(g.unary(unreal.MaterialExpressionTruncateLWC, g.node(unreal.MaterialExpressionWorldPosition)), 0.01)
    noise = g.node(unreal.MaterialExpressionNoise, noise_function=unreal.NoiseFunction.NOISEFUNCTION_GRADIENT_TEX, scale=1.0,
                   levels=2, output_min=-1.0, output_max=1.0, turbulence=False)
    g.link(g.div(world_m, sc["MacroScale_m"]), noise)  # input 0, Position (its label changes with the origin type)
    varied = g.mul(colour, g.add(1.0, g.mul(noise, sc["MacroAmount"])))
    g.out(g.unary(unreal.MaterialExpressionSaturate, varied), unreal.MaterialProperty.MP_BASE_COLOR)

    # Roughness and AO from the ARM texture (R = AO, G = roughness), varied around the instance's average; or flat.
    arm = g.texture("ARMTex", *textures["ARM"], texture_uv)
    remapped = g.unary(unreal.MaterialExpressionSaturate,
                       g.add(sc["Roughness"], g.mul(g.sub((arm, "G"), sc["ARMRoughnessMean"]), sc["RoughnessContrast"])))
    roughness = g.switch("UseARMTex", switches["UseARMTex"], remapped, sc["Roughness"])
    if joint is not None:
        roughness = g.switch("TileGrid", grid["switches"]["TileGrid"], g.lerp(roughness, ts["GroutRoughness"], joint), roughness)
    g.out(roughness, unreal.MaterialProperty.MP_ROUGHNESS)
    ao = g.lerp(1.0, (arm, "R"), sc["AOStrength"])
    g.out(g.switch("UseARMTex", switches["UseARMTex"], ao, 1.0), unreal.MaterialProperty.MP_AMBIENT_OCCLUSION)

    # Normal: the DirectX normal map, turned with the grain and scaled; flat without it. A 90 degree UV turn turns the
    # tangent-space normal with it: the texture's X lies along the mesh's V, its Y along -U.
    normal = g.texture("NormalTex", *textures["Normal"], texture_uv)
    n = (normal, "RGB")
    if rotate is not None:
        turned = g.append(g.append(g.mul((normal, "G"), -1.0), (normal, "R")), (normal, "B"))
        n = g.choose(rotate, 0.5, turned, n)
    scaled = g.unary(unreal.MaterialExpressionNormalize, g.append(g.mul(g.mask(n, "RG"), sc["NormalStrength"]), g.mask(n, "B")))
    g.out(g.switch("UseNormalTex", switches["UseNormalTex"], scaled, g.vec3(0.0, 0.0, 1.0)), unreal.MaterialProperty.MP_NORMAL)

    g.out(sc["Specular"], unreal.MaterialProperty.MP_SPECULAR)
    if flags["metallic"]:
        g.out(g.scalar("Metallic", params["metallic"]["scalars"]["Metallic"]), unreal.MaterialProperty.MP_METALLIC)


def build_glass(material, params):
    """M_Arch_Glass: translucent, lit per pixel ("Surface ForwardShading") so it shows highlights and reflections."""
    material.set_editor_property("blend_mode", unreal.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("translucency_lighting_mode", unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
    material.set_editor_property("two_sided", True)
    g = Graph(material)
    glass = params["glass"]
    sc = {name: g.scalar(name, spec) for name, spec in glass["scalars"].items()}
    g.out(g.vector("Tint", glass["vectors"]["Tint"]), unreal.MaterialProperty.MP_BASE_COLOR)
    g.out(sc["Opacity"], unreal.MaterialProperty.MP_OPACITY)
    g.out(sc["Roughness"], unreal.MaterialProperty.MP_ROUGHNESS)
    g.out(sc["Specular"], unreal.MaterialProperty.MP_SPECULAR)


def build_sky(material, cube):
    """M_LookDev_SkyBackdrop: the HDRI on a sphere around L_LookDev, unlit and two-sided."""
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property("two_sided", True)
    g = Graph(material)
    direction = g.mul(g.node(unreal.MaterialExpressionCameraVectorWS), -1.0)
    sample = g.node(unreal.MaterialExpressionTextureSampleParameterCube, parameter_name="SkyCube", texture=cube,
                    sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR)
    g.link(direction, sample, "UVs")
    brightness = g.scalar("SkyIntensity", {"default": 1.0, "range": [0.0, 10.0]})
    g.out(g.mul((sample, "RGB"), brightness), unreal.MaterialProperty.MP_EMISSIVE_COLOR)


def build_diffuser(material):
    """M_Light_Diffuser (S11 step 5, lighting_place.py): a light fixture's glowing face, unlit, one-sided. Emissive is
    Colour (a colour of luminance 1, lighting_math.temperature_rgb) times Luminance_nits; at Unreal's default lens
    attenuation 1 cd/m2 is 1.0 at EV100 0, so the face matches the light's own luminance."""
    material.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    material.set_editor_property("two_sided", False)
    g = Graph(material)
    colour = g.vector("Colour", {"default": [1.0, 1.0, 1.0]})
    brightness = g.scalar("Luminance_nits", {"default": 1000.0, "range": [0.0, 100000.0]})
    g.out(g.mul(colour, brightness), unreal.MaterialProperty.MP_EMISSIVE_COLOR)  # the first output is RGB, as for Tint


def clear(material):
    """Delete every expression in the material. UE 5.8's delete_all_material_expressions removes expressions from the
    list it is looping over (MaterialEditingLibrary.cpp DeleteAllMaterialExpressions), so one call leaves about half
    of them behind; call it until none are left. Raises if a call removes nothing."""
    before = left = mel.get_num_material_expressions(material)
    passes = 0
    while left:
        mel.delete_all_material_expressions(material)
        passes += 1
        now = mel.get_num_material_expressions(material)
        if now >= left:
            raise RuntimeError(f"{material.get_name()}: {now} expressions left; "
                               "delete_all_material_expressions removed none")
        left = now
    unreal.log(f"lookdev_graph: {material.get_name()}: cleared {before} expressions in {passes} passes")


def rebuild(material, build, *args):
    """Clear the material's graph, build it again, compile, and return the errors found while translating the graph
    (an empty list when clean). Metal shader compile errors arrive later, asynchronously, in the Output Log."""
    clear(material)
    build(material, *args)
    mel.layout_material_expressions(material)
    return list(mel.recompile_material(material))
