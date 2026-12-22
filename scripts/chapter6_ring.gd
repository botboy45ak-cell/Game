extends Node3D

## Chapter 6, "The Boy in the Circle": twelve warriors turn in a ring round the
## middle of the field and Abhimanyu is inside it. Two arrows cut a spoke, four
## cut spokes open an arc wide enough to step through, and the ring seals at
## forty seconds. Breaking through does not save him: the middle is already empty
## of standing men.
## The rules live in scripts/world/ring.gd, so they can be checked headless.
## Run with `-- --capture` to save review frames into res://captures.

const Terrain := preload("res://scripts/world/terrain.gd")
const Characters := preload("res://scripts/world/characters.gd")
const DaylightScript := preload("res://scripts/world/daylight.gd")
const RingScript := preload("res://scripts/world/ring.gd")
const Bursts := preload("res://scripts/world/bursts.gd")
const Sfx := preload("res://scripts/world/sfx.gd")

const HERO := "res://assets/characters/arjuna_v8.glb"
const SOLDIER := "res://assets/characters/base_human_knight.glb"
const EYE := Vector3(0.70, 2.60, 8.0)
const MIDDLE := Vector3(0.0, 0.0, -20.0)
const RADIUS := 14.0
const SPIN := 0.10                # radians a second, the ring keeps turning
const AIM_RADIUS := 2.2           # how close the aim must be to a spoke
const RING_SECONDS := 40.0
const WALK_TIME := 1.6

var ring
var light: Node3D
var cam: Camera3D
var middle: Node3D
var boy: Node3D
var spokes: Array[Node3D] = []

var t := 0.0
var spin := 0.0
var draw := 0.0
var drawing := false
var aim_yaw := 0.0
var aim_pitch := 0.0
var state := "play"               # play, through, sealed, late
var walking := false
var arrows_shot := 0
var cut := 0

var reticle: Label
var draw_bar: ColorRect
var draw_bar_bg: ColorRect
var readout: Label
var line: Label
var end_card: Label
var hint: Label
var arrow_root: Node3D


func _ready() -> void:
	Terrain.build(self)
	light = DaylightScript.new()
	add_child(light)
	light.build()
	light.set_time(0.62)

	ring = RingScript.new()
	build_ring()
	build_middle()

	arrow_root = Node3D.new()
	add_child(arrow_root)
	_build_camera()
	_build_hud()
	if "--capture" in OS.get_cmdline_user_args():
		_run_capture()
	else:
		Input.set_mouse_mode(Input.MOUSE_MODE_CAPTURED)
		_say("Krishna:  They have closed the wheel. He is inside it.", 4.5)


## The ring itself: one soldier at each spoke, standing on a circle.
func build_ring() -> void:
	for i in range(RingScript.SPOKES):
		var at := _spoke_position(i)
		var node := Characters.stand(self, SOLDIER, 1.86, at, 0.0)
		if node == null:
			continue
		while spokes.size() <= i:
			spokes.append(null)
		spokes[i] = node


## The middle of the ring: Abhimanyu on the ground. Arjuna waits outside it.
func build_middle() -> void:
	middle = Node3D.new()
	middle.position = MIDDLE
	add_child(middle)
	Characters.stand(self, HERO, 1.82, Vector3(0.2, 0.0, 9.0), 180.0)
	boy = Characters.stand(self, SOLDIER, 1.80, MIDDLE, 90.0)
	if boy != null:
		boy.rotation_degrees = Vector3(-88.0, 40.0, 0.0)
		boy.position.y = 0.22


func _spoke_position(i: int) -> Vector3:
	var a := TAU * float(i) / float(RingScript.SPOKES) + spin
	return MIDDLE + Vector3(cos(a) * RADIUS, 0.0, sin(a) * RADIUS)


