class_name Daylight
extends Node3D

## A sun that runs its arc across the chapter, so the light itself is a clock.
## Build it once, then call set_time(t) with 0.0 at noon and 1.0 at dark.
## The sky, the fog and the sun colour all move with that one number, and
## cover(amount) drops the light for the cloud beat without touching the arc.

var sun: DirectionalLight3D
var env: Environment
var sky_mat: ProceduralSkyMaterial
var _t: float = 0.0
var _cover: float = 0.0


func build() -> void:
	var sky := Sky.new()
	sky_mat = ProceduralSkyMaterial.new()
	sky.sky_material = sky_mat

	env = Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.0
	env.fog_enabled = true
	env.fog_light_color = Color(0.92, 0.80, 0.66)
	env.fog_density = 0.003
	env.fog_sky_affect = 0.5
	var world_env := WorldEnvironment.new()
	world_env.environment = env
	add_child(world_env)

	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	add_child(sun)
	set_time(0.0)


## t: 0.0 is a high afternoon sun, 1.0 is the last red light over the hills.
func set_time(t: float) -> void:
	_t = clampf(t, 0.0, 1.0)
	var drop := smoothstep(0.45, 1.0, _t)
	var elev := lerpf(24.0, -2.0, _t)
	var azim := lerpf(118.0, 152.0, _t)
	if sun != null:
		sun.rotation_degrees = Vector3(-elev, azim, 0.0)
		sun.light_color = Color(1.0, 0.84, 0.64).lerp(Color(1.0, 0.36, 0.16), drop)
		sun.light_energy = lerpf(1.6, 0.35, drop) * (1.0 - 0.85 * _cover)
	if sky_mat != null:
		sky_mat.sky_top_color = Color(0.10, 0.16, 0.36).lerp(Color(0.05, 0.05, 0.14), drop)
		sky_mat.sky_horizon_color = Color(0.95, 0.60, 0.34).lerp(Color(0.86, 0.28, 0.14), drop)
		sky_mat.ground_horizon_color = Color(0.78, 0.52, 0.32).lerp(Color(0.42, 0.20, 0.12), drop)
	if env != null:
		env.ambient_light_energy = lerpf(0.9, 0.35, drop) * (1.0 - 0.7 * _cover)
		env.fog_light_color = Color(0.92, 0.80, 0.66).lerp(Color(0.66, 0.32, 0.20), drop)


## How much cloud sits over the sun, 0.0 clear and 1.0 full shade.
func cover(amount: float) -> void:
	_cover = clampf(amount, 0.0, 1.0)
	set_time(_t)


## Fade a cloud over the sun, hold it, then take it away.
func cloud_beat(dim_seconds: float, hold: float, back_seconds: float) -> void:
	var tw := create_tween()
	tw.tween_method(cover, 0.0, 1.0, dim_seconds)
	tw.tween_interval(hold)
	tw.tween_method(cover, 1.0, 0.0, back_seconds)


func is_dark() -> bool:
	return _cover > 0.5
