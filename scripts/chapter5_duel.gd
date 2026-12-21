extends Node3D

## Chapter 5, "The Man Who Never Misses": Karna stands in the open and shoots
## back. An arrow flies at Arjuna for 1.1 s and can only be broken in the last
## 0.6 s, when it is close enough to read. Three arrows that reach him end the
## chapter. At sixty seconds Karna's string snaps and he is still for four
## seconds: one clean shot at him in that window wins.
## The timing lives in scripts/world/volley.gd, so it can be checked headless.
## Run with `-- --capture` to save review frames into res://captures.

const Terrain := preload("res://scripts/world/terrain.gd")
const Characters := preload("res://scripts/world/characters.gd")
const DaylightScript := preload("res://scripts/world/daylight.gd")
const VolleyScript := preload("res://scripts/world/volley.gd")
const Bursts := preload("res://scripts/world/bursts.gd")
const Sfx := preload("res://scripts/world/sfx.gd")

const HERO := "res://assets/characters/arjuna_v8.glb"
const RIVAL := "res://assets/characters/base_human_knight.glb"
const EYE := Vector3(0.55, 1.62, 1.9)
const KARNA_SPOT := Vector3(0.0, 0.0, -10.0)
const KARNA_CHEST := Vector3(0.0, 1.45, -9.6)
const PLAYER_CHEST := Vector3(0.0, 1.45, 1.9)
const ARROW_FLIGHT := 0.22        # the player's own arrow, from bow to target
const BREAK_RADIUS := 0.9         # how close the aim has to be to an arrow
const KARNA_RADIUS := 0.8         # how close the aim has to be to Karna

# Two lines of the two armies, watching the duel and staying out of it.
const WATCHERS := [
	Vector3(-6.0, 0.0, -13.5), Vector3(6.0, 0.0, -13.5),
	Vector3(-9.0, 0.0, -17.0), Vector3(9.0, 0.0, -17.0),
	Vector3(-4.5, 0.0, -19.0), Vector3(4.5, 0.0, -19.0),
	Vector3(-11.5, 0.0, -12.0), Vector3(11.5, 0.0, -12.0),
]

var light: Node3D
var karna: Node3D
var cam: Camera3D
var arrow_root: Node3D
var volley

var t := 0.0
var draw := 0.0
var drawing := false
var aim_yaw := 0.0
var aim_pitch := 0.0
var state := "play"
var wounds := 0
var broken := 0

var reticle: Label
var draw_bar: ColorRect
var draw_bar_bg: ColorRect
var readout: Label
var line: Label
var end_card: Label
var wound_marks: Array[Label] = []

var _nodes := {}                  # volley arrow id -> mesh
var _last_shoot := 0.0
var _flash_rect: ColorRect


func _ready() -> void:
	Terrain.build(self)
	light = DaylightScript.new()
	add_child(light)
	light.build()
	light.set_time(0.72)

	Characters.stand(self, HERO, 1.82, Vector3(0.0, 0.0, 1.2), 180.0)
	karna = Characters.stand(self, RIVAL, 1.90, KARNA_SPOT, 0.0)
	_build_watchers()

	volley = VolleyScript.new()
	arrow_root = Node3D.new()
	add_child(arrow_root)
	_build_camera()
	_build_hud()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
		_say("Krishna:  He does not hide. He never has.", 4.0)


func _build_watchers() -> void:
	for spot in WATCHERS:
		Characters.stand(self, RIVAL, 1.86, spot, 0.0)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 50.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.position = EYE
	cam.look_at(KARNA_CHEST, Vector3.UP)
	cam.current = true