func _build_camera() -> void:
	cam = Camera3D.new()
	cam.fov = 52.0
	cam.near = 0.1
	cam.far = 800.0
	add_child(cam)
	cam.position = EYE
	cam.look_at(MIDDLE + Vector3(0.0, 1.4, 0.0), Vector3.UP)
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

	hint = Label.new()
	hint.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	hint.add_theme_font_size_override("font_size", 28)
	hint.add_theme_color_override("font_color", Color(0.99, 0.92, 0.72))
	hint.add_theme_color_override("font_outline_color", Color(0.05, 0.04, 0.03))
	hint.add_theme_constant_override("outline_size", 8)
	hint.anchor_left = 0.5
	hint.anchor_right = 0.5
	hint.anchor_top = 1.0
	hint.anchor_bottom = 1.0
	hint.offset_left = -320.0
	hint.offset_right = 320.0
	hint.offset_top = -150.0
	hint.offset_bottom = -110.0
	hint.visible = false
	layer.add_child(hint)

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
	line.offset_top = -80.0
	line.offset_bottom = -20.0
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
	end_card.offset_left = -480.0
	end_card.offset_right = 480.0
	end_card.offset_top = 120.0
	end_card.offset_bottom = 300.0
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
	var open: int = mini(100, int(ring.gap() / RingScript.PASS_GAP * 100.0))
	readout.text = "cut %d   open %d%%   ring %d%%" % [
		cut, open, mini(100, int(t / RING_SECONDS * 100.0)),
	]


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state != "play" and not walking:
		if event is InputEventScreenTouch and event.pressed:
			get_tree().change_scene_to_file("res://scenes/title.tscn")
		return
	if walking:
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
	aim_yaw = clampf(aim_yaw - rel.x * 0.14, -22.0, 22.0)
	aim_pitch = clampf(aim_pitch - rel.y * 0.14, -12.0, 12.0)
	_apply_aim()


func _aim_direction() -> Vector3:
	var dir := (MIDDLE + Vector3(0.0, 1.4, 0.0) - cam.position).normalized()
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
	if walking:
		return
	t += delta
	spin += SPIN * delta
	var healed: Array = ring.tick(delta)
	for id in healed:
		_stand_spoke(int(id))
	for i in range(spokes.size()):
		if spokes[i] != null:
			spokes[i].position = _spoke_position(i)
			if not spokes[i].has_meta("down"):
				spokes[i].look_at(MIDDLE + Vector3(0.0, spokes[i].position.y, 0.0), Vector3.UP)
				# The models face +Z, so turn them round to face the middle.
				spokes[i].rotate_object_local(Vector3.UP, PI)
	if ring.state != "play":
		_end("sealed")
		return
	hint.visible = ring.can_pass()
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
	draw = 0.0
	_refresh_draw_bar()
	arrows_shot += 1
	Sfx.play("bow", self)
	var point := cam.global_position + (-cam.global_transform.basis.z) * cam.global_position.distance_to(MIDDLE)
	var hit := _spoke_near(point)
	_spawn_arrow(point)
	if hit < 0:
		Bursts.dust(self, point, 8, 1.2, 0.1, 0.6)
		return
	var result: String = ring.shoot(hit)
	if result == "cut":
		cut = 0
		for s in ring.spokes:
			if String(s["state"]) == RingScript.CUT:
				cut += 1
		_drop_spoke(hit)
		Sfx.play("hit", self)
	elif result == "hit":
		Sfx.play("hit", self)
		Bursts.spark(self, _spoke_position(hit) + Vector3(0.0, 1.2, 0.0), 6, 1.4, 0.05, 0.4)
	_update_readout()
	if ring.can_pass():
		_say("Krishna:  Wide enough to see him through. Not wide enough to reach him.", 2.5)


## The nearest spoke to where the arrow will land, or -1 for a clean miss.
func _spoke_near(point: Vector3) -> int:
	var best := -1
	var best_dist := AIM_RADIUS
	for i in range(ring.spokes.size()):
		if String(ring.spokes[i]["state"]) == RingScript.CUT:
			continue
		var d := _spoke_position(i).distance_to(Vector3(point.x, 0.0, point.z))
		if d <= best_dist:
			best_dist = d
			best = i
	return best


func _spawn_arrow(point: Vector3) -> void:
	var arrow := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.03
	mesh.bottom_radius = 0.03
	mesh.height = 1.0
	arrow.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.66, 0.56, 0.42)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	arrow.material_override = mat
	arrow.position = cam.global_transform * Vector3(0.24, -0.16, -1.0)
	arrow_root.add_child(arrow)
	arrow.look_at(point, Vector3.UP)
	arrow.rotate_object_local(Vector3.RIGHT, PI / 2.0)
	var tw := create_tween()
	tw.tween_property(arrow, "position", Vector3(point.x, 1.3, point.z), 0.2).set_trans(Tween.TRANS_LINEAR)
	var clear := create_tween()
	clear.tween_interval(0.6)
	clear.tween_callback(arrow.queue_free)


