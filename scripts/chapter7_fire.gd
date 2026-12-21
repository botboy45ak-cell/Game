extends "res://scripts/chapter7_vow.gd"

## Chapter 7 look, on top of its own script.
##
## The fire is a fire: flame tongues over the pyre that breathe, in red and
## orange and only as tall as a man's chest, with the pyre light kept low so the
## ground is not a bright disc. The embers are small and warm, so they read as
## sparks. The camera stands a step in from the base spot.

const CAM_NEARER := Vector3(0.10, 0.22, -0.6)


func _ready() -> void:
	super()
	_darken()
	_lower_pyre_light()
	_fire_tongues()
	cam.position = EYE + CAM_NEARER
	cam.look_at(FIRE + Vector3(0.0, 1.1, 0.0), Vector3.UP)


func _darken() -> void:
	var env: Environment = light.env
	if env != null:
		env.ambient_light_energy = 0.34
		env.fog_density = 0.004
		env.fog_light_color = Color(0.22, 0.09, 0.06)
	if light.sky_mat != null:
		light.sky_mat.sky_top_color = Color(0.02, 0.03, 0.07)
		light.sky_mat.sky_horizon_color = Color(0.30, 0.11, 0.06)
		light.sky_mat.ground_horizon_color = Color(0.09, 0.04, 0.03)
	if light.sun != null:
		light.sun.light_energy = 0.35


## A low fire lights the men, not the whole field.
func _lower_pyre_light() -> void:
	for child in fire_root.get_children():
		var lamp := child as OmniLight3D
		if lamp != null:
			lamp.light_energy = 3.2
			lamp.omni_range = 13.0


## Three tongues of flame over the mound, each breathing on its own beat.
func _fire_tongues() -> void:
	var warm := StandardMaterial3D.new()
	warm.albedo_color = Color(0.92, 0.30, 0.06)
	warm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	warm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	warm.albedo_color.a = 0.88
	var hot := StandardMaterial3D.new()
	hot.albedo_color = Color(1.0, 0.56, 0.16)
	hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	hot.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	hot.albedo_color.a = 0.85
	var tongues := [
		[Vector3(0.0, 1.05, 0.0), 0.62, 2.0, warm, 0.30],
		[Vector3(-0.42, 0.85, 0.10), 0.40, 1.4, hot, 0.38],
		[Vector3(0.46, 0.80, -0.08), 0.34, 1.2, warm, 0.24],
	]
	for i in range(tongues.size()):
		var d: Array = tongues[i]
		var flame := MeshInstance3D.new()
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.02
		mesh.bottom_radius = 0.34
		mesh.height = 1.0
		mesh.radial_segments = 10
		flame.mesh = mesh
		flame.material_override = d[3]
		flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		flame.position = d[0]
		flame.scale = Vector3(float(d[1]), float(d[2]) * 0.35, float(d[1]))
		fire_root.add_child(flame)
		var tw := create_tween().set_loops()
		var tall := Vector3(float(d[1]) * 1.08, float(d[2]), float(d[1]) * 1.08)
		var low := Vector3(float(d[1]) * 0.92, float(d[2]) * 0.70, float(d[1]) * 0.92)
		tw.tween_property(flame, "scale", tall, float(d[4]))
		tw.tween_property(flame, "scale", low, float(d[4]) * 0.8)


## Small warm sparks, not pale moons.
func _spawn_ember() -> void:
	var ember := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 0.075
	mesh.height = 0.15
	ember.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1.0, 0.58, 0.18)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	ember.material_override = mat
	var side := 1.0 if spawned % 2 == 0 else -1.0
	var drift := Vector3(side * (1.8 + 1.1 * float(spawned % 3)), 4.2 + 1.0 * float(spawned % 2), 1.0)
	ember.position = FIRE + Vector3(0.25 * side, 1.9, 0.0)
	ember_root.add_child(ember)
	embers.append(ember)
	spawned += 1
	var tw := create_tween()
	tw.tween_property(ember, "position", ember.position + drift, EMBER_FLIGHT).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(_ember_lost.bind(ember))


## The base sets the camera flat from its own spot every frame, so the shorter
## distance is taken off that spot once, never added again on top of it.
func _process(delta: float) -> void:
	super._process(delta)
	if "--capture" in OS.get_cmdline_user_args():
		return
	if cam.position.z > EYE.z + CAM_NEARER.z + 0.01:
		cam.position.z = cam.position.z + CAM_NEARER.z
