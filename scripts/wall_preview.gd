extends Node3D

## A look at the chapter 4 wall on its own: the twelve men in two ranks, the
## evening light behind them, and the view Arjuna has as he picks his shots.
## The capture takes the wall whole, then the wall from the bow, then with two
## men down and Jayadratha out in the open.

const Terrain := preload("res://scripts/world/terrain.gd")
const Characters := preload("res://scripts/world/characters.gd")
const DaylightScript := preload("res://scripts/world/daylight.gd")
const WallScript := preload("res://scripts/world/wall.gd")

const HERO := "res://assets/characters/arjuna_v8.glb"
const PLAYER_SPOT := Vector3(0.0, 0.0, 0.0)
const WALL_SPOT := Vector3(0.0, 0.0, -18.0)

var _wall: Node3D


func _ready() -> void:
	Terrain.build(self)
	var light: Node3D = DaylightScript.new()
	add_child(light)
	light.build()
	light.set_time(0.55)

	Characters.stand(self, HERO, 1.82, PLAYER_SPOT + Vector3(0.0, 0.0, 2.0), 180.0)
	_wall = WallScript.new()
	add_child(_wall)
	_wall.build(WALL_SPOT)

	var cam := Camera3D.new()
	cam.fov = 60.0
	add_child(cam)
	cam.current = true

	await _capture(cam)


func _capture(cam: Camera3D) -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)

	cam.position = Vector3(7.0, 3.4, -3.0)
	cam.look_at(WALL_SPOT + Vector3(0.0, 1.0, 0.0), Vector3.UP)
	await _save(dir, "wall_00")

	cam.position = Vector3(0.0, 1.9, 1.0)
	cam.look_at(WALL_SPOT + Vector3(0.0, 1.1, 0.0), Vector3.UP)
	await _save(dir, "wall_01")

	_wall.hit_test(WALL_SPOT + Vector3(-4.6, 0.9, 0.0))
	_wall.front[2]["hit"] = true
	if _wall.jayadratha != null:
		_wall.jayadratha.visible = true
	await get_tree().create_timer(0.6).timeout
	await _save(dir, "wall_02")

	print("wall: front standing %d, back standing %d" % [_wall.standing_front(), _wall.back.size()])
	get_tree().quit()


func _save(dir: String, name: String) -> void:
	await RenderingServer.frame_post_draw
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(dir.path_join(name + ".png"))
	print("CAPTURE saved " + dir.path_join(name + ".png"))