## A cut spoke goes down and stays down until the ring puts him back up.
func _drop_spoke(id: int) -> void:
	if id < 0 or id >= spokes.size() or spokes[id] == null:
		return
	var node := spokes[id]
	var tw := node.create_tween()
	tw.tween_property(node, "rotation_degrees:z", 84.0, 0.45).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	node.set_meta("down", true)


func _stand_spoke(id: int) -> void:
	if id < 0 or id >= spokes.size() or spokes[id] == null:
		return
	var node := spokes[id]
	if not node.has_meta("down"):
		return
	node.remove_meta("down")
	var tw := node.create_tween()
	tw.tween_property(node, "rotation_degrees:z", 0.0, 0.35)


func _step_through() -> void:
	if not ring.can_pass():
		return
	walking = true
	ring.step_through()
	state = "through"
	ring.find()
	hint.visible = false
	_say("Krishna:  Go. Look at him.", 2.0)
	var finish := MIDDLE + Vector3(0.0, 1.6, 4.2)
	var tw := create_tween()
	tw.tween_property(cam, "position", finish, WALK_TIME).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_IN_OUT)
	await get_tree().create_timer(WALK_TIME + 0.2).timeout
	cam.look_at(MIDDLE + Vector3(0.0, 0.3, 0.0), Vector3.UP)
	await get_tree().create_timer(1.2).timeout
	_end("late")


func _end(result: String) -> void:
	if walking and result == "late":
		pass
	elif state == "late" or state == "sealed":
		return
	state = result
	reticle.visible = false
	draw_bar.visible = false
	draw_bar_bg.visible = false
	hint.visible = false
	readout.visible = false
	end_card.visible = true
	if result == "late":
		end_card.text = "Abhimanyu does not get up.\n\nKrishna:  We were not late by minutes.\nWe were late by a war.\n\ntap to go on"
	else:
		Sfx.play("hit", self)
		end_card.text = "The ring closes.\n\nKrishna:  The boy is inside it.\n\ntap to go on"
		_pull_up()


## The last shot of a sealed chapter: up and over the closed circle.
func _pull_up() -> void:
	var tw := create_tween()
	tw.tween_property(cam, "position", MIDDLE + Vector3(0.0, 16.0, 14.0), 1.8).set_trans(Tween.TRANS_SINE)
	tw.parallel().tween_method(_aim_cam_down, 0.0, 1.0, 1.8)


func _aim_cam_down(k: float) -> void:
	var target := MIDDLE + Vector3(0.0, lerpf(1.2, 0.0, k), 0.0)
	cam.look_at(target, Vector3.UP)


func _run_capture() -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	await get_tree().create_timer(0.4).timeout
	await _save(dir, "chapter6_00")
	# One spoke cut: the first arrow of the chapter.
	ring.shoot(0)
	ring.shoot(0)
	cut = 1
	t = 6.0
	_update_readout()
	_drop_spoke(0)
	_say("Arjuna:  He is sixteen.", 3.0)
	await get_tree().create_timer(0.5).timeout
	await _save(dir, "chapter6_01")
	# Gap wide enough: four spokes down.
	for i in range(1, 4):
		ring.shoot(i)
		ring.shoot(i)
		_drop_spoke(i)
	cut = 4
	t = 22.0
	ring.time = 22.0
	_update_readout()
	hint.visible = true
	_say("Krishna:  Wide enough to see him through.", 3.0)
	await get_tree().create_timer(0.5).timeout
	await _save(dir, "chapter6_02")
	# Through the gap, the middle of the ring.
	hint.visible = false
	cam.position = MIDDLE + Vector3(0.0, 1.6, 4.2)
	cam.look_at(MIDDLE + Vector3(0.0, 0.3, 0.0), Vector3.UP)
	await get_tree().create_timer(0.3).timeout
	await _save(dir, "chapter6_03")
	# A fallen man close up, seen from his side, so the downed pose can be judged.
	var down := spokes[1]
	if down != null:
		var radial := down.global_position - MIDDLE
		radial.y = 0.0
		var side := Vector3(-radial.z, 0.0, radial.x).normalized()
		cam.position = down.global_position + side * 4.6 + Vector3(0.0, 2.2, 0.0)
		cam.look_at(down.global_position + Vector3(0.0, 0.35, 0.0), Vector3.UP)
		await get_tree().create_timer(0.3).timeout
		await _save(dir, "chapter6_05")
	# The card.
	state = "play"
	_end("late")
	await get_tree().create_timer(1.9).timeout
	await _save(dir, "chapter6_04")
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
