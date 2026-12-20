extends RefCounted

## War chariot: a light two-wheel car with a leaning front board, side rails, gold trim,
## a pole and yoke, a royal parasol, and two CC0 Quaternius horses (assets/animals/horse.glb,
## fetched by CI). If the horse file is missing, a primitive horse is built instead.

const HORSE_PATH := "res://assets/animals/horse.glb"
const HORSE_SCALE := 0.26
const WHEEL_R := 0.56


static func build(parent: Node3D, base: Vector3, rot_deg: float = 8.0) -> Node3D:
	var root := Node3D.new()
	root.position = base
	root.rotation_degrees = Vector3(0, rot_deg, 0)
	parent.add_child(root)

	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.23, 0.14, 0.08)
	wood.roughness = 0.7
	var polished := StandardMaterial3D.new()
	polished.albedo_color = Color(0.33, 0.20, 0.11)
	polished.roughness = 0.45
	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.86, 0.66, 0.29)
	gold.metallic = 0.75
	gold.roughness = 0.3
	var horse_mat := StandardMaterial3D.new()
	horse_mat.albedo_color = Color(0.38, 0.30, 0.24)
	horse_mat.roughness = 0.9
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.14, 0.10, 0.08)
	dark.roughness = 0.85

	# Axle and the two spoked wheels.
	_rod(root, Vector3(-0.86, WHEEL_R, 0.12), Vector3(0.86, WHEEL_R, 0.12), 0.045, wood)
	for x in [-0.84, 0.84]:
		_wheel(root, Vector3(x, WHEEL_R, 0.12), wood, gold)

	# Low floor, in front of and behind the axle.
	_box(root, Vector3(1.22, 0.06, 1.52), Vector3(0, 0.82, 0.04), polished)
	# Front board, leaning back a little.
	_box_rot(root, Vector3(1.22, 0.54, 0.06), Vector3(0, 1.08, -0.70), Vector3(10, 0, 0), polished)
	# Side boards, leaning out a little so the car reads as a chariot.
	_box_rot(root, Vector3(0.06, 0.48, 1.36), Vector3(-0.60, 1.06, 0.04), Vector3(0, 0, -7), polished)
	_box_rot(root, Vector3(0.06, 0.48, 1.36), Vector3(0.60, 1.06, 0.04), Vector3(0, 0, 7), polished)
	# Back rail on two posts, so the charioteer can hold on.
	_box(root, Vector3(1.22, 0.07, 0.09), Vector3(0, 1.32, 0.76), polished)
	_box(root, Vector3(0.06, 0.50, 0.06), Vector3(-0.58, 1.06, 0.76), wood)
	_box(root, Vector3(0.06, 0.50, 0.06), Vector3(0.58, 1.06, 0.76), wood)

	# Gold trim along the top edges.
	_box_rot(root, Vector3(1.26, 0.05, 0.09), Vector3(0, 1.33, -0.73), Vector3(10, 0, 0), gold)
	_box_rot(root, Vector3(0.08, 0.05, 1.38), Vector3(-0.64, 1.29, 0.04), Vector3(0, 0, -7), gold)
	_box_rot(root, Vector3(0.08, 0.05, 1.38), Vector3(0.64, 1.29, 0.04), Vector3(0, 0, 7), gold)
	# Sun disc on the front board.
	_box(root, Vector3(0.22, 0.22, 0.03), Vector3(0, 1.10, -0.75), gold)

	# Pole running from the axle up to the yoke between the horses.
	_rod(root, Vector3(0, 0.60, -0.62), Vector3(0, 0.94, -4.82), 0.05, wood)
	_box(root, Vector3(1.34, 0.09, 0.09), Vector3(0, 0.94, -4.82), gold)
	_box(root, Vector3(0.09, 0.09, 0.90), Vector3(-0.62, 0.94, -5.10), wood)
	_box(root, Vector3(0.09, 0.09, 0.90), Vector3(0.62, 0.94, -5.10), wood)

	# The two horses, at the end of the pole.
	_horse(root, Vector3(-0.62, 0, -5.30), horse_mat, dark)
	_horse(root, Vector3(0.62, 0, -5.30), horse_mat, dark)

	# Royal parasol over the charioteer.
	_rod(root, Vector3(-0.52, 0.82, 0.58), Vector3(-0.52, 2.92, 0.58), 0.04, gold)
	var shade := MeshInstance3D.new()
	var shade_mesh := CylinderMesh.new()
	shade_mesh.top_radius = 0.04
	shade_mesh.bottom_radius = 0.75
	shade_mesh.height = 0.24
	shade_mesh.radial_segments = 18
	shade.mesh = shade_mesh
	shade.material_override = gold
	shade.position = Vector3(-0.52, 2.96, 0.58)
	root.add_child(shade)

	# Ribs from the apex down to the rim.
	var apex := Vector3(-0.52, 3.10, 0.58)
	for i in range(8):
		var a := TAU * float(i) / 8.0
		var rim := Vector3(-0.52 + cos(a) * 0.74, 2.90, 0.58 + sin(a) * 0.74)
		_rod(root, apex, rim, 0.015, gold)

	return root


