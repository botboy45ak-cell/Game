extends "res://scripts/chapter7_vow.gd"

## Chapter 7 look, on top of its own script.
##
## The fire is a fire: three flame tongues over the pyre that breathe, instead of
## a flat glowing disc. The embers are small and warm, so they read as sparks and
## not as moons. The sky stays dark at the top and the horizon keeps its seam.
## The camera sits closer than the base spot, so the men and the fire fill the frame.

const CAM_NEARER := Vector3(0.35, 0.15, -1.8)


func _ready() -> void:
	super()
	_darken()
	_fire_tongues()
	cam.position = EYE + CAM_NEARER
	cam.look_at(FIRE + Vector3(0.0, 1.2, 0.0), Vector3.UP)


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


## Three tongues of flame over the mound, each breathing on its own beat.
func _fire_tongues() -> void:
	var warm := StandardMaterial3D.new()
	warm.albedo_color = Color(1.0, 0.52, 0.14)
	warm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var hot := StandardMaterial3D.new()
	hot.albedo_color = Color(1.0, 0.82, 0.42)
	hot.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var tongues := [
		[Vector3(0.0, 1.55, 0.0), 0.95, 3.4, warm, 0.34],
		[Vector3(-0.55, 1.15, 0.12), 0.55, 2.3, hot, 0.45],
		[Vector3(0.62, 1.05, -0.10), 0.48, 2.0, warm, 0.28],
	]
	for i in range(tongues.size()):
		var d: Array = tongues[i]
		var flame := MeshInstance3D.new()
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.03
		mesh.bottom_radius = 0.45
		mesh.height = 1.0
		mesh.radial_segments = 8
		flame.mesh = mesh
		flame.material_override = d[3]
		flame.position = d[0]
		flame.scale = Vector3(float(d[1]), float(d[2]) * 0.35, float(d[1]))
		fire_root.add_child(flame)
		var tw := create_tween().set_loops()
		var tall := Vector3(float(d[1]) * 1.08, float(d[2]), float(d[1]) * 1.08)
		var low := Vector3(float(d[1]) * 0.92, float(d[2]) * 0.72, float(d[1]) * 0.92)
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