func _build_hud() -> void:
	var layer := CanvasLayer.new()
	add_child(layer)

	reticle = Label.new()
	reticle.text = "+"
	reticle.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	reticle.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	reticle.add_theme_font_size_override("font_size", 38)
	reticle.add_theme_color_override("font_color", Color(0.98, 0.95, 0.88, 0.95))
	reticle.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	reticle.add_theme_constant_override("outline_size", 6)
	reticle.set_anchors_preset(Control.PRESET_CENTER)
	reticle.offset_left = -30.0
	reticle.offset_right = 30.0
	reticle.offset_top = -30.0
	reticle.offset_bottom = 30.0
	layer.add_child(reticle)

	draw_bar_bg = ColorRect.new()
	draw_bar_bg.color = Color(0.06, 0.05, 0.04, 0.6)
	draw_bar_bg.anchor_left = 0.5
	draw_bar_bg.anchor_right = 0.5
	draw_bar_bg.anchor_top = 1.0
	draw_bar_bg.anchor_bottom = 1.0
	draw_bar_bg.offset_left = -160.0
	draw_bar_bg.offset_right = 160.0
	draw_bar_bg.offset_top = -96.0
	draw_bar_bg.offset_bottom = -78.0
	layer.add_child(draw_bar_bg)

	draw_bar = ColorRect.new()
	draw_bar.color = Color(0.94, 0.76, 0.40)
	draw_bar.anchor_left = 0.5
	draw_bar.anchor_right = 0.5
	draw_bar.anchor_top = 1.0
	draw_bar.anchor_bottom = 1.0
	draw_bar.offset_left = -160.0
	draw_bar.offset_right = -160.0
	draw_bar.offset_top = -96.0
	draw_bar.offset_bottom = -78.0
	layer.add_child(draw_bar)

	readout = Label.new()
	readout.add_theme_font_size_override("font_size", 26)
	readout.add_theme_color_override("font_color", Color(0.95, 0.91, 0.82))
	readout.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	readout.add_theme_constant_override("outline_size", 6)
	readout.anchor_left = 0.0
	readout.anchor_top = 0.0
	readout.offset_left = 40.0
	readout.offset_top = 22.0
	readout.offset_right = 760.0
	readout.offset_bottom = 60.0
	layer.add_child(readout)

	# Three wound marks, so a miss can be seen going out.
	for i in range(3):
		var mark := Label.new()
		mark.text = "\u25CF"
		mark.add_theme_font_size_override("font_size", 30)
		mark.add_theme_color_override("font_color", Color(0.86, 0.32, 0.24))
		mark.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
		mark.add_theme_constant_override("outline_size", 6)
		mark.anchor_left = 0.0
		mark.anchor_top = 0.0
		mark.offset_left = 40.0 + 34.0 * float(i)
		mark.offset_top = 62.0
		mark.offset_right = 70.0 + 34.0 * float(i)
		mark.offset_bottom = 96.0
		layer.add_child(mark)
		wound_marks.append(mark)

	line = Label.new()
	line.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	line.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	line.add_theme_font_size_override("font_size", 30)
	line.add_theme_color_override("font_color", Color(0.97, 0.94, 0.88))
	line.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	line.add_theme_constant_override("outline_size", 8)
	line.anchor_left = 0.0
	line.anchor_right = 1.0
	line.anchor_top = 1.0
	line.anchor_bottom = 1.0
	line.offset_left = 70.0
	line.offset_right = -70.0
	line.offset_top = -160.0
	line.offset_bottom = -80.0
	line.modulate.a = 0.0
	layer.add_child(line)

	end_card = Label.new()
	end_card.text = ""
	end_card.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	end_card.add_theme_font_size_override("font_size", 34)
	end_card.add_theme_color_override("font_color", Color(0.97, 0.93, 0.84))
	end_card.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	end_card.add_theme_constant_override("outline_size", 10)
	end_card.set_anchors_preset(Control.PRESET_CENTER_TOP)
	end_card.offset_left = -460.0
	end_card.offset_right = 460.0
	end_card.offset_top = 150.0
	end_card.offset_bottom = 330.0
	end_card.visible = false
	layer.add_child(end_card)
	_update_readout()


func _say(text: String, hold: float) -> void:
	line.text = text
	var tw := create_tween()
	tw.tween_property(line, "modulate:a", 1.0, 0.35)
	tw.tween_interval(hold)
	tw.tween_property(line, "modulate:a", 0.0, 0.6)


