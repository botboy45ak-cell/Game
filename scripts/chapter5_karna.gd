extends "res://scripts/chapter5_lines.gd"

## Chapter 5 with the real Karna.
##
## The duel was played against the stand-in knight. This puts the built Karna
## model on the same spot, keeping every rule, line and arrow of the chapter.
## Karna also draws and looses with the model's own Shoot clip whenever one of
## his arrows lands on Arjuna, so the duel is animated on both sides.

const KARNA_MODEL := "res://assets/characters/karna_v1.glb"
const SHOOT_CLIP := "Shoot"
const SHOOT_HOLD := 1.1

var _karna_ap: AnimationPlayer = null
var _shoot_left := 0.0
var _last_wounds := 0


func _ready() -> void:
	super()
	_swap_karna()


func _swap_karna() -> void:
	if karna == null:
		return
	var at: Vector3 = karna.position
	var turn: float = karna.rotation_degrees.y
	karna.queue_free()
	var fresh := Characters.stand(self, KARNA_MODEL, 1.92, at, turn)
	if fresh == null:
		return
	karna = fresh
	_karna_ap = null
	for child in fresh.find_children("*", "AnimationPlayer", true, false):
		var ap := child as AnimationPlayer
		if ap != null:
			_karna_ap = ap
			break
	_idle()


func _idle() -> void:
	if _karna_ap == null:
		return
	if not _karna_ap.has_animation("Idle"):
		return
	_karna_ap.play("Idle")
	_karna_ap.get_animation("Idle").loop_mode = Animation.LOOP_LINEAR


func _shoot() -> void:
	if _karna_ap == null:
		return
	if not _karna_ap.has_animation(SHOOT_CLIP):
		return
	_karna_ap.play(SHOOT_CLIP)
	_shoot_left = SHOOT_HOLD


func _process(delta: float) -> void:
	super(delta)
	if wounds != _last_wounds:
		_last_wounds = wounds
		_shoot()
	if _shoot_left > 0.0:
		_shoot_left -= delta
		if _shoot_left <= 0.0:
			_idle()
