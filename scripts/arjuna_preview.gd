extends Node3D

## Preview of the hero base model. Tap NEXT to cycle through the animations.

const MODEL_PATH := "res://assets/characters/base_human_knight.glb"
const ARMOR_RED := Color(0.55, 0.07, 0.09)

var anim: AnimationPlayer
var anim_names: PackedStringArray = PackedStringArray()
var index := 0
var label: Label
var cam: Camera3D
var model_root: Node3D


func _ready() -> void:
	_build_stage()

	var packed := load(MODEL_PATH) as PackedScene
	var model := packed.instantiate() as Node3D
	add_child(model)
	model_root = model
	anim = _find_player(model)
	_recolor(model)
	if anim != null:
		anim_names = anim.get_animation_list()
		_play(0)

	_fit_model(model)
	_build_bow(model)
	_build_ui()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


func _build_stage() -> void:
	var env := Environment.new()
	env.background_mode = Environment.BG_COLOR
	env.background_color = Color(0.12, 0.1, 0.14)
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color(0.8, 0.75, 0.7)
	env.ambient_light_energy = 0.6
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-45, -30, 0)
	sun.light_energy = 1.8
	sun.shadow_enabled = true
	add_child(sun)

	var ground := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(20, 20)
	ground.mesh = plane
	var gm := StandardMaterial3D.new()
	gm.albedo_color = Color(0.3, 0.27, 0.22)
	gm.roughness = 0.95
	ground.material_override = gm
	add_child(ground)

	cam = Camera3D.new()
	cam.fov = 40.0
	add_child(cam)
	cam.current = true
	cam.position = Vector3(0, 1.3, 4.2)
	cam.look_at(Vector3(0, 0.95, 0))


func _fit_model(model: Node3D) -> void:
	# Scale the model so it is about 1.85 units tall, stand it on the ground, and center it.
	var box := _combined_aabb(model)
	if box.size.y <= 0.001:
		return
	model.scale = Vector3.ONE * (1.85 / box.size.y)
	box = _combined_aabb(model)
	model.position.y -= box.position.y
	box = _combined_aabb(model)
	var c := box.get_center()
	model.position.x -= c.x
	model.position.z -= c.z


func _combined_aabb(node: Node) -> AABB:
	var result := AABB()
	var first := true
	for mi in _meshes(node):
		var box: AABB = (mi as MeshInstance3D).global_transform * (mi as MeshInstance3D).get_aabb()
		if first:
			result = box
			first = false
		else:
			result = result.merge(box)
	return result


func _meshes(node: Node) -> Array:
	var out: Array = []
	if node is MeshInstance3D:
		out.append(node)
	for child in node.get_children():
		out.append_array(_meshes(child))
	return out


func _find_player(node: Node) -> AnimationPlayer:
	if node is AnimationPlayer:
		return node as AnimationPlayer
	for child in node.get_children():
		var found := _find_player(child)
		if found != null:
			return found
	return null


func _recolor(node: Node) -> void:
	if node is MeshInstance3D:
		var mat := StandardMaterial3D.new()
		mat.albedo_color = ARMOR_RED
		mat.roughness = 0.5
		mat.metallic = 0.2
		(node as MeshInstance3D).material_override = mat
	for child in node.get_children():
		_recolor(child)


func _find_skeleton(node: Node) -> Skeleton3D:
	if node is Skeleton3D:
		return node as Skeleton3D
	for child in node.get_children():
		var found := _find_skeleton(child)
		if found != null:
			return found
	return null


func _build_bow(model: Node3D) -> void:
	# Bow held in the right hand: attached to the palm bone when it exists.
	var bow_root := Node3D.new()
	var skel := _find_skeleton(model)
	if skel != null and skel.find_bone("Palm.R") != -1:
		var ba := BoneAttachment3D.new()
		ba.bone_name = "Palm.R"
		skel.add_child(ba)
		ba.add_child(bow_root)
		# The bow inherits the model's fit scale through the skeleton; undo it so the bow is about 1 m.
		bow_root.scale = Vector3.ONE / model.scale.x
	else:
		add_child(bow_root)
		bow_root.position = Vector3(0.55, 1.0, 0.25)

	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.85, 0.66, 0.25)
	gold.metallic = 1.0
	gold.roughness = 0.3
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.25, 0.14, 0.07)
	wood.roughness = 0.7

	# Bow limb (curved-looking as two angled pieces) and the string.
	bow_root.add_child(_bar(Vector3(0.0, 0.42, 0.0), Vector3(0.05, 0.6, 0.05), -0.25, wood))
	bow_root.add_child(_bar(Vector3(0.0, -0.42, 0.0), Vector3(0.05, 0.6, 0.05), 0.25, wood))
	bow_root.add_child(_bar(Vector3(0.0, 0.0, 0.0), Vector3(0.07, 0.12, 0.07), 0.0, gold))
	bow_root.add_child(_bar(Vector3(-0.1, 0.0, 0.0), Vector3(0.01, 1.0, 0.01), 0.0, gold))


func _bar(pos: Vector3, size: Vector3, rot_z: float, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mi.mesh = box
	mi.position = pos
	mi.rotation.z = rot_z
	mi.material_override = mat
	return mi


func _build_ui() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)

	label = Label.new()
	label.position = Vector2(30, 24)
	label.add_theme_font_size_override("font_size", 28)
	layer.add_child(label)

	var next := Button.new()
	next.text = "NEXT ANIMATION"
	next.custom_minimum_size = Vector2(260, 90)
	next.size = Vector2(260, 90)
	next.position = Vector2(1280 - 290, 720 - 120)
	next.add_theme_font_size_override("font_size", 24)
	next.pressed.connect(_next)
	layer.add_child(next)
	_update_label()


func _next() -> void:
	if anim_names.is_empty():
		return
	index = (index + 1) % anim_names.size()
	_play(index)


func _play(i: int) -> void:
	anim.play(anim_names[i])
	_update_label()


func _update_label() -> void:
	var name_text := "no animations"
	if not anim_names.is_empty():
		name_text = anim_names[index]
	label.text = "Arjuna base model (preview)\n" + name_text


func _run_capture() -> void:
	# Render-check mode (used by CI): saves one frame per animation, then quits.
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var box := _combined_aabb(model_root)
	print("CAPTURE model aabb pos=", box.position, " size=", box.size)
	var count := mini(anim_names.size(), 6)
	for i in range(count):
		index = i
		_play(i)
		await get_tree().create_timer(0.8).timeout
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var file := "%s/frame_%02d.png" % [dir, i]
		img.save_png(file)
		print("CAPTURE saved ", file, " anim=", anim_names[i])
	get_tree().quit()
