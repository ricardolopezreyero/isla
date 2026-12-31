# RLR · Isla La Encantada — Ricardo López Reyero
# Dentro de Unreal: arma el lugar que dejó prepara.py, le pone sol, cielo y lámparas de verdad y lo retrata con trazado de rayos completo.
# Se carga una vez (el vigía) y se queda atendiendo: toma cada <vistas>/<foto>/ue/listo.json que aparezca y deja <sale>/<foto>.exr. Apunta todo en ue.log.
import unreal, os, json, glob, math, time, traceback
_RLR = "Ricardo López Reyero"
B = os.environ['ISLA_UE'] + '/'; EAL, ME, V3 = unreal.EditorAssetLibrary, unreal.MaterialEditingLibrary, unreal.Vector
AT = unreal.AssetToolsHelpers.get_asset_tools(); MAPA = '/Game/Foto/Lugar'
def dice(*a):
    with open(B + 'ue.log', 'a') as f: f.write(time.strftime('%H:%M:%S ') + ' '.join(str(x) for x in a) + '\n')
con = lambda v, k=1: V3(v[0] * k, v[2] * k, v[1] * k)                    # de la isla (x, y arriba, z) a Unreal (x, z, y arriba)
def manda(c): unreal.SystemLibrary.execute_console_command(None, c)

# ── Los materiales ──
HLSL_PROY = '''
float3 d = float3(P.x, P.z, P.y) * 0.01; float z = dot(d, Ade.xyz); float2 t = float2(dot(d, Der.xyz) / (z * Tan.x), dot(d, Arr.xyz) / (z * Tan.y)); float2 uv = float2(0.5 + 0.5 * t.x, 0.5 - 0.5 * t.y);
Normal = VN; Rugoso = VA; Metal = 0; Brilla = 0; Ve = 0; float3 col = VC.rgb * VC.rgb;
if (z > 0.01 && all(uv > 0.0005) && all(uv < 0.9995)) {
  uint w, h; TL.GetDimensions(w, h); int2 c = int2(uv * float2(w, h)), m = c; float q = log2(z) + 12.0, e = 1e9;
  for (int j = -1; j < 2; j++) for (int i = -1; i < 2; i++) { int2 p = clamp(c + int2(i, j), 0, int2(w, h) - 1); float a = abs(TL.Load(int3(p, 0)).a - q) + 0.0012 * (abs(i) + abs(j)); if (a < e) { e = a; m = p; } }
  if (e < 0.035) { float4 C = TC.Load(int3(m, 0)), N = TN.Load(int3(m, 0)); col = saturate(C.rgb); Metal = saturate(C.a); Rugoso = clamp(N.a, 0.03, 1.0); Brilla = min(TL.Load(int3(m, 0)).rgb, 60.0); float3 n = float3(N.x, N.z, N.y); if (dot(n, n) > 0.2) Normal = normalize(n); Ve = 1; }
}
Normal *= Lado; return col;'''
HLSL_AGUA = '''
float3 d = float3(P.x, P.z, P.y) * 0.01; float z = dot(d, Ade.xyz); float2 t = float2(dot(d, Der.xyz) / (z * Tan.x), dot(d, Arr.xyz) / (z * Tan.y)); float2 uv = float2(0.5 + 0.5 * t.x, 0.5 - 0.5 * t.y);
Normal = float3(0, 0, 1); Rugoso = 0.06; float3 col = Hondo.rgb; float2 r = (d.xz + Ojo.xz); 
if (z > 0.01 && all(uv > 0.0) && all(uv < 1.0)) { uint w, h; TM.GetDimensions(w, h); int2 c = clamp(int2(uv * float2(w, h)), 0, int2(w, h) - 1); col = min(TM.Load(int3(c, 0)).rgb, 30.0); if (Mar > 0.5) { float3 n = TO.Load(int3(c, 0)).xyz; if (n.y > 0.4 && dot(n, n) < 1.3) Normal = normalize(float3(n.x * 1.25, n.z * 1.25, n.y)); } }
if (Mar < 0.5) { float2 g = 0; [loop] for (int i = 0; i < 6; i++) { float a = i * 2.399 + 0.7, k = 2.1 * pow(1.62, i); float2 s = float2(cos(a), sin(a)); g += s * cos(dot(r, s) * k + i * 1.7 + 0.8 * sin(dot(r, s.yx) * k * 0.45)) * 0.010; } Normal = normalize(float3(g.x, g.y, 1)); Rugoso = 0.03; }
Normal *= Lado; return col;'''
HLSL_CIELO = '''float3 d = normalize(float3(P.x, P.z, P.y)); float u = frac((atan2(d.z, d.x) - Giro) / 6.2831853 + 0.5), v = acos(clamp(d.y, -1, 1)) / 3.14159265; uint w, h; T.GetDimensions(w, h); float2 p = float2(u * w, v * h) - 0.5, f = frac(p); int2 b = int2(floor(p)); float3 c = 0;
for (int j = 0; j < 2; j++) for (int i = 0; i < 2; i++) c += T.Load(int3((b.x + i + w) % w, clamp(b.y + j, 0, int(h) - 1), 0)).rgb * (i ? f.x : 1 - f.x) * (j ? f.y : 1 - f.y); float l = dot(c, float3(.2126, .7152, .0722)); return max(l + (c - l) * Viva, 0) * lerp(Fuerza.rgb, Arriba.rgb, pow(saturate(d.y), 0.5));'''
def nodo(m, cl, x, y, **p):
    e = ME.create_material_expression(m, cl, x, y)
    for k, v in p.items(): e.set_editor_property(k, v)
    return e
