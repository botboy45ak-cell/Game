extends Node3D

## Preview of the Bhishma character model (assets/characters/bhishma_v1.glb).
## If the model has animations, NEXT cycles through them. If it has none,
## the model turns slowly so every side can be checked.

const MODEL_PATH := "res://assets/characters/bhishma_v1.glb"

var model: Node3D
var anim: AnimationPlayer
var anim_names: PackedStringArray = PackedStringArray()
var index := 0
var label: Label
var cam: Camera3D


func _ready() -> void:
	_build_stage()

	var packed := load(MODEL_PATH) as PackedScene
	model = packed.instantiate() as Node3D
	add_child(model)
	anim = _find_player(model)
	if anim != null:
		anim_names = anim.get_animation_list()
		_play(0)

	_fit_model(model)
	_build_ui()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()


func _process(delta: float) -> void:
	if anim_names.is_empty() and model != null and not ("--capture" in OS.get_cmdline_user_args()):
		model.rotate_y(delta * 0.6)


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


func _fit_model(m: Node3D) -> void:
	# Scale the model so it is about 1.98 units tall, stand it on the ground, and center it.
	var box := _combined_aabb(m)
	if box.size.y <= 0.001:
		return
	m.scale = Vector3.ONE * (1.98 / box.size.y)
	box = _combined_aabb(m)
	m.position.y -= box.position.y
	box = _combined_aabb(m)
	var c := box.get_center()
	m.position.x -= c.x
	m.position.z -= c.z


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
	var name_text := "static model (no animations yet)"
	if not anim_names.is_empty():
		name_text = anim_names[index]
	label.text = "Bhishma v1 (preview)\n" + name_text


func _run_capture() -> void:
	# Render-check mode (used by CI): saves review frames, then quits.
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var box := _combined_aabb(model)
	print("CAPTURE model aabb pos=", box.position, " size=", box.size)
	if anim_names.is_empty():
		# No animation clips: save three turntable frames instead.
		for i in range(3):
			model.rotation_degrees.y = i * 120.0
			await get_tree().create_timer(0.6).timeout
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var file := "%s/frame_%02d.png" % [dir, i]
			img.save_png(file)
			print("CAPTURE saved ", file, " turn=", i * 120)
		get_tree().quit()
		return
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
