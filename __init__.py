bl_info = {
    "name": "Ivy Generator Controller",
    "author": "HyperSpace Academy",
    "version": (1, 1, 0),
    "blender": (4, 0, 0),
    "location": "View3D > Sidebar > Ivy Generator",
    "description": "Control Ivy Generator Geometry Node Modifier from the 3D Viewport",
    "category": "Object",
}

import os
import bpy
import math
import mathutils
from bpy.types import (
    Panel,
    Operator,
    PropertyGroup,
)
from bpy.props import (
    StringProperty,
    BoolProperty,
    FloatProperty,
    IntProperty,
    PointerProperty,
    FloatVectorProperty,
    EnumProperty,
)


TRANSLATIONS = {
    "Resolution": {
        "en": "Resolution",
        "de": "Auflösung",
        "ru": "Разрешение"
    },
    "Radius": {
        "en": "Radius",
        "de": "Radius",
        "ru": "Радиус"
    },
    "Height": {
        "en": "Height",
        "de": "Höhe",
        "ru": "Высота"
    },
    "Loops": {
        "en": "Loops",
        "de": "Schleifen",
        "ru": "Циклы"
    },
    "Random Position": {
        "en": "Random Position",
        "de": "Zufällige Position",
        "ru": "Случайная позиция"
    },
    "Emission Area": {
        "en": "Emission Area",
        "de": "Emissionsfläche",
        "ru": "Зона эмиссии"
    },
    "Ivy Density": {
        "en": "Ivy Density",
        "de": "Efeu-Dichte",
        "ru": "Плотность плюща"
    },
    "Ivy Scale": {
        "en": "Ivy Scale",
        "de": "Ivy-Skalierung",
        "ru": "Масштаб плюща"
    },
    "Ivy Distance Min": {
        "en": "Min Distance",
        "de": "Minimaler Abstand",
        "ru": "Мин. дистанция"
    },
    "Ivy Surface Offset": {
        "en": "Surface Offset",
        "de": "Oberflächenversatz",
        "ru": "Смещение от поверхности"
    },
    "Ivy Random Position": {
        "en": "Ivy Random Position",
        "de": "Zufallsposition Ivy",
        "ru": "Случайная позиция плюща"
    },
    "Collection": {
        "en": "Collection",
        "de": "Kollektion",
        "ru": "Коллекция"
    },
    "Base Collection": {
        "en": "Base Collection",
        "de": "Basis-Kollektion",
        "ru": "Базовая коллекция"
    },
    "🌿 Ivy auf Objekt anwenden": {
        "en": "🌿 Apply Ivy to Object",
        "de": "🌿 Ivy auf Objekt anwenden",
        "ru": "🌿 Применить плющ к объекту"
    },
    "BagaLeaf Material": {
        "en": "BagaLeaf Material",
        "de": "BagaLeaf Material",
        "ru": "Материал BagaLeaf"
    },
    "Object not found": {
        "en": "❌ Object not found",
        "de": "❌ Objekt nicht gefunden",
        "ru": "❌ Объект не найден"
    },
    "BagaLeaf Node not found": {
        "en": "⚠️ BagaLeaf Node not found",
        "de": "⚠️ BagaLeaf-Node nicht gefunden",
        "ru": "⚠️ Узел BagaLeaf не найден"
    },
    "Color": {
        "en": "Color",
        "de": "Farbe",
        "ru": "Цвет"
    },
    "Scale": {
        "en": "Scale",
        "de": "Skalierung",
        "ru": "Масштаб"
    },
    "Roughness": {
        "en": "Roughness",
        "de": "Rauigkeit",
        "ru": "Шероховатость"
    },
    "Transmission": {
        "en": "Transmission",
        "de": "Transparenz",
        "ru": "Прозрачность"
    }
}


# --- Translation Function ---
def T(key, lang):
    return TRANSLATIONS.get(key, {}).get(lang, TRANSLATIONS.get(key, {}).get("en", key))


# ------------------------------------------
# Update Modifier Function
def update_modifier(self, context):
    print("🟢 update_modifier aufgerufen")

    obj = context.object
    if obj is None:
        print("❌ Kein aktives Objekt.")
        return

    mod = obj.modifiers.get("Ivy_Generator")
    if mod is None or mod.type != 'NODES':
        print("⚠️ Kein Geometry Node Modifier mit Namen 'Ivy_Generator' gefunden.")
        return

    print("✅ Modifier 'Ivy_Generator' gefunden.")

    props = context.scene.ivy_tool

    name_to_value = {
        "Resolution": props.resolution,
        "Radius": props.radius,
        "Height": props.height,
        "Loops": props.loops,
        "Random Position": props.random_position,
        "Emission Area": props.emission_area,
        "Ivy Density": props.ivy_density,
        "Ivy Scale": props.ivy_scale,
        "Ivy Distance Min": props.ivy_distance_min,
        "Ivy Surface Offset": props.ivy_surface_offset,
        "Ivy Random Position": props.ivy_random_position,
        "Base Collection": props.base_collection,
        "Instance Collection": props.collection,
    }

    # Sockets holen
    input_sockets = {
        item.name: item.identifier
        for item in mod.node_group.interface.items_tree if item.in_out == 'INPUT'
    }

    print("📦 Erkannte Modifier-Sockets:")
    for name, identifier in input_sockets.items():
        print(f"  🔌 {identifier}: {name}")

    # Debug alle Keys im Modifier
    print("📌 Aktive Modifier-Keys:")
    for key in mod.keys():
        print(f"   🔹 {key} = {mod[key]}")

    # Werte setzen
    for name, value in name_to_value.items():
        if name not in input_sockets:
            print(f"⚠️ Kein passender Socket für '{name}'")
            continue

        identifier = input_sockets[name]

        # Verhindere Setzen von None bei Collections
        if name in ["Collection", "Base Collection"] and value is None:
            print(f"⚠️ {name} ist None – wird nicht gesetzt.")
            continue

        try:
            # Spezielle Behandlung für Vektoren
            if isinstance(value, mathutils.Vector) or (isinstance(value, tuple) and len(value) == 3):
                for i in range(3):
                    mod[identifier][i] = value[i]
                print(f"✅ Setze Vektor {identifier} ('{name}') = {value}")
            else:
                mod[identifier] = value
                print(f"✅ Setze {identifier} ('{name}') = {value}")
        except Exception as e:
            print(f"❌ Fehler bei '{name}' ({identifier}): {e}")

    # Trigger Geometry Evaluation
    obj.data.update_tag()
    bpy.context.view_layer.update()