def hecho(cl, **p):
    o = cl()
    for k, v in p.items(): o.set_editor_property(k, v)
    return o
def propio(m, codigo, entra, sale, tipo=unreal.CustomMaterialOutputType.CMOT_FLOAT3):
    c = nodo(m, unreal.MaterialExpressionCustom, -400, 0, code=codigo, output_type=tipo)
    c.set_editor_property('inputs', [hecho(unreal.CustomInput, input_name=n) for n in entra]); c.set_editor_property('additional_outputs', [hecho(unreal.CustomOutput, output_name=n, output_type=t) for n, t in sale])
    for i, (n, (cl, p, s)) in enumerate(entra.items()):
        e = nodo(m, cl, -1000, i * 180 - 700, **p)
        if not ME.connect_material_expressions(e, s, c, n): dice('NO CONECTA', m.get_name(), n)
    return c
F1, F3 = unreal.CustomMaterialOutputType.CMOT_FLOAT1, unreal.CustomMaterialOutputType.CMOT_FLOAT3; MP = unreal.MaterialProperty; vec = lambda n, v=(0, 0, 0, 0): (unreal.MaterialExpressionVectorParameter, dict(parameter_name=n, default_value=unreal.LinearColor(*v)), ''); esc = lambda n, v=0.: (unreal.MaterialExpressionScalarParameter, dict(parameter_name=n, default_value=v), '')
def tex(n): return (unreal.MaterialExpressionTextureObjectParameter, dict(parameter_name=n, texture=unreal.load_asset('/Game/Base/negro'), sampler_type=unreal.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR), '')
def material(n, **p):
    r = '/Game/Base/' + n
    if EAL.does_asset_exist(r): EAL.delete_asset(r)
    m = AT.create_asset(n, '/Game/Base', unreal.Material, unreal.MaterialFactoryNew())
    for k, v in dict(two_sided=True, **p).items(): m.set_editor_property(k, v)
    return m
def liga(m, e, s, p):
    if not ME.connect_material_property(e, s, p): dice('NO LIGA', m.get_name(), s, p)
def materiales():
    donde = {'P': (unreal.MaterialExpressionWorldPosition, {}, ''), 'Lado': (unreal.MaterialExpressionTwoSidedSign, {}, ''), 'Der': vec('Der'), 'Arr': vec('Arr'), 'Ade': vec('Ade'), 'Tan': vec('Tan')}; hechos = {}
    for n in ('M_Solido', 'M_Hoja'):
        hoja = n == 'M_Hoja'; m = material(n, tangent_space_normal=False, **(dict(blend_mode=unreal.BlendMode.BLEND_MASKED, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, opacity_mask_clip_value=.5) if hoja else {}))
        c = propio(m, HLSL_PROY, dict(donde, VN=(unreal.MaterialExpressionVertexNormalWS, {}, ''), VC=(unreal.MaterialExpressionVertexColor, {}, ''), VA=(unreal.MaterialExpressionVertexColor, {}, 'A'), TC=tex('TC'), TN=tex('TN'), TL=tex('TL')), [('Normal', F3), ('Rugoso', F1), ('Metal', F1), ('Brilla', F3), ('Ve', F1)])
        for s, p in (('return', MP.MP_BASE_COLOR), ('Normal', MP.MP_NORMAL), ('Rugoso', MP.MP_ROUGHNESS), ('Metal', MP.MP_METALLIC), ('Brilla', MP.MP_EMISSIVE_COLOR)): liga(m, c, s, p)
        if hoja:
            u = nodo(m, unreal.MaterialExpressionTextureCoordinate, -1000, 1400); ts = []
            a = propio(m, 'if (UV.x < -5 || Entera > 0.5) return 1; return UV.y > 1.0 && Dos > 0.5 ? T2.SampleLevel(T2Sampler, float2(UV.x, UV.y - 1.0), 0).r : T1.SampleLevel(T1Sampler, UV, 0).r;', {'UV': (unreal.MaterialExpressionTextureCoordinate, {}, ''), 'T1': tex('T1'), 'T2': tex('T2'), 'Dos': esc('Dos'), 'Entera': esc('Entera')}, [], F1); liga(m, a, '', MP.MP_OPACITY_MASK)
            s = propio(m, 'return saturate(C * float3(1.05, 1.15, 0.55)) * Pasa;', {'C': (unreal.MaterialExpressionConstant3Vector, {}, ''), 'Pasa': esc('Pasa', .9)}, []); ME.connect_material_expressions(c, 'return', s, 'C'); liga(m, s, '', MP.MP_SUBSURFACE_COLOR)
        hechos[n] = m
    m = material('M_Agua', tangent_space_normal=False); c = propio(m, HLSL_AGUA, dict(donde, Ojo=vec('Ojo'), Hondo=vec('Hondo', (.01, .07, .1, 0)), Mar=esc('Mar', 1.), TM=tex('TM'), TO=tex('TO')), [('Normal', F3), ('Rugoso', F1)])
    for s, p in (('return', MP.MP_EMISSIVE_COLOR), ('Normal', MP.MP_NORMAL), ('Rugoso', MP.MP_ROUGHNESS)): liga(m, c, s, p)
    k = nodo(m, unreal.MaterialExpressionConstant3Vector, -400, 500); liga(m, k, '', MP.MP_BASE_COLOR); k = nodo(m, unreal.MaterialExpressionConstant, -400, 600, r=.255); liga(m, k, '', MP.MP_SPECULAR); hechos['M_Agua'] = m
    for n, op, rug, esp, pasa in (('M_Vidrio', .0, .02, .5, (.94, .965, .96)), ('M_Velo', .42, .9, .2, (.95, .94, .92))):
        m = material(n, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_THIN_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        for v, p in ((op, MP.MP_OPACITY), (rug, MP.MP_ROUGHNESS), (esp, MP.MP_SPECULAR)): liga(m, nodo(m, unreal.MaterialExpressionConstant, -400, int(v * 1000), r=v), '', p)
        liga(m, nodo(m, unreal.MaterialExpressionConstant3Vector, -400, -300, constant=unreal.LinearColor(.9, .89, .86) if op else unreal.LinearColor(0, 0, 0)), '', MP.MP_BASE_COLOR)
        t = nodo(m, unreal.MaterialExpressionThinTranslucentMaterialOutput, 0, 400); q = nodo(m, unreal.MaterialExpressionConstant3Vector, -300, 400, constant=unreal.LinearColor(*pasa)); [None if ME.connect_material_expressions(q, '', t, e) else dice('VIDRIO', e) for e in ('TransmittanceColor',)]; dice(n, [str(x) for x in ME.get_material_expression_input_names(t)]); hechos[n] = m
    m = material('M_Cielo', shading_model=unreal.MaterialShadingModel.MSM_UNLIT); c = propio(m, HLSL_CIELO, {'P': (unreal.MaterialExpressionWorldPosition, {}, ''), 'T': tex('T'), 'Giro': esc('Giro'), 'Fuerza': vec('Fuerza', (1, 1, 1, 1)), 'Arriba': vec('Arriba', (1, 1, 1, 1)), 'Viva': esc('Viva', 1.)}, []); liga(m, c, '', MP.MP_EMISSIVE_COLOR); hechos['M_Cielo'] = m
    for m in hechos.values(): ME.recompile_material(m); EAL.save_loaded_asset(m)

# ── Traer cosas ──
def trae(archivos, a):
    ts = []
    for f in archivos: t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=f, destination_path=a, automated=True, save=False, replace_existing=True).items()]; ts.append(t)
    AT.import_asset_tasks(ts)