func _update_readout() -> void:
	var mark := "string snapped" if volley != null and volley.opening_open else "Karna shooting"
	readout.text = "broken %d   wounds %d   %s" % [broken, wounds, mark]
	for i in range(wound_marks.size()):
		wound_marks[i].visible = i >= wounds


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state != "play":
		if event is InputEventScreenTouch and event.pressed:
			get_tree().change_scene_to_file("res://scenes/title.tscn")
		return
	var rel := Vector2.ZERO
	var dragged := false
	if event is InputEventScreenDrag:
		rel = event.relative
		dragged = true
	elif event is InputEventMouseMotion:
		rel = event.relative
		dragged = event.button_mask != 0
	if not dragged:
		return
	aim_yaw = clampf(aim_yaw - rel.x * 0.14, -20.0, 20.0)
	aim_pitch = clampf(aim_pitch - rel.y * 0.14, -12.0, 12.0)
	_apply_aim()


func _aim_direction() -> Vector3:
	var dir := (KARNA_CHEST - cam.position).normalized()
	dir = dir.rotated(Vector3.UP, deg_to_rad(aim_yaw))
	dir = dir.rotated(cam.global_transform.basis.x.normalized(), deg_to_rad(aim_pitch))
	return dir


func _apply_aim() -> void:
	cam.look_at(cam.position + _aim_direction(), Vector3.UP)


func _process(delta: float) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state != "play":
		return
	t += delta
	light.set_time(clampf(0.72 + t * 0.003, 0.72, 0.95))
	var landed: Array = volley.tick(delta)
	if not landed.is_empty():
		wounds = volley.wounds
		Sfx.play("hit", self)
		_flash()
		if wounds >= VolleyScript.WOUNDS:
			_end("lost")
			return
	if volley.state == "lost":
		_end("lost")
		return
	_draw_arrows()
	_update_readout()
	if Input.is_action_pressed("ui_accept") or Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT):
		drawing = true
		draw = minf(1.0, draw + delta * 0.85)
	elif drawing:
		_release()
	if not drawing and draw > 0.0:
		draw = maxf(0.0, draw - delta * 1.6)
	_refresh_draw_bar()


func _refresh_draw_bar() -> void:
	draw_bar.offset_right = -160.0 + 320.0 * draw
	draw_bar.color = Color(0.94, 0.76, 0.40) if draw < 0.85 else Color(0.86, 0.35, 0.22)


func _release() -> void:
	drawing = false
	if draw < 0.15:
		draw = 0.0
		_refresh_draw_bar()
		return
	_last_shoot = draw
	draw = 0.0
	_refresh_draw_bar()
	Sfx.play("bow", self)
	_shoot_at(_aim_point())


## Where the arrow will land, given the pull: a weak pull drops short.
func _aim_point() -> Vector3:
	var origin := cam.global_position
	var forward := -cam.global_transform.basis.z
	var dist := origin.distance_to(KARNA_CHEST)
	return origin + forward * dist + Vector3(0.0, (1.0 - _last_shoot) * 1.2, 0.0)


func _shoot_at(point: Vector3) -> void:
	# Karna first: a shot at him is always allowed, but only the opening counts.
	if point.distance_to(KARNA_CHEST) <= KARNA_RADIUS:
		var r: String = volley.shoot_karna()
		if r == "won":
			_end("won")
		else:
			_say("Karna:  Not today.", 2.0)
			Bursts.dust(self, point, 8, 1.2, 0.10, 0.6)
		return
	# An arrow in the air: the nearest one that is close enough to read.
	var best_id := -1
	var best_dist := BREAK_RADIUS
	for a in volley.in_air():
		var pos: Vector3 = _arrow_position(a)
		var d := pos.distance_to(point)
		if d <= best_dist:
			best_dist = d
			best_id = int(a["id"])
	if best_id >= 0 and volley.shoot(best_id) == "broken":
		broken = volley.broken
		Sfx.play("hit", self)
		_split_at(_nodes.get(best_id))
	else:
		Bursts.dust(self, point, 10, 1.4, 0.12, 0.7)


