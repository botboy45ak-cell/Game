extends Node3D

## The wall that hides Jayadratha in chapter 4: twelve men in two ranks on the
## ground in front of the player. The front rank is the only one an arrow can
## touch, and the gaps between those six men are the only way a shot reaches the
## second rank. Jayadratha stands behind them and shows himself now and then.

const Characters := preload("res://scripts/world/characters.gd")
const SOLDIER := "res://assets/characters/base_human_knight.glb"
const JAYADRATHA := "res://assets/characters/jayadratha_v1.glb"

const GAP_CHANCE := 0.34      # share of the chapter he is out in the open
const HIT_RADIUS := 0.55      # metres, how close a shot must land to take a man

# Six in the front rank and six in the back, in metres across the line.
const FRONT_X := [-4.6, -2.8, -1.0, 1.1, 2.9, 4.7]
const BACK_X := [-3.7, -1.9, -0.1, 1.9, 3.8, 5.6]
const FRONT_Z := 0.0
const BACK_Z := 1.5

var front: Array = []         # each entry: {node, x, z, hit}
var back: Array = []
var jayadratha: Node3D
var origin := Vector3.ZERO
var exposed: bool = false
var _expose_clock: float = 0.0
var _expose_wait: float = 12.0


func build(at: Vector3) -> void:
	origin = at
	for x in FRONT_X:
		front.append(_man(x, FRONT_Z, 0.0))
	for x in BACK_X:
		back.append(_man(x, BACK_Z, 0.0))
	# Jayadratha waits behind the second rank in his own red and gold.
	jayadratha = Characters.stand(self, JAYADRATHA, 1.90, origin + Vector3(0.0, 0.0, BACK_Z + 0.9), 0.0)
	if jayadratha == null:
		jayadratha = Characters.stand(self, SOLDIER, 1.86, origin + Vector3(0.0, 0.0, BACK_Z + 0.9), 0.0)
	if jayadratha != null:
		jayadratha.visible = false


func _man(x: float, z: float, rot: float) -> Dictionary:
	var node := Characters.stand(self, SOLDIER, 1.80, origin + Vector3(x, 0.0, z), 180.0 + rot)
	return {"node": node, "x": x, "z": z, "hit": false}


## How many men are still standing in the front rank.
func standing_front() -> int:
	var n := 0
	for m in front:
		if not m["hit"]:
			n += 1
	return n


## True once the front rank is thin enough for Jayadratha to be seen through it.
func front_broken() -> bool:
	return standing_front() <= 2


## A shot landing at this world point: the front rank stops it if it is close,
## otherwise the arrow may pass a gap and reach the back rank.
func hit_test(world_point: Vector3) -> Dictionary:
	var best := -1
	var best_d := HIT_RADIUS
	for i in front.size():
		var m: Dictionary = front[i]
		if m["hit"] or m["node"] == null:
			continue
		var p: Vector3 = origin + Vector3(m["x"], 0.9, m["z"])
		var d := Vector2(world_point.x - p.x, world_point.z - p.z).length()
		if d < best_d:
			best_d = d
			best = i
	if best >= 0:
		front[best]["hit"] = true
		_down(front[best]["node"])
		return {"hit": true, "rank": 0, "index": best}
	for i in back.size():
		var m2: Dictionary = back[i]
		if m2["hit"] or m2["node"] == null:
			continue
		var p2: Vector3 = origin + Vector3(m2["x"], 0.9, m2["z"])
		var d2 := Vector2(world_point.x - p2.x, world_point.z - p2.z).length()
		if d2 < HIT_RADIUS:
			back[i]["hit"] = true
			_down(back[i]["node"])
			return {"hit": true, "rank": 1, "index": i}
	return {"hit": false, "rank": -1, "index": -1}


## True if the shot landed on Jayadratha while he stands out in the open.
func hit_jayadratha(world_point: Vector3) -> bool:
	if not exposed or jayadratha == null:
		return false
	var p := jayadratha.position + Vector3(0.0, 0.95, 0.0)
	return Vector2(world_point.x - p.x, world_point.z - p.z).length() < HIT_RADIUS + 0.15


# He steps out from behind the rank for a few seconds, then hides again.
func tick(delta: float) -> void:
	_expose_clock += delta
	if not exposed and _expose_clock > _expose_wait:
		exposed = front_broken() or randf() < GAP_CHANCE
		_expose_clock = 0.0
		_expose_wait = 2.5 if exposed else 3.0
		if jayadratha != null:
			jayadratha.visible = exposed
	elif exposed and _expose_clock > 2.5:
		exposed = false
		_expose_clock = 0.0
		_expose_wait = randf_range(3.0, 5.0)
		if jayadratha != null:
			jayadratha.visible = false


func _down(node: Node3D) -> void:
	if node == null:
		return
	var tw := create_tween()
	tw.tween_property(node, "rotation_degrees:x", -78.0, 0.35).set_trans(Tween.TRANS_QUAD).set_ease(Tween.EASE_IN)
	tw.parallel().tween_property(node, "position:y", node.position.y + 0.25, 0.35)
