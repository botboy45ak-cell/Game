extends "res://scripts/chapter3_horses.gd"

## Chapter 3 with Arjuna's Aim clip. He stands from arjuna_v10 and the Aim clip
## is scrubbed by the draw: string at rest when he is not pulling, full aim pose
## at a full pull. Only the arm and upper body bones move in that clip, so the
## kilt and armour stay put.
## A shot that stops a rider throws a big warm spark burst at him; a shot that
## misses kicks up dust where the arrow lands. Both are sized for 20 m, where the
## riders are, so a hit reads from the shooting mark.

const HERO_AIM := "res://assets/characters/arjuna_v10.glb"
const Bursts := preload("res://scripts/world/bursts.gd")

var _aim_player: AnimationPlayer
var _aim_length := 0.0


func _build_arjuna() -> void:
	_hero_ref = Characters.stand(self, HERO_AIM, 1.82, PLAYER_SPOT, 180.0)
	if _hero_ref == null:
		push_error("Arjuna model missing: " + HERO_AIM)
		return
	_hero_home = _hero_ref.position
	_aim_player = _hero_ref.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if _aim_player == null or not _aim_player.has_animation("Aim"):
		_aim_player = null
		return
	var aim := _aim_player.get_animation("Aim")
	aim.loop_mode = Animation.LOOP_NONE
	_aim_length = aim.length
	_aim_player.play("Aim")
	_aim_player.pause()
	_aim_player.seek(0.0, true)


func _process(delta: float) -> void:
	super(delta)
	if _aim_player == null:
		return
	_aim_player.seek(_aim_length * clampf(draw, 0.0, 1.0), true)


## The arrow has landed: sparks if a rider was stopped, dust if it went wide.
func _resolve(angle: float) -> void:
	var before := hits
	super(angle)
	var at := _aim_world(angle)
	if hits > before:
		Bursts.spark(self, at, 22, 4.0, 0.10, 0.9)
	else:
		Bursts.dust(self, at, 14, 1.6, 0.14, 0.9)
