extends Node3D

## A small stage to look at the daylight ramp on its own: the same ground and
## characters, lit by the sun that chapter 4 will use. The capture takes one
## view at three times of day and one with the cloud over the sun.

const Terrain := preload("res://scripts/world/terrain.gd")
const Characters := preload("res://scripts/world/characters.gd")
const DaylightScript := preload("res://scripts/world/daylight.gd")

const HERO := "res://assets/characters/arjuna_v8.glb"


func _ready() -> void:
	Terrain.build(self)
	var light: Node3D = DaylightScript.new()
	add_child(light)
	light.build()

	Characters.stand(self, HERO, 1.82, Vector3(-2.2, 0.0, -6.0), 180.0)
	Characters.stand(self, HERO, 1.82, Vector3(0.6, 0.0, -7.2), 200.0)
	Characters.stand(self, HERO, 1.82, Vector3(3.0, 0.0, -6.4), 160.0)

	var cam := Camera3D.new()
	cam.fov = 60.0
	add_child(cam)
	cam.position = Vector3(0.6, 2.3, 4.2)
	cam.look_at(Vector3(0.6, 1.2, -7.0), Vector3.UP)
	cam.current = true

	await _capture(light)


func _capture(light) -> void:
	var dir := ProjectSettings.globalize_path("res://captures")
	DirAccess.make_dir_recursive_absolute(dir)
	var times := [0.0, 0.45, 0.85]
	var names := ["daylight_00", "daylight_01", "daylight_02"]
	for i in times.size():
		light.set_time(times[i])
		await RenderingServer.frame_post_draw
		await get_tree().process_frame
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		img.save_png(dir.path_join(names[i] + ".png"))
		print("CAPTURE saved " + dir.path_join(names[i] + ".png"))
	light.set_time(0.7)
	light.cover(1.0)
	await RenderingServer.frame_post_draw
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var dark := get_viewport().get_texture().get_image()
	dark.save_png(dir.path_join("daylight_03_shade.png"))
	print("CAPTURE saved " + dir.path_join("daylight_03_shade.png"))
	get_tree().quit()