static func _wheel(root: Node3D, pos: Vector3, wood: StandardMaterial3D, gold: StandardMaterial3D) -> void:
	var rim := MeshInstance3D.new()
	var torus := TorusMesh.new()
	torus.inner_radius = WHEEL_R - 0.05
	torus.outer_radius = WHEEL_R
	torus.rings = 16
	torus.ring_segments = 6
	rim.mesh = torus
	rim.material_override = wood
	rim.position = pos
	rim.rotation_degrees = Vector3(0, 0, 90)
	root.add_child(rim)

	var hub := MeshInstance3D.new()
	var hub_mesh := CylinderMesh.new()
	hub_mesh.top_radius = 0.12
	hub_mesh.bottom_radius = 0.12
	hub_mesh.height = 0.20
	hub_mesh.radial_segments = 10
	hub.mesh = hub_mesh
	hub.material_override = gold
	hub.position = pos
	hub.rotation_degrees = Vector3(0, 0, 90)
	root.add_child(hub)

	for i in range(8):
		var spoke := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = Vector3(0.05, WHEEL_R - 0.06, 0.05)
		spoke.mesh = mesh
		spoke.material_override = wood
		var angle := TAU * float(i) / 8.0
		spoke.position = pos + Vector3(0, cos(angle) * (WHEEL_R * 0.5), sin(angle) * (WHEEL_R * 0.5))
		spoke.rotation_degrees = Vector3(rad_to_deg(angle), 0, 0)
		root.add_child(spoke)


static func _horse(root: Node3D, pos: Vector3, mat: StandardMaterial3D, dark: StandardMaterial3D) -> void:
	if ResourceLoader.exists(HORSE_PATH):
		var packed := load(HORSE_PATH) as PackedScene
		if packed != null:
			var horse := packed.instantiate() as Node3D
			if horse != null:
				# The model faces +Z and is about 6.9 units tall; the chariot faces -Z.
				horse.position = pos
				horse.rotation_degrees = Vector3(0, 180, 0)
				horse.scale = Vector3(HORSE_SCALE, HORSE_SCALE, HORSE_SCALE)
				root.add_child(horse)
				var ap := horse.find_child("AnimationPlayer", true, false) as AnimationPlayer
				if ap != null:
					for want in ["Walk", "Run", "Idle"]:
						if ap.has_animation(want):
							var anim := ap.get_animation(want)
							if anim != null:
								anim.loop_mode = Animation.LOOP_LINEAR
								ap.play(want)
								ap.seek(randf() * anim.length, true)
							break
				return
	_primitive_horse(root, pos, mat, dark)


static func _primitive_horse(root: Node3D, pos: Vector3, mat: StandardMaterial3D, dark: StandardMaterial3D) -> void:
	_box(root, Vector3(0.62, 0.62, 1.4), pos + Vector3(0, 1.15, 0), mat)
	var chest := MeshInstance3D.new()
	var chest_mesh := SphereMesh.new()
	chest_mesh.radius = 0.36
	chest_mesh.height = 0.72
	chest.mesh = chest_mesh
	chest.material_override = mat
	chest.position = pos + Vector3(0, 1.18, -0.62)
	root.add_child(chest)
	_rod(root, pos + Vector3(0, 1.35, -0.62), pos + Vector3(0, 2.0, -1.0), 0.15, mat)
	_box(root, Vector3(0.20, 0.24, 0.50), pos + Vector3(0, 2.02, -1.04), mat)
	for dx in [-0.19, 0.19]:
		for dz in [-0.58, 0.58]:
			_rod(root, pos + Vector3(dx, 0.0, dz), pos + Vector3(dx, 0.85, dz), 0.075, mat)
	_box(root, Vector3(0.10, 0.75, 0.10), pos + Vector3(0, 1.1, 0.72), dark)


static func _box(root: Node3D, size: Vector3, pos: Vector3, mat: StandardMaterial3D) -> void:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.material_override = mat
	node.position = pos
	root.add_child(node)


static func _box_rot(root: Node3D, size: Vector3, pos: Vector3, rot_deg: Vector3, mat: StandardMaterial3D) -> void:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.material_override = mat
	node.position = pos
	node.rotation_degrees = rot_deg
	root.add_child(node)


static func _rod(root: Node3D, a: Vector3, b: Vector3, radius: float, mat: StandardMaterial3D) -> void:
	var dir := b - a
	var length := dir.length()
	if length < 0.001:
		return
	var y := dir / length
	var x := Vector3.UP.cross(y)
	if x.length() < 0.01:
		x = Vector3.RIGHT
	x = x.normalized()
	var z := x.cross(y).normalized()
	var node := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = length
	mesh.radial_segments = 8
	node.mesh = mesh
	node.material_override = mat
	node.transform = Transform3D(Basis(x, y, z), (a + b) * 0.5)
	root.add_child(node)
