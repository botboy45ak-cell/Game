extends "res://scripts/chapter7_vow.gd"

## Chapter 7 look, on top of its own script.
##
## The fire is built from sparks: a bed of coals on a dark pile of wood, three dim
## tongues behind, and a stream of small glowing points rising. The pyre light is
## kept low and close, so the ground around it stays dark.
## The embers the player shoots are the same small warm points.

const CAM_NEARER := Vector3(0.10, 0.22, -0.6)
const SPARK_EVERY := 0.05
const SPARKS_MAX := 90
const COALS := 46

var spark_clock := 0.0
var sparks: Array[MeshInstance3D] = []


func _ready() -> void:
	super()
	_darken()
	_dim_pyre()
	_coals()
	_fire_tongues()
	cam.position = EYE + CAM_NEARER
	cam.look_at(FIRE + Vector3(0.0, 1.0, 0.0), Vector3.UP)


func _darken() -> void:
	var env: Environment = light.env
	if env != null:
		env.ambient_light_energy = 0.28
		env.fog_density = 0.004
		env.fog_light_color = Color(0.22, 0.09, 0.06)
	if light.sky_mat != null:
		light.sky_mat.sky_top_color = Color(0.02, 0.03, 0.07)
		light.sky_mat.sky_horizon_color = Color(0.30, 0.11, 0.06)
		light.sky_mat.ground_horizon_color = Color(0.09, 0.04, 0.03)
	if light.sun != null:
		light.sun.light_energy = 0.30


## The wood pile of the base scene is hidden: the coals and sparks replace it.
func _dim_pyre() -> void:
	for child in fire_root.get_children():
		var lamp := child as OmniLight3D
		if lamp != null:
			lamp.light_energy = 1.5
			lamp.omni_range = 8.0
			lamp.position.y = 1.5
		var body := child as MeshInstance3D
		if body != null and body.mesh is SphereMesh:
			body.visible = false


## A low pile of dark wood under the coals, so the fire has a body.
func _wood_pile() -> void:
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.06, 0.035, 0.02)
	for i in range(9):
		var log := MeshInstance3D.new()
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.12
		mesh.bottom_radius = 0.14
		mesh.height = randf_range(1.4, 2.4)
		log.mesh = mesh
		log.material_override = mat
		var a := randf() * TAU
		var r := randf_range(0.0, 0.9)
		log.position = Vector3(cos(a) * r, 0.32 + randf_range(0.0, 0.22), sin(a) * r * 0.8)
		log.rotation_degrees = Vector3(90.0, randf_range(0.0, 180.0), randf_range(-18.0, 18.0))
		fire_root.add_child(log)


## A bed of coals over the pile, so the fire has a floor of its own light.
func _coals() -> void:
	_wood_pile()
	var coal_mat := StandardMaterial3D.new()
	coal_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in range(COALS):
		var coal := MeshInstance3D.new()
		var mesh := SphereMesh.new()
		mesh.radius = randf_range(0.10, 0.22)
		mesh.height = mesh.radius * 0.7
		coal.mesh = mesh
		var mat := coal_mat.duplicate() as StandardMaterial3D
		var heat := randf()
		mat.albedo_color = Color(1.0, 0.30 + 0.45 * heat, 0.06 + 0.18 * heat)
		coal.material_override = mat
		coal.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := randf() * TAU
		var r := sqrt(randf()) * 1.5
		coal.position = Vector3(cos(a) * r, 0.55 + randf_range(0.0, 0.25), sin(a) * r * 0.72)
		fire_root.add_child(coal)
		if heat > 0.7:
			var tw := create_tween().set_loops()
			tw.tween_property(coal, "scale", Vector3.ONE * 1.18, randf_range(0.5, 0.9))
			tw.tween_property(coal, "scale", Vector3.ONE * 0.86, randf_range(0.4, 0.7))


## Three dim tongues behind the sparks, so the fire has a shape.
func _fire_tongues() -> void:
	var warm := StandardMaterial3D.new()
	warm.albedo_color = Color(0.72, 0.20, 0.04)
	warm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	var tongues := [
		[Vector3(0.0, 1.05, 0.0), 0.55, 1.8],
		[Vector3(-0.40, 0.85, 0.10), 0.34, 1.2],
		[Vector3(0.44, 0.80, -0.08), 0.30, 1.0],
	]
	for d in tongues:
		var flame := MeshInstance3D.new()
		var mesh := CylinderMesh.new()
		mesh.top_radius = 0.02
		mesh.bottom_radius = 0.30
		mesh.height = 1.0
		mesh.radial_segments = 10
		flame.mesh = mesh
		flame.material_override = warm
		flame.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		flame.position = d[0]
		flame.scale = Vector3(float(d[1]), float(d[2]) * 0.35, float(d[1]))
		fire_root.add_child(flame)
		var tw := create_tween().set_loops()
		tw.tween_property(flame, "scale", Vector3(float(d[1]), float(d[2]), float(d[1])), 0.30)
		tw.tween_property(flame, "scale", Vector3(float(d[1]) * 0.9, float(d[2]) * 0.7, float(d[1]) * 0.9), 0.24)


## One small glowing point of the fire stream.
func _spark_once() -> void:
	if sparks.size() >= SPARKS_MAX:
		return
	var spark := MeshInstance3D.new()
	var mesh := SphereMesh.new()
	mesh.radius = 0.055
	mesh.height = 0.11
	spark.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(1.0, 0.62 + 0.30 * randf(), 0.20)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	spark.material_override = mat
	spark.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var at := FIRE + Vector3(randf_range(-1.4, 1.4), randf_range(0.8, 1.3), randf_range(-1.0, 1.0))
	spark.position = at
	ember_root.add_child(spark)
	sparks.append(spark)
	var rise := at + Vector3(randf_range(-0.7, 0.7), randf_range(1.6, 3.2), randf_range(-0.5, 0.5))
	var tw := create_tween()
	tw.tween_property(spark, "position", rise, randf_range(0.7, 1.3)).set_trans(Tween.TRANS_SINE)
	tw.tween_callback(_spark_clear.bind(spark))


func _spark_clear(spark: MeshInstance3D) -> void:
	sparks.erase(spark)
	if is_instance_valid(spark):
		spark.queue_free()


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


func _process(delta: float) -> void:
	super._process(delta)
	# The fire itself keeps burning in every frame, capture or play.
	spark_clock += delta
	while spark_clock >= SPARK_EVERY:
		spark_clock -= SPARK_EVERY
		_spark_once()
	if "--capture" in OS.get_cmdline_user_args():
		return
	if cam.position.z > EYE.z + CAM_NEARER.z + 0.01:
		cam.position.z = cam.position.z + CAM_NEARER.z