def imagen(r, **p):
    t = unreal.load_asset(r)
    if not t: dice('FALTA', r); return None
    for k, v in dict(srgb=False, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, never_stream=True, power_of_two_mode=unreal.TexturePowerOfTwoSetting.NONE, **p).items(): t.set_editor_property(k, v)
    return t
TUBO = []
def tubo():
    ip = unreal.InterchangeGenericAssetsPipeline(); q = ip.get_editor_property('common_meshes_properties')
    for o, k, v in ((q, 'recompute_normals', False), (q, 'recompute_tangents', False), (ip.get_editor_property('mesh_pipeline'), 'build_nanite', False), (ip.get_editor_property('mesh_pipeline'), 'collision', False), (ip.get_editor_property('mesh_pipeline'), 'generate_lightmap_u_vs', False), (ip.get_editor_property('material_pipeline'), 'import_materials', False)):
        try: o.set_editor_property(k, v)
        except Exception as e: dice('pipeline', k, str(e)[:120])
    TUBO.append(ip)
def malla(f, a):
    if not TUBO: tubo()
    ip = TUBO[0]; im = unreal.InterchangeManager.get_interchange_manager_scripted(); p = unreal.ImportAssetParameters(); p.is_automated = True; p.replace_existing = True
    try: p.override_pipelines = [unreal.SoftObjectPath(ip.get_path_name())]
    except Exception as e: dice('override', str(e)[:200])
    im.import_asset(a, im.create_source_data(f), p)
    for x in EAL.list_assets(a, recursive=True):
        o = unreal.load_asset(x.split('.')[0])
        if isinstance(o, unreal.StaticMesh): return o
    dice('nada', f.split('/')[-1], EAL.list_assets(a, recursive=True)); trae([f], a); L = [o for o in (unreal.load_asset(x.split('.')[0]) for x in EAL.list_assets(a, recursive=True)) if isinstance(o, unreal.StaticMesh)]; dice('por el camino largo', f.split('/')[-1], len(L)); return L[0] if L else None

# ── El lugar: una sola vez ──
AS = lambda: unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def lugar():
    if not EAL.does_asset_exist('/Game/Base/negro'): trae([B + 'cielos/negro.exr'], '/Game/Base'); imagen('/Game/Base/negro')
    materiales(); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()      # el nivel vacío con que abre se guarda con su nombre: cargar otro desde aquí tumba el editor
    for a in AS().get_all_level_actors(): AS().destroy_actor(a)
    pp = AS().spawn_actor_from_class(unreal.PostProcessVolume, V3()); pp.set_editor_property('unbound', True); s = pp.get_editor_property('settings')
    for k, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_bias=0., auto_exposure_apply_physical_camera_exposure=False, bloom_intensity=0., vignette_intensity=0., motion_blur_amount=0., path_tracing_max_bounces=14, path_tracing_max_path_intensity=60., path_tracing_enable_denoiser=True).items():
        try: s.set_editor_property(k, v); s.set_editor_property('override_' + k, True)
        except Exception as e: dice('pp', k, str(e)[:100])
    pp.set_editor_property('settings', s)
    if not w.get_path_name().startswith(MAPA): dice('nivel', unreal.EditorLoadingAndSavingUtils.save_map(w, MAPA))
