extends "res://scripts/chapter3_pose.gd"

## Chapter 3 with riders on horses. The gap still sends one rider at a time, but
## each one now comes at you on the CC0 horse the chariot uses, and when a shot
## stops him the horse drops out of sight and he lies on the ground.
## Everything else comes from chapter3_pose.gd.

const HORSE_PATH := "res://assets/animals/horse.glb"
const HORSE_SCALE := 0.26
const RIDE_HEIGHT := 1.02       # rider's feet on the horse's back, in the stirrups


func _draw_riders() -> void:
	for rider in watch.riders:
		var id := int(rider["id"])
		var state := String(rider["state"])
		var node: Node3D = _rider_nodes.get(id)
		if state == GapWatch.THROUGH:
			if not _through_since.has(id):
				_through_since[id] = _clock
			if node != null:
				_run_past(rider, node)
			continue
		if state == GapWatch.STOPPED and _down.has(id):
			continue  # already lying where he fell
		var pos := _rider_position(rider)
		if node == null:
			var to_player := PLAYER_SPOT - pos
			var yaw := rad_to_deg(atan2(to_player.x, to_player.z))
			node = _mount(pos, yaw)
			if node == null:
				continue
			_rider_nodes[id] = node
		if state == GapWatch.STOPPED:
			_down[id] = pos
			_lay_down(node, pos)
		else:
			node.position = pos


# A rider and his horse under one carrier, so the pair moves as one. The pair is
# built at the origin first: the model helpers measure the body in world space,
# so the carrier only moves once the rider is standing on his horse correctly.
func _mount(pos: Vector3, yaw: float) -> Node3D:
	var carrier := Node3D.new()
	add_child(carrier)
	var body := Characters.stand(carrier, RIDER_PATH, 1.75, Vector3(0.0, RIDE_HEIGHT, 0.0), 0.0)
	if body == null:
		carrier.queue_free()
		return null
	body.name = "body"
	_add_horse(carrier)
	carrier.position = pos
	carrier.rotation_degrees = Vector3(0.0, yaw, 0.0)
	return carrier


func _add_horse(carrier: Node3D) -> void:
	if not ResourceLoader.exists(HORSE_PATH):
		return
	var packed := load(HORSE_PATH) as PackedScene
	if packed == null:
		return
	var horse := packed.instantiate() as Node3D
	if horse == null:
		return
	horse.name = "horse"
	horse.scale = Vector3(HORSE_SCALE, HORSE_SCALE, HORSE_SCALE)
	carrier.add_child(horse)
	var ap := horse.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap != null:
		for want in ["Run", "Walk", "Idle"]:
			if ap.has_animation(want):
				var anim := ap.get_animation(want)
				if anim != null:
					anim.loop_mode = Animation.LOOP_LINEAR
					ap.play(want)
					ap.seek(randf() * anim.length, true)
				break


# Down he goes: the horse is gone and the man lies flat where he stopped.
func _lay_down(carrier: Node3D, pos: Vector3) -> void:
	carrier.position = pos
	var horse := carrier.get_node_or_null("horse")
	if horse != null:
		horse.queue_free()
	var body := carrier.get_node_or_null("body") as Node3D
	if body == null:
		return
	Characters.stop_idle(body)
	body.rotation_degrees = Vector3(-90.0, 0.0, 0.0)
	body.position = Vector3(0.0, 0.34, 0.0)


# Riders who got through keep running on along the line of the gap, then are gone.
func _run_past(rider: Dictionary, carrier: Node3D) -> void:
	var id := int(rider["id"])
	var since := _clock - float(_through_since[id])
	var a := deg_to_rad(float(rider["angle"]))
	var outward := Vector3(cos(a), 0.0, sin(a))
	var side := Vector3(sin(a), 0.0, -cos(a))
	var run := maxf(0.0, since * RUN_SPEED)
	var r := OUTER_RADIUS + OUT_RUN + run
	if r > PASS_RADIUS:
		carrier.queue_free()
		_rider_nodes.erase(id)
		return
	var travel := (outward + side * 0.2).normalized()
	carrier.visible = true
	carrier.position = CENTER + outward * r + side * (run * 0.2)
	carrier.rotation_degrees = Vector3(0.0, rad_to_deg(atan2(travel.x, travel.z)), 0.0)
