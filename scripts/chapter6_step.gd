extends "res://scripts/chapter6_ring.gd"

## Chapter 6 input and the men of the ring, on top of the ring scene.
##
## A tap on the open gap steps through it: on a phone there is no key for it, and
## a shot with no pull on the string is a tap that does nothing, so that same tap
## is given to the gap.
## A cut man goes down on his own death clip and then takes a real ground pose,
## so a fallen spoke reads as a body on the ground and not as a lying post.
## The ring turns faster as the clock runs down, so the forty seconds can be felt.
## A shot that cuts a man flashes the reticle, so the player knows the arrow bit.

const FallenPose := preload("res://scripts/fallen_pose.gd")


func _ready() -> void:
	super()
	lay_boy()


## Abhimanyu in the middle has to read as a man who fell, so he lies almost
## flat with the chest just off the ground, not propped up on the shoulders.
func lay_boy() -> void:
	if boy == null:
		return
	await get_tree().process_frame
	if boy == null:
		return
	boy.rotation_degrees = Vector3(-84.0, 40.0, 0.0)
	boy.position = MIDDLE + Vector3(0.0, 0.30, 0.0)


func _process(delta: float) -> void:
	super._process(delta)
	# The ring rewrites each soldier's position every frame. Put the fallen men
	# back on the ground, where FallenPose laid them.
	for node in spokes:
		if node != null and node.has_meta("fallen_y"):
			node.position.y = float(node.get_meta("fallen_y"))
	if state != "play" or t <= 0.0:
		return
	# The wheel winds up as the ring closes: up to three times the first speed.
	var hurry: float = 1.0 + 2.0 * clampf(t / RING_SECONDS, 0.0, 1.0)
	spin += SPIN * (hurry - 1.0) * delta


## A cut is the only shot that matters, so it gets a flash on the reticle.
func _release() -> void:
	var before := cut
	super._release()
	if cut > before:
		_flash_reticle()


func _flash_reticle() -> void:
	if reticle == null:
		return
	reticle.add_theme_color_override("font_color", Color(1.0, 0.42, 0.24, 1.0))
	var tw := create_tween()
	tw.tween_interval(0.12)
	tw.tween_callback(_clear_reticle)


func _clear_reticle() -> void:
	if reticle != null:
		reticle.add_theme_color_override("font_color", Color(0.98, 0.95, 0.88, 0.95))


func _drop_spoke(id: int) -> void:
	if id < 0 or id >= spokes.size() or spokes[id] == null:
		return
	var node := spokes[id]
	node.set_meta("down", true)
	_play_fall(node, id)


## The death clip puts him on the ground; then the bones are posed so the body
## lies like a man and not like a post.
func _play_fall(node: Node3D, id: int) -> void:
	var played := false
	for child in node.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap == null:
			continue
		for clip in ap.get_animation_list():
			if String(clip).contains("Death"):
				ap.play(clip)
				ap.seek(1.4, true)
				ap.pause()
				played = true
				break
		if played:
			break
	node.rotation_degrees = Vector3(0.0, node.rotation_degrees.y, 0.0)
	if not played:
		return
	# Let the paused clip pose reach the skeleton, then set the bones.
	await get_tree().process_frame
	if is_instance_valid(node):
		FallenPose.lay_down(node, "left" if id % 2 == 0 else "right")


func _stand_spoke(id: int) -> void:
	if id < 0 or id >= spokes.size() or spokes[id] == null:
		return
	var node := spokes[id]
	if not node.has_meta("down"):
		return
	node.remove_meta("down")
	if node.has_meta("fallen_y"):
		node.remove_meta("fallen_y")
		node.position.y = 0.0
	for child in node.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap != null:
			ap.stop()
	node.rotation_degrees = Vector3(0.0, node.rotation_degrees.y, 0.0)


func _unhandled_input(event: InputEvent) -> void:
	if "--capture" in OS.get_cmdline_user_args():
		return
	if state == "play" and ring != null and ring.can_pass() and event is InputEventScreenTouch and event.pressed:
		_step_through()
		return
	super(event)