def orden(S, d):
    """Todo lo de una foto: mallas, imágenes, sol, cielo, lámparas, cámara."""
    i = S['id'].replace('-', '_'); G = f'/Game/Foto/{i}_{int(time.time()) % 100000}'; f = lambda x: f'{d}/{x}'; trae([f(x) for x in ('color.exr', 'relieve.exr', 'luz.exr', 'mar.exr', 'olas.exr')] + sorted(glob.glob(f('recorte_*.png'))), G)
    H = dict(compression_settings=unreal.TextureCompressionSettings.TC_HDR, filter=unreal.TextureFilter.TF_NEAREST); T = {k: imagen(f'{G}/{n}', **H) for k, n in dict(TC='color', TN='relieve', TL='luz', TM='mar', TO='olas').items()}
    for a in AS().get_all_level_actors():
        if not isinstance(a, unreal.PostProcessVolume): AS().destroy_actor(a)
    cam = [('Der', con(S['der'])), ('Arr', con(S['arr'])), ('Ade', con(S['ade']))]; hechas = []
    def inst(n, padre, **p):
        m = AT.create_asset(n, G, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(m, unreal.load_asset('/Game/Base/' + padre))
        for k in ('der', 'arr', 'ade', 'pos'): ME.set_material_instance_vector_parameter_value(m, {'pos': 'Ojo'}.get(k, k.capitalize()), unreal.LinearColor(*S[k], 0))
        ME.set_material_instance_vector_parameter_value(m, 'Tan', unreal.LinearColor(*S['tan'], 0, 0))
        for k, v in p.items(): (ME.set_material_instance_texture_parameter_value if isinstance(v, unreal.Texture) else ME.set_material_instance_vector_parameter_value if isinstance(v, unreal.LinearColor) else ME.set_material_instance_scalar_parameter_value)(m, k, v)
        ME.update_material_instance(m); return m
    P3 = {k: T[k] for k in ('TC', 'TN', 'TL')}
    for k in S['clases']:
        q = malla(f(k + '.glb'), f'{G}/m_{k}')
        if not q: continue
        if k == 'solido': m = inst('MI_' + k, 'M_Solido', **P3)
        elif k in ('mar', 'agua'): m = inst('MI_' + k, 'M_Agua', TM=T['TM'], TO=T['TO'], Mar=1. if k == 'mar' else 0.)
        elif k == 'pasto': m = inst('MI_' + k, 'M_Hoja', **P3, Entera=1., Pasa=1.)
        elif k == 'vidrio': m = unreal.load_asset('/Game/Base/M_Vidrio')
        elif k == 'velo': m = unreal.load_asset('/Game/Base/M_Velo')
        else: _, a, b = k.split('_'); m = inst('MI_' + k, 'M_Hoja', **P3, T1=imagen(f'{G}/recorte_{a}'), T2=imagen(f'{G}/recorte_{a if b == "x" else b}'), Dos=0. if b == 'x' else 1.)
        o = AS().spawn_actor_from_class(unreal.StaticMeshActor, V3()); c = o.static_mesh_component; c.set_static_mesh(q); c.set_material(0, m); o.set_actor_label(k); c.set_editor_property('cast_shadow', k not in ('mar', 'agua')); b = q.get_bounding_box(); hechas.append((k, [round(x / 100) for x in (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)]))
    dice(S['id'], hechas)
    # sol o luna, en la dirección exacta de la isla
    s = S['sol']; u = AS().spawn_actor_from_class(unreal.DirectionalLight, V3()); u.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(con(s['dir'], -1)), False); c = u.light_component; mx = max(max(s['color']), 1e-6); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(mx); c.set_light_color(unreal.LinearColor(*[x / mx for x in s['color']], 1), True); c.set_editor_property('light_source_angle', .6)
    # cielo fotografiado, del brillo que tiene el de la isla
    h, v = S['hora'], s['verdadero']; alto = v[1]; lum = lambda c: .2126 * c[0] + .7152 * c[1] + .0722 * c[2]; oscuro = lum(S['horizonte']) < .12
    n = S['cielo'] if 'cielo' in S else 'qwantani_night_puresky' if oscuro else 'qwantani_dusk_2_puresky' if alto < 0 else ['qwantani_sunset_puresky', 'belfast_sunset_puresky', 'rosendal_park_sunset_puresky'][sum(map(ord, S['id'])) % 3] if alto < .24 else 'qwantani_late_afternoon_puresky' if alto < .36 else 'qwantani_morning_puresky' if h < 9 else 'kloofendal_48d_partly_cloudy_puresky'
    r = '/Game/Base/' + n
    if EAL.does_asset_exist(r): EAL.delete_asset(r)
    m = AT.create_asset(n, '/Game/Base', unreal.Material, unreal.MaterialFactoryNew())
    for k, v in dict(two_sided=True, **p).items(): m.set_editor_property(k, v)
    return m
def liga(m, e, s, p):
    if not ME.connect_material_property(e, s, p): dice('NO LIGA', m.get_name(), s, p)