def update_callback(self, context):
    update_modifier(self, context)


# ------------------------------------------
# Property Group
# ------------------------------------------
class IvyToolProperties(bpy.types.PropertyGroup):
    # Language Settings
    language: EnumProperty(
        name="Language",
        description="Select UI language",
        items=[
            ('en', "🇬🇧 English", ""),
            ('de', "🇩🇪 Deutsch", ""),
            ('ru', "🇷🇺 Русский", "")
        ],
        default='en',
        update=lambda self, context: context.area.tag_redraw() if context.area else None
    )
    
    resolution: bpy.props.IntProperty(
        name="Resolution",
        description="Resolution der Instanzen",
        default=10,
        min=1,
        update=update_callback
    )

    radius: bpy.props.FloatProperty(
        name="Radius",
        description="Ivy Radius",
        default=0.5,
        min=0.0,
        update=update_callback
    )

    height: bpy.props.FloatProperty(
        name="Height",
        description="Höhe der Ivy-Pflanze",
        default=5.0,
        min=0.0,
        update=update_callback
    )

    loops: bpy.props.IntProperty(
        name="Loops",
        description="Anzahl der Loops",
        default=50,
        min=1,
        update=update_callback
    )

    random_position: bpy.props.FloatProperty(
        name="Random Position",
        description="Randomize the height of the Ivy auf der Z-Achse",
        default=1.0,
        min=0.0,
        update=update_callback
    )

    emission_area: bpy.props.FloatProperty(
        name="Emission Area",
        description="Breite jedes Ivy-Zweigs",
        default=0.05,
        min=0.0,
        update=update_callback
    )

    ivy_density: bpy.props.FloatProperty(
        name="Ivy Density",
        description="Dichte der Ivy",
        default=10.0,
        min=0.0,
        update=update_callback
    )

    ivy_scale: bpy.props.FloatProperty(
        name="Ivy Scale",
        description="Skalierung der Ivy",
        default=1.0,
        min=0.0,
        update=update_callback
    )

    ivy_distance_min: bpy.props.FloatProperty(
        name="Ivy Distance Min",
        description="Mindestabstand",
        default=0.3,
        min=0.0,
        update=update_callback
    )

    ivy_surface_offset: bpy.props.FloatProperty(
        name="Ivy Surface Offset",
        description="Abstand zur Oberfläche",
        default=0.0,
        update=update_callback
    )

    ivy_random_position: bpy.props.FloatVectorProperty(
        name="Ivy Random Position",
        default=(0.0, 0.0, 0.0),
        subtype='XYZ',
        size=3,
        update=update_callback
    )

    base_collection: bpy.props.PointerProperty(
        name="Base Collection",
        description="Basis-Collection für die Ivy",
        type=bpy.types.Collection,  # ✅ korrekt, da der Modifier-Socket auch eine Collection erwartet
        update=update_callback
    )

    collection: bpy.props.PointerProperty(
        name="Instance Collection",
        description="Instanzierte Collection für die Ivy",
        type=bpy.types.Collection,
        update=update_callback
    )


