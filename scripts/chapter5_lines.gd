extends "res://scripts/chapter5_duel.gd"

## Chapter 5 dialogue and look, on top of the duel rule in chapter5_duel.gd.
## Karna speaks while he shoots, so the fight has a voice and the player hears
## how different his road was. A bow is built in his hands, so the arrows at the
## player come from somewhere. He is tinted copper and the armies are pushed
## wide, so the one man shooting at you is never lost among the watchers.
## He breathes on his own idle clip, and he falls on the winning shot.
## This file also stops the chapter taking its own frames inside the runner.

const BEATS := [
	[4.4, "Karna:  You learned to shoot from a teacher. I learned from hunger."],
	[16.0, "Karna:  Every arrow I loose has your name on it."],
	[32.0, "Karna:  Stand still, son of Indra."],
	[47.0, "Krishna:  He is not slowing."],
	[60.4, "Karna:  My string..."],
]

const BOW_R := 0.55
const SEGMENTS := 7
const ARC_DEG := 70.0
const CAM := Vector3(0.92, 1.64, 2.15)

var bow_group: Node3D = null


func _ready() -> void:
	super()
	_frame_shot()
	_build_bow()
	_mark_karna()
	_widen_watchers()
	_play_karna("Idle", true)
	if "--capture" in OS.get_cmdline_user_args():
		return
	_run_beats()


func _run_beats() -> void:
	for beat in BEATS:
		await get_tree().create_timer(float(beat[0])).timeout
		if state != "play":
			return
		_say(String(beat[1]), 3.0)


## Arjuna's ear filled the left of the frame, so the camera steps out of him.
func _frame_shot() -> void:
	cam.position = CAM
	cam.look_at(KARNA_CHEST, Vector3.UP)


## Copper arms and armour, so the man in the middle is clearly the duellist.
func _mark_karna() -> void:
	if karna == null:
		return
	var copper := StandardMaterial3D.new()
	copper.albedo_color = Color(0.52, 0.30, 0.16)
	copper.metallic = 0.35
	copper.roughness = 0.5
	for mesh in karna.find_children("*", "MeshInstance3D", true, false):
		var m := mesh as MeshInstance3D
		m.material_override = copper


## The watching ranks stand back, so they frame the duel instead of crowding it.
func _widen_watchers() -> void:
	for child in get_children():
		var node := child as Node3D
		if node == null:
			continue
		if node.position.z > -12.0:
			continue
		node.position.x *= 1.7
		node.position.z -= 3.0


## Karna's own clips: he breathes while he shoots, and he falls when he is hit.
func _play_karna(what: String, loop: bool) -> void:
	if karna == null:
		return
	for child in karna.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap == null:
			continue
		for clip in ap.get_animation_list():
			if String(clip).contains(what):
				var anim := ap.get_animation(clip)
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR if loop else Animation.LOOP_NONE
				ap.play(clip)
				return


## He falls on the winning shot, the last line clears, and the card stays short
## so it never sits on top of him.
func _end(result: String) -> void:
	if state != "play":
		return
	if result == "won":
		_play_karna("Death", false)
	line.text = ""
	line.modulate.a = 0.0
	super._end(result)
	if result == "won":
		end_card.text = "Karna falls at dusk.\n\nArjuna:  Not today.\n\ntap to go on"
	else:
		end_card.text = "Three arrows find him.\n\nKrishna:  Not this time.\n\ntap to go on"


## A curved bow of short boxes in Karna's hands, with a string between the tips.
func _build_bow() -> void:
	var group := Node3D.new()
	group.position = KARNA_SPOT + Vector3(0.26, 1.26, 0.5)
	group.rotation = Vector3(0.0, 0.0, deg_to_rad(16.0))
	add_child(group)
	bow_group = group

	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.30, 0.20, 0.13)

	var step := ARC_DEG * 2.0 / float(SEGMENTS - 1)
	for i in range(SEGMENTS):
		var a := deg_to_rad(-ARC_DEG + step * float(i))
		var seg := MeshInstance3D.new()
		var box := BoxMesh.new()
		box.size = Vector3(0.04, 0.17, 0.05)
		seg.mesh = box
		seg.material_override = wood
		seg.position = Vector3(0.0, cos(a) * BOW_R, sin(a) * BOW_R * 0.62)
		seg.rotation = Vector3(-a, 0.0, 0.0)
		group.add_child(seg)

	var tip_a := deg_to_rad(ARC_DEG)
	var y := cos(tip_a) * BOW_R
	var z := sin(tip_a) * BOW_R * 0.62
	var string := MeshInstance3D.new()
	var thread := CylinderMesh.new()
	thread.top_radius = 0.006
	thread.bottom_radius = 0.006
	thread.height = z * 2.0
	string.mesh = thread
	var cord := StandardMaterial3D.new()
	cord.albedo_color = Color(0.80, 0.75, 0.62)
	cord.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	string.material_override = cord
	string.position = Vector3(0.0, y, 0.0)
	string.rotation = Vector3(PI / 2.0, 0.0, 0.0)
	group.add_child(string)


## Frames for review only when this scene is the whole run, not a chapter in it.
func _run_capture() -> void:
	if get_parent() != get_tree().root:
		return
	await super._run_capture()
