extends "res://scripts/chapter5_lines.gd"

## Chapter 5 with the real Karna.
##
## The duel was played against the stand-in knight. This puts the built Karna
## model on the same spot, keeping every rule, line and arrow of the chapter.
## Karna also draws and looses with the model's own Shoot clip whenever one of
## his arrows lands on Arjuna, takes his Hit clip when an arrow of Arjuna's
## reaches him outside the opening, and stays down when Arjuna wins, so the
## duel is animated on both sides.

const KARNA_MODEL := "res://assets/characters/karna_v1.glb"
const SHOOT_CLIP := "Shoot"
const HIT_CLIP := "Hit"
const SHOOT_HOLD := 1.1
const HIT_HOLD := 0.7

var _karna_ap: AnimationPlayer = null
var _clip_left := 0.0
var _last_wounds := 0
var _fell := false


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
	print("KARNA anim player: ", _karna_ap)
	if _karna_ap != null:
		print("KARNA clips: ", _karna_ap.get_animation_list())
	_idle()


func _idle() -> void:
	if _karna_ap == null:
		return
	if not _karna_ap.has_animation("Idle"):
		return
	_karna_ap.play("Idle")
	_karna_ap.get_animation("Idle").loop_mode = Animation.LOOP_LINEAR


func _play_brief(what: String, hold: float) -> void:
	if _karna_ap == null:
		return
	if not _karna_ap.has_animation(what):
		return
	_karna_ap.play(what)
	_clip_left = hold


## A shot that reaches Karna outside the opening is shrugged off by him in
## words, so he takes it with the Hit clip instead of standing still.
func _shoot_at(point: Vector3) -> void:
	var before: String = line.text if line != null else ""
	super(point)
	if state != "play":
		return
	if line != null and line.text != before and line.text.begins_with("Karna:"):
		_play_brief(HIT_CLIP, HIT_HOLD)


func _process(delta: float) -> void:
	super(delta)
	# The beats can put him back on his feet after the winning shot, so the fall
	# is put on again here and never taken off.
	if state == "won" and not _fell:
		_fell = true
		print("KARNA fell, playing Death on ", _karna_ap)
		if _karna_ap != null and _karna_ap.has_animation("Death"):
			_karna_ap.play("Death")
	if state != "play":
		return
	if wounds != _last_wounds:
		_last_wounds = wounds
		_play_brief(SHOOT_CLIP, SHOOT_HOLD)
	if _clip_left > 0.0:
		_clip_left -= delta
		if _clip_left <= 0.0:
			_idle()