class LoadAndApplyIvyOperator(bpy.types.Operator):
    bl_idname = "object.load_and_apply_ivy"
    bl_label = "🌿 Ivy auf Objekt anwenden"

    def execute(self, context):
        if not context.active_object:
            self.report({'WARNING'}, "Kein Objekt ausgewählt.")
            return {'CANCELLED'}

        source_obj = context.active_object
        blend_path = os.path.join(os.path.dirname(__file__), "assets.blend")

        # Sammlung: IVY_Base_Collection
        col2 = bpy.data.collections.get("IVY_Base_Collection")
        if not col2:
            col2 = bpy.data.collections.new("IVY_Base_Collection")
            context.scene.collection.children.link(col2)

        # Sammlung: Neue eindeutige IVY_Instance_Collection erzeugen
        base_name = "IVY_Instance_Collection"
        suffix = 1
        while bpy.data.collections.get(f"{base_name}.{str(suffix).zfill(3)}"):
            suffix += 1
        col3_name = f"{base_name}.{str(suffix).zfill(3)}"
        col3 = bpy.data.collections.new(col3_name)
        context.scene.collection.children.link(col3)

        # 📦 Namen der Objekte, die aus assets.blend geladen werden sollen
        objects_to_load = ["Ivy_Instance_1", "Ivy_Instance_2"]

        # 📦 Objekte aus assets.blend laden UND kopieren
        with bpy.data.libraries.load(blend_path, link=False) as (data_from, data_to):
            data_to.objects = [name for name in objects_to_load if name in data_from.objects]

        # Kopiere Objekte und deren Daten + Materialien
        for obj in data_to.objects:
            if obj is None:
                continue

            obj_copy = obj.copy()
            if obj_copy.data:
                obj_copy.data = obj_copy.data.copy()

            # Dupliziere Materialien für unabhängige Steuerung im UI
            for i, slot in enumerate(obj_copy.material_slots):
                mat = slot.material
                if mat:
                    new_mat = mat.copy()

                    # 🧼 Repariere den Shader NodeGroup, falls sie fehlt oder leer ist
                    for node in new_mat.node_tree.nodes:
                        if node.type == "GROUP" and node.node_tree is None:
                            # Prüfe, ob eine NodeGroup mit Namen "BagaLeaf" existiert
                            node_group = bpy.data.node_groups.get("BagaLeaf")
                            if node_group:
                                node.node_tree = node_group
                                print(f"🔗 Repariere NodeGroup-Verbindung in {new_mat.name}")
                            else:
                                print("❌ 'BagaLeaf' NodeGroup nicht gefunden!")

                    # Weise dem Slot das Material zu
                    obj_copy.material_slots[i].material = new_mat

            # Entferne aus anderen Collections und füge in neue ein
            for c in obj_copy.users_collection:
                c.objects.unlink(obj_copy)
            col3.objects.link(obj_copy)

        node_group = bpy.data.node_groups.get("Ivy_Generator")
        if not node_group:
            node_group = create_ivy_generator_tree("Ivy_Generator")

        if not all([col2, col3, node_group]):
            self.report({'ERROR'}, "❌ Fehlende Assets in assets.blend.")
            return {'CANCELLED'}

        # 👉 Füge Collections zur Szene hinzu (nur wenn nicht bereits vorhanden)
        for col in (col2, col3):
            if col.name not in context.scene.collection.children:
                context.scene.collection.children.link(col)

        # 👉 Ursprüngliches Objekt in Base-Collection verschieben
        if col2 and source_obj.name not in col2.objects:
            # Entferne aus allen bisherigen Collections
            for c in source_obj.users_collection:
                c.objects.unlink(source_obj)
            col2.objects.link(source_obj)
            print(f"📦 Original object '{source_obj.name}' moved to 'IVY_Base_Collection'")

        # 👉 Kopiere das Objekt
        new_obj = source_obj.copy()
        new_obj.data = source_obj.data.copy()
        context.collection.objects.link(new_obj)

        # 👉 Umbenennen
        new_obj.name = "Ivy Controller"
        print("✏️ New object renamed to 'Ivy Controller'")

        # 👉 Mache das neue Objekt aktiv und ausgewählt
        bpy.ops.object.select_all(action='DESELECT')
        new_obj.select_set(True)
        context.view_layer.objects.active = new_obj

        # 👉 Modifier erstellen und Geometry Node Group setzen
        mod = new_obj.modifiers.new(name="Ivy_Generator", type='NODES')
        mod.node_group = node_group


        # 👉 Setze Input-Werte
        try:
            # Numerische Inputs
            mod["Input_2"] = 10  # Resolution
            mod["Input_3"] = 2.0   # Radius
            mod["Input_5"] = 10.0  # Height
            mod["Input_6"] = 10    # Loops
            mod["Input_7"] = 1.0   # Random Position
            mod["Input_14"] = 0.05 # Emission Area
            mod["Input_10"] = 100.0  # Ivy Density
            mod["Input_8"] = 1.0     # Ivy Scale
            mod["Input_13"] = 0.3    # Ivy Distance Min
            mod["Input_11"] = 1    # Ivy Surface Offset
            mod["Input_12"] = [0.0, 0.0, 0.0]  # Ivy Random Position (Vector)

            # 👉 Diese beiden sind wichtig:
            mod["Input_9"] = col3  # Collection (für Instanzen)
            mod["Socket_0"] = col2  # Base Object (ist auch Collection in deinem Node-Setup)

            self.report({'INFO'}, "✅ Ivy wurde erfolgreich angewendet.")
        except Exception as e:
            self.report({'WARNING'}, f"⚠️ Fehler beim Setzen der Werte: {e}")

                # 👉 UI-Properties setzen, damit update_modifier sofort synchronisiert
        props = context.scene.ivy_tool
        props.collection = col3
        props.base_collection = col2

        # 👉 Sofort aktualisieren
        update_modifier(props, context)

        return {'FINISHED'}