# Where an incoming arrow is right now: from Karna's chest to the player's.
func _arrow_position(a: Dictionary) -> Vector3:
	var age: float = volley.time - float(a["born"])
	var k := clampf(age / VolleyScript.FLIGHT, 0.0, 1.0)
	return KARNA_CHEST.lerp(PLAYER_CHEST, k)


func _draw_arrows() -> void:
	for a in volley.in_air():
		var id := int(a["id"])
		var node: Node3D = _nodes.get(id)
		if node == null:
			node = _make_arrow()
			_nodes[id] = node
		node.visible = true
		node.global_position = _arrow_position(a)
		node.look_at(PLAYER_CHEST, Vector3.UP)
		# The shaft is a cylinder, its axis along Y: turn it so it points at him.
		node.rotate_object_local(Vector3.RIGHT, PI / 2.0)


func _make_arrow() -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.03
	mesh.bottom_radius = 0.03
	mesh.height = 1.0
	node.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.66, 0.56, 0.42)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	node.material_override = mat
	arrow_root.add_child(node)
	return node


## A broken arrow: the shaft goes in two, both fall out of the air.
func _split_at(node: Node3D) -> void:
	if node == null:
		return
	var at := node.global_position
	node.visible = false
	for side in [-1.0, 1.0]:
		var half := _make_arrow()
		half.scale = Vector3(0.8, 0.45, 0.8)
		half.global_position = at
		var away := at + Vector3(0.35 * float(side), -2.2, 0.4)
		var tw := half.create_tween()
		tw.tween_property(half, "global_position", away, 0.55).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
		tw.tween_callback(half.queue_free)
	Bursts.spark(self, at, 10, 2.0, 0.05, 0.5)


func _flash() -> void:
	if _flash_rect == null:
		var layer := CanvasLayer.new()
		layer.layer = 20
		add_child(layer)
		_flash_rect = ColorRect.new()
		_flash_rect.set_anchors_preset(Control.PRESET_FULL_RECT)
		_flash_rect.color = Color(0.86, 0.24, 0.18)
		_flash_rect.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_flash_rect.modulate.a = 0.0
		layer.add_child(_flash_rect)
	_flash_rect.modulate.a = 0.35
	var tw := create_tween()
	tw.tween_property(_flash_rect, "modulate:a", 0.0, 0.3)


func _end(result: String) -> void:
	if state != "play":
		return
	state = result
	reticle.visible = false
	draw_bar.visible = false
	draw_bar_bg.visible = false
	for mark in wound_marks:
		mark.visible = false
	readout.visible = false
	end_card.visible = true
	if result == "won":
		Sfx.play("win", self)
		end_card.text = "Karna's string snaps.\n\nArjuna:  Not today.\n\nbroken %d     wounds %d\n\ntap to go on" % [broken, wounds]
	else:
		end_card.text = "Three arrows find him.\n\nKrishna:  Not this time.\n\nbroken %d     wounds %d\n\ntap to go on" % [broken, wounds]


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	# 1. The two archers at dusk, nothing in the air yet.
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter5_00")
	# 2. An arrow in the air, close enough to read.
	volley.time = 4.9
	volley.arrows.clear()
	volley.arrows.append({"id": 1, "born": 4.0, "state": VolleyScript.AIR})
	_draw_arrows()
	await get_tree().create_timer(0.2).timeout
	await _save(dir, "chapter5_01")
	# 3. That arrow broken in two, both halves falling.
	var first = _nodes.get(1)
	volley.arrows[0]["state"] = VolleyScript.BROKEN
	broken = 1
	_split_at(first)
	await get_tree().create_timer(0.18).timeout
	await _save(dir, "chapter5_02")
	# 4. Karna's string snaps: the opening.
	volley.time = 61.0
	volley.opening_open = true
	_update_readout()
	_say("Karna:  My string...", 3.0)
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter5_03")
	# 5. The win card.
	wounds = 1
	_end("won")
	await get_tree().create_timer(0.3).timeout
	await _save(dir, "chapter5_04")
	if get_parent() == get_tree().root:
		get_tree().quit()


func _save(dir: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	var file := dir.path_join(name + ".png")
	img.save_png(file)
	print("CAPTURE saved " + file)