def materiales():
    donde = {'P': (unreal.MaterialExpressionWorldPosition, {}, ''), 'Lado': (unreal.MaterialExpressionTwoSidedSign, {}, ''), 'Der': vec('Der'), 'Arr': vec('Arr'), 'Ade': vec('Ade'), 'Tan': vec('Tan')}; hechos = {}
    for n in ('M_Solido', 'M_Hoja'):
        hoja = n == 'M_Hoja'; m = material(n, tangent_space_normal=False, **(dict(blend_mode=unreal.BlendMode.BLEND_MASKED, shading_model=unreal.MaterialShadingModel.MSM_TWO_SIDED_FOLIAGE, opacity_mask_clip_value=.5) if hoja else {}))
        c = propio(m, HLSL_PROY, dict(donde, VN=(unreal.MaterialExpressionVertexNormalWS, {}, ''), VC=(unreal.MaterialExpressionVertexColor, {}, ''), VA=(unreal.MaterialExpressionVertexColor, {}, 'A'), TC=tex('TC'), TN=tex('TN'), TL=tex('TL')), [('Normal', F3), ('Rugoso', F1), ('Metal', F1), ('Brilla', F3), ('Ve', F1)])
        for s, p in (('return', MP.MP_BASE_COLOR), ('Normal', MP.MP_NORMAL), ('Rugoso', MP.MP_ROUGHNESS), ('Metal', MP.MP_METALLIC), ('Brilla', MP.MP_EMISSIVE_COLOR)): liga(m, c, s, p)
        if hoja:
            u = nodo(m, unreal.MaterialExpressionTextureCoordinate, -1000, 1400); ts = []
            a = propio(m, 'if (UV.x < -5 || Entera > 0.5) return 1; return UV.y > 1.0 && Dos > 0.5 ? T2.SampleLevel(T2Sampler, float2(UV.x, UV.y - 1.0), 0).r : T1.SampleLevel(T1Sampler, UV, 0).r;', {'UV': (unreal.MaterialExpressionTextureCoordinate, {}, ''), 'T1': tex('T1'), 'T2': tex('T2'), 'Dos': esc('Dos'), 'Entera': esc('Entera')}, [], F1); liga(m, a, '', MP.MP_OPACITY_MASK)
            s = propio(m, 'return saturate(C * float3(1.05, 1.15, 0.55)) * Pasa;', {'C': (unreal.MaterialExpressionConstant3Vector, {}, ''), 'Pasa': esc('Pasa', .9)}, []); ME.connect_material_expressions(c, 'return', s, 'C'); liga(m, s, '', MP.MP_SUBSURFACE_COLOR)
        hechos[n] = m
    m = material('M_Agua', tangent_space_normal=False); c = propio(m, HLSL_AGUA, dict(donde, Ojo=vec('Ojo'), Hondo=vec('Hondo', (.01, .07, .1, 0)), Mar=esc('Mar', 1.), TM=tex('TM'), TO=tex('TO')), [('Normal', F3), ('Rugoso', F1)])
    for s, p in (('return', MP.MP_EMISSIVE_COLOR), ('Normal', MP.MP_NORMAL), ('Rugoso', MP.MP_ROUGHNESS)): liga(m, c, s, p)
    k = nodo(m, unreal.MaterialExpressionConstant3Vector, -400, 500); liga(m, k, '', MP.MP_BASE_COLOR); k = nodo(m, unreal.MaterialExpressionConstant, -400, 600, r=.255); liga(m, k, '', MP.MP_SPECULAR); hechos['M_Agua'] = m
    for n, op, rug, esp, pasa in (('M_Vidrio', .0, .02, .5, (.94, .965, .96)), ('M_Velo', .42, .9, .2, (.95, .94, .92))):
        m = material(n, blend_mode=unreal.BlendMode.BLEND_TRANSLUCENT, shading_model=unreal.MaterialShadingModel.MSM_THIN_TRANSLUCENT, translucency_lighting_mode=unreal.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING)
        for v, p in ((op, MP.MP_OPACITY), (rug, MP.MP_ROUGHNESS), (esp, MP.MP_SPECULAR)): liga(m, nodo(m, unreal.MaterialExpressionConstant, -400, int(v * 1000), r=v), '', p)
        liga(m, nodo(m, unreal.MaterialExpressionConstant3Vector, -400, -300, constant=unreal.LinearColor(.9, .89, .86) if op else unreal.LinearColor(0, 0, 0)), '', MP.MP_BASE_COLOR)
        t = nodo(m, unreal.MaterialExpressionThinTranslucentMaterialOutput, 0, 400); q = nodo(m, unreal.MaterialExpressionConstant3Vector, -300, 400, constant=unreal.LinearColor(*pasa)); [None if ME.connect_material_expressions(q, '', t, e) else dice('VIDRIO', e) for e in ('TransmittanceColor',)]; dice(n, [str(x) for x in ME.get_material_expression_input_names(t)]); hechos[n] = m
    m = material('M_Cielo', shading_model=unreal.MaterialShadingModel.MSM_UNLIT); c = propio(m, HLSL_CIELO, {'P': (unreal.MaterialExpressionWorldPosition, {}, ''), 'T': tex('T'), 'Giro': esc('Giro'), 'Fuerza': vec('Fuerza', (1, 1, 1, 1)), 'Arriba': vec('Arriba', (1, 1, 1, 1)), 'Viva': esc('Viva', 1.)}, []); liga(m, c, '', MP.MP_EMISSIVE_COLOR); hechos['M_Cielo'] = m
    for m in hechos.values(): ME.recompile_material(m); EAL.save_loaded_asset(m)

# ── Traer cosas ──
def trae(archivos, a):
    ts = []
    for f in archivos: t = unreal.AssetImportTask(); [t.set_editor_property(k, v) for k, v in dict(filename=f, destination_path=a, automated=True, save=False, replace_existing=True).items()]; ts.append(t)
    AT.import_asset_tasks(ts)