def create_ivy_generator_tree(name="Ivy_Generator"):
    print("📦 Erstelle neuen Node Tree...")
    tree = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    print(f"✅ NodeTree '{tree.name}' erstellt.")

    # Erst die Sockets erstellen:
    tree.interface.new_socket("Geometry", in_out='INPUT', socket_type='NodeSocketGeometry')
    tree.interface.new_socket("Base Collection", in_out='INPUT', socket_type='NodeSocketCollection')
    tree.interface.new_socket("Instance Collection", in_out='INPUT', socket_type='NodeSocketCollection')
    tree.interface.new_socket("Loops", in_out='INPUT', socket_type='NodeSocketInt')
    tree.interface.new_socket("Radius", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Height", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Resolution", in_out='INPUT', socket_type='NodeSocketInt')
    tree.interface.new_socket("Ivy Scale", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Ivy Density", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Ivy Distance Min", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Ivy Surface Offset", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Ivy Random Position", in_out='INPUT', socket_type='NodeSocketVector')
    tree.interface.new_socket("Random Position", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Emission Area", in_out='INPUT', socket_type='NodeSocketFloat')
    tree.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')

    # Jetzt kannst du die Sockets debuggen:
    print("🔌 Interface Sockets (INPUT):")
    for s in tree.interface.items_tree:
        if s.in_out == 'INPUT':
            print(f"   - {s.name} ({s.socket_type})")

    # Move Geometry to top of inputs
    geometry_index = None
    inputs = [s for s in tree.interface.items_tree if s.in_out == 'INPUT']
    geometry_index = next((i for i, s in enumerate(inputs) if s.name == "Geometry" and s.socket_type == 'NodeSocketGeometry'), None)

    if geometry_index is not None and geometry_index != 0:
        tree.interface.move(inputs[geometry_index], 0)
        print("✅ Geometry Socket erfolgreich an erste Stelle verschoben.")
    else:
        print("⚠️ Geometry Socket bereits an erster Stelle oder nicht gefunden.")

    # === NODES ===
    # ==============================
    # === Nodes PART 1 ===
    nodes = tree.nodes
    links = tree.links

    input_node = nodes.new("NodeGroupInput")
    input_node.location = (-958.6470, 35.4800)

    output_node = nodes.new("NodeGroupOutput")
    output_node.location = (2256.9792, -176.3409)

    # Collection Info (Base Collection)
    collection_info_base = nodes.new("GeometryNodeCollectionInfo")
    collection_info_base.location = (-536.8834, -444.8067)
    collection_info_base.transform_space = 'RELATIVE'
    collection_info_base.inputs["Separate Children"].default_value = False
    collection_info_base.inputs["Reset Children"].default_value = False

    # Collection Info.001
    collection_info_1 = nodes.new("GeometryNodeCollectionInfo")
    collection_info_1.location = (-536.6562, -281.2513)
    collection_info_1.inputs["Separate Children"].default_value = True
    collection_info_1.inputs["Reset Children"].default_value = True

    # Math
    node_math = nodes.new("ShaderNodeMath")
    node_math.location = (-579.2231, 163.5160)
    node_math.operation = 'MULTIPLY'
    node_math.inputs[1].default_value = -0.5
    
    # Math.001
    math_001 = nodes.new("ShaderNodeMath")
    math_001.location = (-244.0202, -138.5208)
    math_001.operation = 'MULTIPLY'
    math_001.inputs[1].default_value = 0.5
    
    # Vector Math (Zielposition)
    vector_math = nodes.new("ShaderNodeVectorMath")
    vector_math.location = (1721.8971, -64.1907)
    vector_math.operation = 'ADD'
    
    # Vector Math.001
    vector_math_1 = nodes.new("ShaderNodeVectorMath")
    vector_math_1.location = (1558.5914, -154.5054)
    vector_math_1.operation = 'MULTIPLY'
        
    # Vector Math.002
    vector_math_2 = nodes.new("ShaderNodeVectorMath")
    vector_math_2.location = (217.9913, 314.0399)
    vector_math_2.operation = 'ADD'
        
    # Vector Math.003
    vector_math_3 = nodes.new("ShaderNodeVectorMath")
    vector_math_3.location = (-402.2491, 164.7858)
    vector_math_3.operation = 'MULTIPLY'
    vector_math_3.inputs[1].default_value = (0.0, 0.0, -1.0)
    
    # Vector Math.004
    vector_math_4 = nodes.new("ShaderNodeVectorMath")
    vector_math_4.location = (1374.8171, -303.7800)
    vector_math_4.operation = 'ADD'
    
    # Vector Math.005
    vector_math_5 = nodes.new("ShaderNodeVectorMath")
    vector_math_5.location = (-390.3405, -604.2578)
    vector_math_5.operation = 'ADD'
    
    # Vector Math.006
    vector_math_6 = nodes.new("ShaderNodeVectorMath")
    vector_math_6.location = (-763.6432, -680.0203)
    vector_math_6.operation = 'MULTIPLY'
    vector_math_6.inputs[1].default_value = (-1.0, -1.0, -1.0)
    
    # Vector Math.007
    vector_math_7 = nodes.new("ShaderNodeVectorMath")
    vector_math_7.location = (88.6886, 99.3456)
    vector_math_7.operation = 'MULTIPLY'
    vector_math_7.inputs[1].default_value = (-1.0, -1.0, -1.0)

    # Transform
    node_transform = nodes.new("GeometryNodeTransform")
    node_transform.name = "Transform"
    node_transform.location = (-250.5046, 380.5648)
    node_transform.inputs["Rotation"].default_value = (0.0, 0.0, 0.0)
    node_transform.inputs["Scale"].default_value = (1.0, 1.0, 1.0)

    # Spiral
    node_spiral = nodes.new("GeometryNodeCurveSpiral")
    node_spiral.location = (-578.2769, 357.2944)
    node_spiral.inputs["Reverse"].default_value = False

    # Instance on Points
    inst_on_points = nodes.new("GeometryNodeInstanceOnPoints")
    inst_on_points.location = (-83.5787, 464.5605)
    inst_on_points.inputs["Pick Instance"].default_value = False
    inst_on_points.inputs["Instance Index"].default_value = 0
    inst_on_points.inputs["Rotation"].default_value = (0.0, 0.0, 0.0)
    inst_on_points.inputs["Scale"].default_value = (1.0, 1.0, 1.0)
    
    # Instance on Points.001
    instance_on_points_1 = nodes.new("GeometryNodeInstanceOnPoints")
    instance_on_points_1.location = (2074.9771, -173.7525)
    instance_on_points_1.inputs["Pick Instance"].default_value = True
    instance_on_points_1.inputs["Instance Index"].default_value = 0

    # Realize Instances.001
    realize_1 = nodes.new("GeometryNodeRealizeInstances")
    realize_1.location = (99.3529, 476.8759)
    realize_1.inputs["Selection"].default_value = True
    realize_1.inputs["Realize All"].default_value = True
    
    # Geometry Nodes: Nur Vorderseite
    # -------------------------------------------------------------------
    # Hole die Normale und die Richtung der Instanzierung
    normal_node = nodes.new("GeometryNodeInputNormal")
    normal_node.location = (540.2581, -337.5611)

    # Dot Product zwischen Normal und Richtung
    dot_product = nodes.new("ShaderNodeVectorMath")
    dot_product.operation = 'DOT_PRODUCT'
    dot_product.location = (707.4994, -336.9761)

    # Float Compare: nur wenn Dot > 0 (also nach vorne)
    compare_node = nodes.new("FunctionNodeCompare")
    compare_node.data_type = 'FLOAT'
    compare_node.operation = 'GREATER_THAN'
    compare_node.location = (871.3446, -314.8029)
    compare_node.inputs[1].default_value = 0.0  # Vergleichswert

    # Verbindung zur Selektion des Instance-on-Points Nodes
    # ACHTUNG: Du musst `instance_on_points_1` danach erzeugen,
    # oder wenn es vorher schon existiert, dann später verbinden:
    # links.new(compare_node.outputs[0], instance_on_points_1.inputs["Selection"])

    # Realize Instances.002
    realize_2 = nodes.new("GeometryNodeRealizeInstances")
    realize_2.location = (-163.7847, -453.6669)
    realize_2.inputs["Selection"].default_value = True
    realize_2.inputs["Realize All"].default_value = True

    # Curve Subdivide.001
    subdivide_1 = nodes.new("GeometryNodeSubdivideCurve")
    subdivide_1.location = (618.8044, 412.5937)
    subdivide_1.inputs["Cuts"].default_value = 2

    # Curve Subdivide.002
    subdivide_2 = nodes.new("GeometryNodeSubdivideCurve")
    subdivide_2.location = (269.8857, 479.3836)
    subdivide_2.inputs["Cuts"].default_value = 2

    # Set Position
    set_pos = nodes.new("GeometryNodeSetPosition")
    set_pos.location = (452.6025, 463.5759)
    set_pos.inputs["Selection"].default_value = True
    set_pos.inputs["Offset"].default_value = (0.0, 0.0, 0.0)

    # Set Position.001
    set_pos_1 = nodes.new("GeometryNodeSetPosition")
    set_pos_1.location = (987.8696, 30.8372)
    set_pos_1.inputs["Selection"].default_value = True
    set_pos_1.inputs["Offset"].default_value = (0.0, 0.0, 0.0)

    # Set Position.002
    set_pos_2 = nodes.new("GeometryNodeSetPosition")
    set_pos_2.location = (1890.4958, -23.3786)
    set_pos_2.inputs["Selection"].default_value = True
    set_pos_2.inputs["Offset"].default_value = (0.0, 0.0, 0.0)

    # Curve to Mesh
    curve_to_mesh = nodes.new("GeometryNodeCurveToMesh")
    curve_to_mesh.location = (797.8877, 328.7038)
    curve_to_mesh.inputs["Fill Caps"].default_value = False

    # Named Attribute
    named_attr = nodes.new("GeometryNodeInputNamedAttribute")
    named_attr.location = (409.3824, -46.6330)
    named_attr.inputs["Name"].default_value = "radius"

    # Switch
    switch = nodes.new("GeometryNodeSwitch")
    switch.location = (579.9925, 10.2009)
    switch.input_type = 'FLOAT'
    switch.inputs["False"].default_value = 1.0

    # Combine XYZ (für Random Position)
    combine_xyz = nodes.new("ShaderNodeCombineXYZ")
    combine_xyz.location = (-577.7034, -0.2243)
    combine_xyz.inputs[0].default_value = 0.0
    combine_xyz.inputs[1].default_value = 0.0

    # Combine XYZ.001 (für Ivy Scale)
    combine_xyz_1 = nodes.new("ShaderNodeCombineXYZ")
    combine_xyz_1.location = (1416.3262, -627.4521)
    
    # Combine XYZ.002 (für Surface Offset)
    combine_xyz_2 = nodes.new("ShaderNodeCombineXYZ")
    combine_xyz_2.location = (-719.0809, -546.3290)

    # Combine XYZ.003
    node_combine_xyz_003 = nodes.new("ShaderNodeCombineXYZ")
    node_combine_xyz_003.location = (-410.9566, 308.4897)
    node_combine_xyz_003.inputs[0].default_value = 0.0
    node_combine_xyz_003.inputs[1].default_value = 0.0

    # Combine XYZ.004
    combine_xyz_4 = nodes.new("ShaderNodeCombineXYZ")
    combine_xyz_4.location = (-77.2769, -67.9771)
    combine_xyz_4.inputs[2].default_value = 0.0  # Z

    # Random Value
    random_val = nodes.new("FunctionNodeRandomValue")
    random_val.location = (-231.8369, 73.2619)
    random_val.data_type = 'FLOAT_VECTOR'
    random_val.inputs[7].default_value = 0  # ID
    random_val.inputs[8].default_value = 0  # Seed

    # Random Value.001
    random_val_1 = nodes.new("FunctionNodeRandomValue")
    random_val_1.location = (1184.3757, -368.0508)
    random_val_1.data_type = 'FLOAT_VECTOR'
    random_val_1.inputs[0].default_value = (0.0, -100.0, 0.0)
    random_val_1.inputs[1].default_value = (0.0, 100.0, 0.0)
    random_val_1.inputs[7].default_value = 0  # ID
    random_val_1.inputs[8].default_value = 1  # Seed
    
    # Random Value.002
    random_val_2 = nodes.new("FunctionNodeRandomValue")
    random_val_2.location = (-585.1819, -777.4930)
    random_val_2.data_type = 'FLOAT_VECTOR'
    random_val_2.inputs[7].default_value = 0  # ID
    random_val_2.inputs[8].default_value = 1  # Seed
    
    # Align Euler to Vector
    align_euler = nodes.new("FunctionNodeAlignEulerToVector")
    align_euler.location = (1568.4617, -320.5865)
    align_euler.inputs["Factor"].default_value = 1.0
    align_euler.axis = 'Z'

    # Distribute Points on Faces
    distribute_node = nodes.new("GeometryNodeDistributePointsOnFaces")
    distribute_node.location = (1163.4249, -26.7724)

    # 💡 Verteilungsart setzen (sehr wichtig!)
    distribute_node.distribute_method = 'POISSON'

    # Inputs setzen – nur wenn sie existieren!
    if "Selection" in distribute_node.inputs:
        distribute_node.inputs["Selection"].default_value = True

    if "Distance Min" in distribute_node.inputs:
        distribute_node.inputs["Distance Min"].default_value = 0.1

    if "Density Max" in distribute_node.inputs:
        distribute_node.inputs["Density Max"].default_value = 10.0

    if "Density" in distribute_node.inputs:
        distribute_node.inputs["Density"].default_value = 3.7

    if "Density Factor" in distribute_node.inputs:
        distribute_node.inputs["Density Factor"].default_value = 1.0

    if "Seed" in distribute_node.inputs:
        distribute_node.inputs["Seed"].default_value = 0

    # Position Node
    position_node = nodes.new("GeometryNodeInputPosition")
    position_node.location = (540.3862, -424.2612)

    # Join Geometry
    join_geo = nodes.new("GeometryNodeJoinGeometry")
    join_geo.location = (-325.3115, -469.6370)

    # Geometry Proximity
    proximity = nodes.new("GeometryNodeProximity")
    proximity.location = (-0.4987, -354.9068)

    # Curve Line
    curve_line = nodes.new("GeometryNodeCurvePrimitiveLine")
    curve_line.location = (250.1096, 4.1726)

    curve_line.inputs["Start"].default_value = (0.0, 0.0, 0.0)
    curve_line.inputs["End"].default_value = (0.0, 0.3, 0.0)

    # === LINKS ===

    # ==============================
    # === Inputs ===
    # ==============================
    links.new(input_node.outputs["Geometry"], inst_on_points.inputs["Points"])
    links.new(input_node.outputs["Resolution"], node_spiral.inputs["Resolution"])
    links.new(input_node.outputs["Radius"], node_spiral.inputs["Start Radius"])
    links.new(input_node.outputs["Radius"], node_spiral.inputs["End Radius"])
    links.new(input_node.outputs["Height"], node_spiral.inputs["Height"])
    links.new(input_node.outputs["Height"], node_math.inputs[0])
    links.new(input_node.outputs["Loops"], node_spiral.inputs["Rotations"])
    links.new(input_node.outputs["Random Position"], combine_xyz.inputs[2])
    links.new(input_node.outputs["Emission Area"], math_001.inputs[0])
    links.new(input_node.outputs["Emission Area"], combine_xyz_4.inputs[0])
    links.new(input_node.outputs["Instance Collection"], collection_info_1.inputs["Collection"])
    links.new(input_node.outputs["Base Collection"], collection_info_base.inputs["Collection"])
    links.new(input_node.outputs["Ivy Scale"], combine_xyz_1.inputs[0])
    links.new(input_node.outputs["Ivy Scale"], combine_xyz_1.inputs[1])
    links.new(input_node.outputs["Ivy Scale"], combine_xyz_1.inputs[2])
    links.new(input_node.outputs["Ivy Distance Min"], distribute_node.inputs[2])
    links.new(input_node.outputs["Ivy Density"],  distribute_node.inputs[3])
    
    # Surface Offset
    links.new(input_node.outputs["Ivy Surface Offset"], combine_xyz_2.inputs[0])
    links.new(input_node.outputs["Ivy Surface Offset"], combine_xyz_2.inputs[1])
    links.new(input_node.outputs["Ivy Surface Offset"], combine_xyz_2.inputs[2])
    # Ivy Random Position
    links.new(input_node.outputs["Ivy Random Position"], random_val_2.inputs[1])
    links.new(input_node.outputs["Ivy Random Position"], vector_math_6.inputs[0])

    # ==============================
    # === Internal Links ===
    # ==============================
    links.new(node_math.outputs["Value"], node_combine_xyz_003.inputs[2])
    links.new(node_combine_xyz_003.outputs["Vector"], node_transform.inputs["Translation"])
    links.new(node_spiral.outputs["Curve"], node_transform.inputs["Geometry"])
    links.new(tree.nodes["Transform"].outputs["Geometry"], inst_on_points.inputs["Instance"])
    links.new(inst_on_points.outputs["Instances"], realize_1.inputs["Geometry"])
    links.new(realize_1.outputs["Geometry"], subdivide_2.inputs["Curve"])
    links.new(subdivide_2.outputs["Curve"], set_pos.inputs["Geometry"])
    links.new(set_pos.outputs["Geometry"], subdivide_1.inputs["Curve"])
    links.new(subdivide_1.outputs["Curve"], curve_to_mesh.inputs["Curve"])
    links.new(switch.outputs["Output"], curve_to_mesh.inputs["Scale"])
    links.new(curve_to_mesh.outputs["Mesh"], set_pos_1.inputs["Geometry"])
    links.new(combine_xyz.outputs["Vector"], vector_math_3.inputs[0])
    links.new(vector_math_3.outputs["Vector"], random_val.inputs[0])
    links.new(combine_xyz.outputs["Vector"], random_val.inputs[1])
    links.new(random_val.outputs["Value"], vector_math_2.inputs[1])
    # Attribute radius → Switch
    links.new(named_attr.outputs["Attribute"], switch.inputs["True"])
    links.new(named_attr.outputs["Exists"], switch.inputs["Switch"])

    # Collection Info → Instance
    links.new(collection_info_1.outputs["Instances"], instance_on_points_1.inputs["Instance"])

    # Ivy Scale (X,Y,Z) → Combine XYZ.001 → Scale
    links.new(combine_xyz_1.outputs["Vector"], instance_on_points_1.inputs["Scale"])
    links.new(vector_math_2.outputs["Vector"], set_pos.inputs["Position"])
    # Align Euler Setup
    links.new(distribute_node.outputs["Normal"], align_euler.inputs["Vector"])
    links.new(random_val_1.outputs["Value"], vector_math_4.inputs[1])
    links.new(distribute_node.outputs["Rotation"], vector_math_4.inputs[0])
    links.new(vector_math_4.outputs["Vector"], align_euler.inputs["Rotation"])
    links.new(align_euler.outputs["Rotation"], instance_on_points_1.inputs["Rotation"])
    links.new(tree.nodes["Set Position.001"].outputs["Geometry"], distribute_node.inputs["Mesh"])
    links.new(tree.nodes["Distribute Points on Faces"].outputs["Points"], set_pos_2.inputs["Geometry"])
    # Set Position.001 → Distribute Points → Instance on Points.001
    links.new(distribute_node.outputs["Points"], instance_on_points_1.inputs["Points"])
    # Normal (Distribute) → Vector Math.001
    links.new(tree.nodes["Distribute Points on Faces"].outputs["Normal"], vector_math_1.inputs[1])
    # Vector Chain
    links.new(combine_xyz_2.outputs["Vector"], vector_math_5.inputs[0])
    links.new(vector_math_5.outputs["Vector"], vector_math_1.inputs[0])
    links.new(vector_math_1.outputs["Vector"], vector_math.inputs[0])
    links.new(position_node.outputs["Position"], vector_math.inputs[1])
    links.new(vector_math.outputs["Vector"], set_pos_2.inputs["Position"])

    # Random beeinflusst Vector Math
    links.new(random_val_2.outputs["Value"], vector_math_5.inputs[1])
    links.new(vector_math_6.outputs["Vector"], random_val_2.inputs[0])

    # Weiterleitung zu Instance on Points.001
    links.new(set_pos_2.outputs["Geometry"], tree.nodes["Instance on Points.001"].inputs["Points"])

    # Collection Info Base
    links.new(collection_info_base.outputs["Instances"], join_geo.inputs["Geometry"])
    links.new(join_geo.outputs["Geometry"], realize_2.inputs["Geometry"])
    links.new(realize_2.outputs["Geometry"], proximity.inputs["Geometry"])

    # Proximity → Set Position.001 und Vector Math.002 (Offset)
    links.new(proximity.outputs["Position"], tree.nodes["Set Position.001"].inputs["Position"])
    links.new(proximity.outputs["Position"], tree.nodes["Vector Math.002"].inputs["Vector"])

    # Math.001 → Combine XYZ.004 → Curve Line
    links.new(math_001.outputs["Value"], combine_xyz_4.inputs[1])
    links.new(combine_xyz_4.outputs["Vector"], vector_math_7.inputs[0])
    links.new(combine_xyz_4.outputs["Vector"], curve_line.inputs["End"])
    links.new(vector_math_7.outputs["Vector"], curve_line.inputs["Start"])

    # Curve Line → Curve to Mesh (Profile Curve)
    links.new(curve_line.outputs["Curve"], tree.nodes["Curve to Mesh"].inputs["Profile Curve"])

    links.new(normal_node.outputs["Normal"], dot_product.inputs[0])
    links.new(position_node.outputs["Position"], dot_product.inputs[1])
    links.new(dot_product.outputs["Value"], compare_node.inputs["A"])
    links.new(compare_node.outputs["Result"], distribute_node.inputs["Selection"])

    # ==============================
    # === Output ===
    # ==============================
    links.new(instance_on_points_1.outputs["Instances"], output_node.inputs["Geometry"])

    print("✅ Teil 5 (FINAL) erstellt.")

    return tree

# ------------------------------------------
# Panel
# ------------------------------------------
class VIEW3D_PT_IvyPanel(Panel):
    bl_label = "Ivy Generator"
    bl_idname = "VIEW3D_PT_ivy_panel"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = 'Ivy Generator'

    def draw(self, context):
        layout = self.layout
        props = context.scene.ivy_tool
        lang = props.language

        # Sprache
        layout.prop(props, "language", text=T("Language", lang))

        layout.prop(props, "resolution", text=T("Resolution", lang))
        layout.prop(props, "radius", text=T("Radius", lang))
        layout.prop(props, "height", text=T("Height", lang))
        layout.prop(props, "loops", text=T("Loops", lang))
        layout.prop(props, "random_position", text=T("Random Position", lang))
        layout.prop(props, "emission_area", text=T("Emission Area", lang))
        layout.prop(props, "ivy_density", text=T("Ivy Density", lang))
        layout.prop(props, "ivy_scale", text=T("Ivy Scale", lang))
        layout.prop(props, "ivy_distance_min", text=T("Ivy Distance Min", lang))
        layout.prop(props, "ivy_surface_offset", text=T("Ivy Surface Offset", lang))
        layout.prop(props, "ivy_random_position", text=T("Ivy Random Position", lang))
        layout.prop(props, "collection", text=T("Collection", lang))
        layout.prop(props, "base_collection", text=T("Base Collection", lang))

        layout.operator("object.load_and_apply_ivy", text=T("🌿 Ivy auf Objekt anwenden", lang))


class BAGALEAF_PT_Controller(bpy.types.Panel):
    bl_label = "BagaLeaf Material"
    bl_idname = "BAGALEAF_PT_controller"
    bl_space_type = 'VIEW_3D'
    bl_region_type = 'UI'
    bl_category = "Ivy Generator"

    def draw(self, context):
        layout = self.layout
        obj = context.active_object

        if not obj:
            layout.label(text="⚠ Kein Objekt ausgewählt", icon="INFO")
            return

        # Prüfe ob es ein Ivy Controller ist
        if "Ivy Controller" not in obj.name:
            layout.label(text="⚠ Bitte einen Ivy Controller auswählen", icon="INFO")
            return

        # Suche Geometry Nodes Modifier
        geo_mod = next((m for m in obj.modifiers if m.type == 'NODES'), None)
        if not geo_mod:
            layout.label(text="❌ Kein Geometry Nodes Modifier gefunden", icon="ERROR")
            return

        # Prüfe ob Input_9 vorhanden ist (Collection Input für Instanzen)
        if "Input_9" not in geo_mod:
            layout.label(text="❌ Kein Instanz-Collection-Input gefunden (Input_9)", icon="ERROR")
            return

        instance_col = geo_mod["Input_9"]

        if not isinstance(instance_col, bpy.types.Collection):
            layout.label(text="❌ Instanz-Collection ist ungültig", icon="ERROR")
            return

        # Iteriere über Objekte in der Instanz-Collection
        for inst_obj in instance_col.objects:
            for slot in inst_obj.material_slots:
                mat = slot.material
                if not mat:
                    continue

                if not mat.use_nodes:
                    continue

                # Suche BagaLeaf Node Group
                group_node = next(
                    (n for n in mat.node_tree.nodes 
                     if n.type == "GROUP" and n.node_tree and "BagaLeaf" in n.node_tree.name),
                    None
                )

                if not group_node:
                    continue

                # UI für Material
                box = layout.box()
                box.label(text=f"{inst_obj.name} - {mat.name}", icon="MATERIAL")

                for input in group_node.inputs:
                    row = box.row()
                    if input.type == 'VALUE':
                        row.prop(input, "default_value", text=input.name)
                    elif input.type == 'RGBA':
                        row.prop(input, "default_value", text=input.name)
                    elif input.type == 'VECTOR':
                        row.prop(input, "default_value", text=input.name)
                    elif input.type == 'BOOLEAN':
                        row.prop(input, "default_value", text=input.name)


# 🔁 Register/Unregister
classes = (
    IvyToolProperties,
    LoadAndApplyIvyOperator,
    VIEW3D_PT_IvyPanel,
    BAGALEAF_PT_Controller
)

def register():
    for cls in classes:
        bpy.utils.register_class(cls)
    bpy.types.Scene.ivy_tool = bpy.props.PointerProperty(type=IvyToolProperties)

    # Keine automatische Operator-Ausführung nötig
    print("✅ Ivy Generator Add-on erfolgreich geladen.")

def unregister():
    del bpy.types.Scene.ivy_tool
    for cls in reversed(classes):
        bpy.utils.unregister_class(cls)

if __name__ == "__main__":
    register()
