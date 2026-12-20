extends RefCounted

## A war camp behind the lines: tents in rows, cook fires with stones and logs,
## a baggage cart and camp banners. Everything is built from primitives so it stays light.


static func build(parent: Node3D, origin: Vector3, cloth: Color, side: float) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 911 + int(side * 7.0)

	var canvas := StandardMaterial3D.new()
	canvas.albedo_color = cloth
	canvas.roughness = 0.95
	var canvas_dark := StandardMaterial3D.new()
	canvas_dark.albedo_color = cloth.darkened(0.3)
	canvas_dark.roughness = 0.95
	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.26, 0.17, 0.10)
	wood.roughness = 0.8
	var stone := StandardMaterial3D.new()
	stone.albedo_color = Color(0.42, 0.38, 0.33)
	stone.roughness = 1.0
	var ember := StandardMaterial3D.new()
	ember.albedo_color = Color(1.0, 0.45, 0.12)
	ember.emission_enabled = true
	ember.emission = Color(1.0, 0.42, 0.10)
	ember.emission_energy_multiplier = 2.6

	# Two rows of tents, biggest near the centre.
	for row in range(2):
		for i in range(4):
			var pos := origin + Vector3((float(i) - 1.5) * 4.4 * side + rng.randf_range(-0.4, 0.4), 0, -float(row) * 5.6 + rng.randf_range(-0.5, 0.5))
			_tent(parent, pos, rng.randf_range(2.0, 2.6), canvas, canvas_dark, wood, rng.randf_range(-14.0, 14.0))

	# Cook fires between the rows.
	for i in range(3):
		var pos := origin + Vector3((float(i) - 1.0) * 5.2 * side, 0, 2.4 + float(i % 2) * 3.2)
		_fire(parent, pos, stone, wood, ember)

	# A baggage cart and camp banners.
	_cart(parent, origin + Vector3(6.2 * side, 0, 1.6), wood, canvas_dark)
	for i in range(3):
		var pos := origin + Vector3((float(i) - 1.0) * 7.0 * side, 0, 3.6)
		_banner(parent, pos, wood, cloth)


static func _tent(parent: Node3D, pos: Vector3, height: float, canvas: StandardMaterial3D, canvas_dark: StandardMaterial3D, wood: StandardMaterial3D, yaw: float) -> void:
	var root := Node3D.new()
	root.position = pos
	root.rotation_degrees = Vector3(0, yaw, 0)
	parent.add_child(root)

	var body := MeshInstance3D.new()
	var cone := CylinderMesh.new()
	cone.top_radius = 0.12
	cone.bottom_radius = height * 0.85
	cone.height = height
	cone.radial_segments = 10
	body.mesh = cone
	body.material_override = canvas
	body.position = Vector3(0, height * 0.5, 0)
	root.add_child(body)

	# Door flap laid on the front slope of the tent, from the ground up.
	var door := MeshInstance3D.new()
	var door_mesh := BoxMesh.new()
	door_mesh.size = Vector3(height * 0.40, height * 0.44, 0.05)
	door.mesh = door_mesh
	door.material_override = canvas_dark
	door.position = Vector3(0, height * 0.30, height * 0.57)
	door.rotation_degrees = Vector3(-40.0, 0, 0)
	root.add_child(door)

	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.04
	pole_mesh.bottom_radius = 0.04
	pole_mesh.height = height * 0.45
	pole_mesh.radial_segments = 5
	pole.mesh = pole_mesh
	pole.material_override = wood
	pole.position = Vector3(0, height * 1.12, 0)
	root.add_child(pole)

	var pennant := MeshInstance3D.new()
	var pennant_mesh := BoxMesh.new()
	pennant_mesh.size = Vector3(0.5, 0.22, 0.03)
	pennant.mesh = pennant_mesh
	pennant.material_override = canvas_dark
	pennant.position = Vector3(0.26, height * 1.22, 0)
	root.add_child(pennant)