def imagen(r, **p):
    t = unreal.load_asset(r)
    if not t: dice('FALTA', r); return None
    for k, v in dict(srgb=False, mip_gen_settings=unreal.TextureMipGenSettings.TMGS_NO_MIPMAPS, never_stream=True, power_of_two_mode=unreal.TexturePowerOfTwoSetting.NONE, **p).items(): t.set_editor_property(k, v)
    return t
TUBO = []
def tubo():
    ip = unreal.InterchangeGenericAssetsPipeline(); q = ip.get_editor_property('common_meshes_properties')
    for o, k, v in ((q, 'recompute_normals', False), (q, 'recompute_tangents', False), (ip.get_editor_property('mesh_pipeline'), 'build_nanite', False), (ip.get_editor_property('mesh_pipeline'), 'collision', False), (ip.get_editor_property('mesh_pipeline'), 'generate_lightmap_u_vs', False), (ip.get_editor_property('material_pipeline'), 'import_materials', False)):
        try: o.set_editor_property(k, v)
        except Exception as e: dice('pipeline', k, str(e)[:120])
    TUBO.append(ip)
def malla(f, a):
    if not TUBO: tubo()
    ip = TUBO[0]; im = unreal.InterchangeManager.get_interchange_manager_scripted(); p = unreal.ImportAssetParameters(); p.is_automated = True; p.replace_existing = True
    try: p.override_pipelines = [unreal.SoftObjectPath(ip.get_path_name())]
    except Exception as e: dice('override', str(e)[:200])
    im.import_asset(a, im.create_source_data(f), p)
    for x in EAL.list_assets(a, recursive=True):
        o = unreal.load_asset(x.split('.')[0])
        if isinstance(o, unreal.StaticMesh): return o
    dice('nada', f.split('/')[-1], EAL.list_assets(a, recursive=True)); trae([f], a); L = [o for o in (unreal.load_asset(x.split('.')[0]) for x in EAL.list_assets(a, recursive=True)) if isinstance(o, unreal.StaticMesh)]; dice('por el camino largo', f.split('/')[-1], len(L)); return L[0] if L else None

# ── El lugar: una sola vez ──
AS = lambda: unreal.get_editor_subsystem(unreal.EditorActorSubsystem)
def lugar():
    if not EAL.does_asset_exist('/Game/Base/negro'): trae([B + 'cielos/negro.exr'], '/Game/Base'); imagen('/Game/Base/negro')
    materiales(); w = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world()      # el nivel vacío con que abre se guarda con su nombre: cargar otro desde aquí tumba el editor
    for a in AS().get_all_level_actors(): AS().destroy_actor(a)
    pp = AS().spawn_actor_from_class(unreal.PostProcessVolume, V3()); pp.set_editor_property('unbound', True); s = pp.get_editor_property('settings')
    for k, v in dict(auto_exposure_method=unreal.AutoExposureMethod.AEM_MANUAL, auto_exposure_bias=0., auto_exposure_apply_physical_camera_exposure=False, bloom_intensity=0., vignette_intensity=0., motion_blur_amount=0., path_tracing_max_bounces=14, path_tracing_max_path_intensity=60., path_tracing_enable_denoiser=True).items():
        try: s.set_editor_property(k, v); s.set_editor_property('override_' + k, True)
        except Exception as e: dice('pp', k, str(e)[:100])
    pp.set_editor_property('settings', s)
    if not w.get_path_name().startswith(MAPA): dice('nivel', unreal.EditorLoadingAndSavingUtils.save_map(w, MAPA))
def orden(S, d):
    """Todo lo de una foto: mallas, imágenes, sol, cielo, lámparas, cámara."""
    i = S['id'].replace('-', '_'); G = f'/Game/Foto/{i}_{int(time.time()) % 100000}'; f = lambda x: f'{d}/{x}'; trae([f(x) for x in ('color.exr', 'relieve.exr', 'luz.exr', 'mar.exr', 'olas.exr')] + sorted(glob.glob(f('recorte_*.png'))), G)
    H = dict(compression_settings=unreal.TextureCompressionSettings.TC_HDR, filter=unreal.TextureFilter.TF_NEAREST); T = {k: imagen(f'{G}/{n}', **H) for k, n in dict(TC='color', TN='relieve', TL='luz', TM='mar', TO='olas').items()}
    for a in AS().get_all_level_actors():
        if not isinstance(a, unreal.PostProcessVolume): AS().destroy_actor(a)
    cam = [('Der', con(S['der'])), ('Arr', con(S['arr'])), ('Ade', con(S['ade']))]; hechas = []
    def inst(n, padre, **p):
        m = AT.create_asset(n, G, unreal.MaterialInstanceConstant, unreal.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(m, unreal.load_asset('/Game/Base/' + padre))
        for k in ('der', 'arr', 'ade', 'pos'): ME.set_material_instance_vector_parameter_value(m, {'pos': 'Ojo'}.get(k, k.capitalize()), unreal.LinearColor(*S[k], 0))
        ME.set_material_instance_vector_parameter_value(m, 'Tan', unreal.LinearColor(*S['tan'], 0, 0))
        for k, v in p.items(): (ME.set_material_instance_texture_parameter_value if isinstance(v, unreal.Texture) else ME.set_material_instance_vector_parameter_value if isinstance(v, unreal.LinearColor) else ME.set_material_instance_scalar_parameter_value)(m, k, v)
        ME.update_material_instance(m); return m
    P3 = {k: T[k] for k in ('TC', 'TN', 'TL')}
    for k in S['clases']:
        q = malla(f(k + '.glb'), f'{G}/m_{k}')
        if not q: continue
        if k == 'solido': m = inst('MI_' + k, 'M_Solido', **P3)
        elif k in ('mar', 'agua'): m = inst('MI_' + k, 'M_Agua', TM=T['TM'], TO=T['TO'], Mar=1. if k == 'mar' else 0.)
        elif k == 'pasto': m = inst('MI_' + k, 'M_Hoja', **P3, Entera=1., Pasa=1.)
        elif k == 'vidrio': m = unreal.load_asset('/Game/Base/M_Vidrio')
        elif k == 'velo': m = unreal.load_asset('/Game/Base/M_Velo')
        else: _, a, b = k.split('_'); m = inst('MI_' + k, 'M_Hoja', **P3, T1=imagen(f'{G}/recorte_{a}'), T2=imagen(f'{G}/recorte_{a if b == "x" else b}'), Dos=0. if b == 'x' else 1.)
        o = AS().spawn_actor_from_class(unreal.StaticMeshActor, V3()); c = o.static_mesh_component; c.set_static_mesh(q); c.set_material(0, m); o.set_actor_label(k); c.set_editor_property('cast_shadow', k not in ('mar', 'agua')); b = q.get_bounding_box(); hechas.append((k, [round(x / 100) for x in (b.min.x, b.min.y, b.min.z, b.max.x, b.max.y, b.max.z)]))
    dice(S['id'], hechas)
    # sol o luna, en la dirección exacta de la isla
    s = S['sol']; u = AS().spawn_actor_from_class(unreal.DirectionalLight, V3()); u.set_actor_rotation(unreal.MathLibrary.make_rot_from_x(con(s['dir'], -1)), False); c = u.light_component; mx = max(max(s['color']), 1e-6); c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_intensity(mx); c.set_light_color(unreal.LinearColor(*[x / mx for x in s['color']], 1), True); c.set_editor_property('light_source_angle', .6)
    # cielo fotografiado, del brillo que tiene el de la isla
    h = S['hora']; n = S['cielo'] if 'cielo' in S else 'qwantani_morning_puresky' if h < 9.5 else 'kloofendal_48d_partly_cloudy_puresky' if h < 17 else 'qwantani_late_afternoon_puresky' if h < 18.5 else ['qwantani_sunset_puresky', 'belfast_sunset_puresky', 'rosendal_park_sunset_puresky'][sum(map(ord, S['id'])) % 3] if h < 19.65 else 'qwantani_dusk_1_puresky' if h < 20.25 else 'qwantani_dusk_2_puresky' if h < 20.75 else 'qwantani_night_puresky'
    r = '/Game/Base/' + n
    if not EAL.does_asset_exist(r): trae([f'{B}cielos/{n}.exr'], '/Game/Base'); imagen(r, compression_settings=unreal.TextureCompressionSettings.TC_HDR, filter=unreal.TextureFilter.TF_NEAREST)
    fi = json.load(open(B + 'cielos/cielos.json'))[n]                       # la fotografía pone las nubes y los matices; el color del horizonte y de arriba es el de la isla a esa hora
    def tinte(quiere, tiene, k=.75): a, b = max(lum(quiere), 1e-5), max(lum(tiene), 1e-6); g = a / b; return unreal.LinearColor(*[g * max(.3, min(3.2, ((q / a) / (t / b)) ** k)) for q, t in zip(quiere, tiene)], 1)
    g = fi['medio']; o = AS().spawn_actor_from_class(unreal.StaticMeshActor, V3()); c = o.static_mesh_component; c.set_static_mesh(unreal.load_asset('/Engine/BasicShapes/Sphere')); c.set_material(0, inst('MI_cielo', 'M_Cielo', T=unreal.load_asset(r), Giro=math.atan2(v[2], v[0]), Fuerza=tinte(S['horizonte'], fi['hor']), Arriba=tinte(S['cenit'], fi['cen']), Viva=1.1)); o.set_actor_scale3d(V3(1.2e5, 1.2e5, 1.2e5)); c.set_editor_property('cast_shadow', False)
    # lámparas: cada una con su cono, su color de foco cálido y la luz que deja en el piso
    nl = 0; dia = max(0., min(1., (alto - .05) / .35)) if not oscuro else 0.        # de día las lámparas de adentro apenas acompañan a la luz de la ventana
    for l in S['focos'][:700]:
        cu = l['t'] == 'cuarto'; p = [a - b for a, b in zip(l['p'], S['pos'])]; a = AS().spawn_actor_from_class(unreal.PointLight if l['t'] == 'fogata' or (cu and l['clase'] in ('fuego', 'lampara')) else unreal.SpotLight, con(p, 100)); c = a.light_component; c.set_mobility(unreal.ComponentMobility.MOVABLE); c.set_editor_property('intensity_units', unreal.LightUnits.CANDELAS)
        c.set_light_color(unreal.LinearColor(1, .44, .15, 1) if l['fuego'] else unreal.LinearColor(1, .60 + .18 * dia, .30 + .28 * dia, 1), True); c.set_attenuation_radius(6000 if cu else 4500); c.set_editor_property('source_radius', 4.)
        if cu: c.set_intensity({'indirecta': 9., 'lampara': 5., 'colgante': 11., 'fuego': 14.}.get(l['clase'], 9.) * l['n'] * (1 - .72 * dia))
        else: c.set_intensity(l['e'] * min(l['alto'], 6) ** 2 / math.pi * 1.35)
        if isinstance(a, unreal.SpotLight): a.set_actor_rotation(unreal.Rotator(0, -90, 0), False); ab = 78. if cu else l['abre']; c.set_editor_property('outer_cone_angle', min(ab, 79.)); c.set_editor_property('inner_cone_angle', min(ab, 79.) * .35)
        nl += 1
    k = AS().spawn_actor_from_class(unreal.CameraActor, V3()); k.set_actor_rotation(unreal.MathLibrary.make_rot_from_xz(con(S['ade']), con(S['arr'])), False); cc = k.camera_component; cc.set_editor_property('field_of_view', math.degrees(2 * math.atan(S['tan'][0]))); cc.set_editor_property('constrain_aspect_ratio', False); cc.set_editor_property('aspect_ratio', S['aspecto'])
    q = f'{G}/Sec'; sec = AT.create_asset('Sec', G, unreal.LevelSequence, unreal.LevelSequenceFactoryNew()); sec.set_display_rate(unreal.FrameRate(24, 1)); sec.set_playback_start(0); sec.set_playback_end(1); b = sec.add_possessable(k); t = sec.add_track(unreal.MovieSceneCameraCutTrack).add_section(); t.set_range(0, 1); t.set_camera_binding_id(sec.get_binding_id(b)); EAL.save_loaded_asset(sec); unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level()
    dice(S['id'], 'cielo', n, round(g, 4), 'sol', [round(x, 2) for x in s['color']], 'lámparas', nl); return q, G
def retrata(S, q, al_fin):
    Q = unreal.get_editor_subsystem(unreal.MoviePipelineQueueSubsystem); C = Q.get_queue(); [C.delete_job(j) for j in list(C.get_jobs())]; j = C.allocate_new_job(unreal.MoviePipelineExecutorJob); j.map = unreal.SoftObjectPath(MAPA); j.sequence = unreal.SoftObjectPath(q); j.job_name = S['id']; c = j.get_configuration()
    pt = c.find_or_add_setting_by_class(unreal.MoviePipelineDeferredPass_PathTracer); c.find_or_add_setting_by_class(unreal.MoviePipelineImageSequenceOutput_EXR); o = c.find_or_add_setting_by_class(unreal.MoviePipelineOutputSetting); o.output_directory = unreal.DirectoryPath(B + 'sale'); o.file_name_format = S['id']; o.output_resolution = unreal.IntPoint(S['W'] // S.get('chica', 1), S['H'] // S.get('chica', 1)); o.override_existing_output = True
    a = c.find_or_add_setting_by_class(unreal.MoviePipelineAntiAliasingSetting); a.spatial_sample_count = S.get('tomas', 512); a.temporal_sample_count = 1; a.override_anti_aliasing = True; a.anti_aliasing_method = unreal.AntiAliasingMethod.AAM_NONE; a.engine_warm_up_count = 2; a.render_warm_up_count = 2
    cs = c.find_or_add_setting_by_class(unreal.MoviePipelineColorSetting); cs.disable_tone_curve = True; j.set_configuration(c)
    ex = unreal.MoviePipelinePIEExecutor(); ex.on_executor_finished_delegate.add_callable_unique(lambda e, ok: al_fin(ok)); ex.on_executor_errored_delegate.add_callable_unique(lambda e, p, fatal, t: dice('MRQ', fatal, t)); Q.render_queue_with_executor_instance(ex); return ex

# ── Atender la fila ──
E = {'va': None, 'listo': False}
def tic(dt):
    try:
        if E['va'] or E.get('para'): return
        if not E['listo']: E['para'] = True; manda('r.PathTracing.Denoiser 1'); lugar(); E['para'] = False; E['listo'] = True; dice('listo para retratar')
        L = sorted(glob.glob(B + 'vistas/*/ue/listo.json'), key=os.path.getmtime)
        if not L: return
        d = os.path.dirname(L[0]); S = json.load(open(L[0])); os.rename(L[0], d + '/va.json'); E['va'] = S['id']; E['t'] = time.time()
        if os.path.exists(d + '/pide.json'): S.update(json.load(open(d + '/pide.json')))
        q, G = orden(S, d); dice(S['id'], 'armada en', round(time.time() - E['t']), 's')
        def fin(ok):
            dice(S['id'], 'TERMINADA' if ok else 'FALLÓ', round(time.time() - E['t']), 's'); open(d + '/hecho', 'w').write(str(ok)); E['ex'] = None; E['va'] = None
            for a in AS().get_all_level_actors():
                if not isinstance(a, unreal.PostProcessVolume): AS().destroy_actor(a)
            E['tira'] = G
        E['ex'] = retrata(S, q, fin)
    except BaseException: dice('ERROR', traceback.format_exc()); E['va'] = None
def tira(dt):
    if E.get('tira') and not E['va']: g = E.pop('tira'); EAL.delete_directory(g); unreal.SystemLibrary.collect_garbage()
if hasattr(unreal, '_fotos'): [unreal.unregister_slate_post_tick_callback(x) for x in unreal._fotos]
unreal._fotos = [unreal.register_slate_post_tick_callback(tira), unreal.register_slate_post_tick_callback(tic)]; print('atendiendo')