static func _fire(parent: Node3D, pos: Vector3, stone: StandardMaterial3D, wood: StandardMaterial3D, ember: StandardMaterial3D) -> void:
	var root := Node3D.new()
	root.position = pos
	parent.add_child(root)

	for i in range(7):
		var a := TAU * float(i) / 7.0
		var s := MeshInstance3D.new()
		var s_mesh := SphereMesh.new()
		s_mesh.radius = 0.16
		s_mesh.height = 0.24
		s_mesh.radial_segments = 6
		s_mesh.rings = 3
		s.mesh = s_mesh
		s.material_override = stone
		s.position = Vector3(cos(a) * 0.55, 0.10, sin(a) * 0.55)
		root.add_child(s)

	for i in range(3):
		var a := TAU * float(i) / 3.0 + 0.4
		var log := MeshInstance3D.new()
		var log_mesh := CylinderMesh.new()
		log_mesh.top_radius = 0.06
		log_mesh.bottom_radius = 0.07
		log_mesh.height = 0.7
		log_mesh.radial_segments = 5
		log.mesh = log_mesh
		log.material_override = wood
		log.position = Vector3(cos(a) * 0.12, 0.14, sin(a) * 0.12)
		log.rotation_degrees = Vector3(72, rad_to_deg(a), 0)
		root.add_child(log)

	var coals := MeshInstance3D.new()
	var coals_mesh := SphereMesh.new()
	coals_mesh.radius = 0.22
	coals_mesh.height = 0.18
	coals.mesh = coals_mesh
	coals.material_override = ember
	coals.position = Vector3(0, 0.10, 0)
	root.add_child(coals)

	var light := OmniLight3D.new()
	light.light_color = Color(1.0, 0.55, 0.25)
	light.light_energy = 1.4
	light.omni_range = 6.0
	light.position = Vector3(0, 0.5, 0)
	root.add_child(light)


static func _cart(parent: Node3D, pos: Vector3, wood: StandardMaterial3D, cloth: StandardMaterial3D) -> void:
	var root := Node3D.new()
	root.position = pos
	root.rotation_degrees = Vector3(0, 30, 0)
	parent.add_child(root)

	var bed := MeshInstance3D.new()
	var bed_mesh := BoxMesh.new()
	bed_mesh.size = Vector3(1.5, 0.12, 2.2)
	bed.mesh = bed_mesh
	bed.material_override = wood
	bed.position = Vector3(0, 0.75, 0)
	root.add_child(bed)

	var load := MeshInstance3D.new()
	var load_mesh := BoxMesh.new()
	load_mesh.size = Vector3(1.2, 0.5, 1.6)
	load.mesh = load_mesh
	load.material_override = cloth
	load.position = Vector3(0, 1.06, 0)
	root.add_child(load)

	for x in [-0.85, 0.85]:
		for z in [-0.7, 0.7]:
			var wheel := MeshInstance3D.new()
			var w_mesh := CylinderMesh.new()
			w_mesh.top_radius = 0.42
			w_mesh.bottom_radius = 0.42
			w_mesh.height = 0.1
			w_mesh.radial_segments = 12
			wheel.mesh = w_mesh
			wheel.material_override = wood
			wheel.position = Vector3(x, 0.42, z)
			wheel.rotation_degrees = Vector3(0, 0, 90)
			root.add_child(wheel)

	var shaft := MeshInstance3D.new()
	var shaft_mesh := BoxMesh.new()
	shaft_mesh.size = Vector3(0.08, 0.08, 1.8)
	shaft.mesh = shaft_mesh
	shaft.material_override = wood
	shaft.position = Vector3(0, 0.7, -1.8)
	root.add_child(shaft)


static func _banner(parent: Node3D, pos: Vector3, wood: StandardMaterial3D, flag_color: Color) -> void:
	var root := Node3D.new()
	root.position = pos
	parent.add_child(root)

	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.045
	pole_mesh.bottom_radius = 0.06
	pole_mesh.height = 3.4
	pole_mesh.radial_segments = 6
	pole.mesh = pole_mesh
	pole.material_override = wood
	pole.position = Vector3(0, 1.7, 0)
	root.add_child(pole)

	var flag := MeshInstance3D.new()
	var flag_mesh := QuadMesh.new()
	flag_mesh.size = Vector2(0.9, 1.3)
	flag.mesh = flag_mesh
	var flag_mat := StandardMaterial3D.new()
	flag_mat.albedo_color = flag_color
	flag_mat.roughness = 0.9
	flag_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	flag.material_override = flag_mat
	flag.position = Vector3(0.47, 2.6, 0)
	root.add_child(flag)
