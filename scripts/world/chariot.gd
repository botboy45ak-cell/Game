extends RefCounted

## Builds the war chariot with its two horses and parasol.
## Kept in its own file so the chariot can be improved without touching the whole world scene.
## The horses are the CC0 Quaternius "Horse" model (assets/animals/horse.glb, fetched by CI).
## If that file is missing, a simple primitive horse is built instead.

const HORSE_PATH := "res://assets/animals/horse.glb"
const HORSE_SCALE := 0.28


static func build(parent: Node3D, base: Vector3, rot_deg: float = 8.0) -> Node3D:
	var root := Node3D.new()
	root.position = base
	root.rotation_degrees = Vector3(0, rot_deg, 0)
	parent.add_child(root)

	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.24, 0.15, 0.09)
	wood.roughness = 0.7
	var gold := StandardMaterial3D.new()
	gold.albedo_color = Color(0.88, 0.68, 0.30)
	gold.metallic = 0.75
	gold.roughness = 0.28
	var horse_mat := StandardMaterial3D.new()
	horse_mat.albedo_color = Color(0.38, 0.30, 0.24)
	horse_mat.roughness = 0.9
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color(0.14, 0.10, 0.08)
	dark.roughness = 0.85

	# Floor and side rails.
	_box(root, Vector3(1.95, 0.14, 2.5), Vector3(0, 0.92, 0), wood)
	_box(root, Vector3(0.12, 0.75, 2.5), Vector3(-0.98, 1.28, 0), wood)
	_box(root, Vector3(0.12, 0.75, 2.5), Vector3(0.98, 1.28, 0), wood)
	_box(root, Vector3(2.0, 0.10, 0.12), Vector3(0, 1.62, 1.2), wood)
	_box(root, Vector3(2.0, 0.10, 0.12), Vector3(0, 1.20, -1.2), wood)
	# Front panel and gold trim.
	_box(root, Vector3(2.0, 0.80, 0.12), Vector3(0, 1.28, -1.22), wood)
	_box(root, Vector3(2.06, 0.07, 0.16), Vector3(0, 1.70, -1.22), gold)

	# Wheels with spokes.
	for x in [-1.05, 1.05]:
		_wheel(root, Vector3(x, 0.68, 0.2), wood, gold)

	# Shaft and yoke toward the horses.
	_box(root, Vector3(0.10, 0.10, 4.4), Vector3(0, 0.98, -3.1), wood)
	_box(root, Vector3(1.4, 0.10, 0.10), Vector3(0, 0.98, -5.2), gold)

	# Two horses, scaled to the cart and standing at the end of the shaft.
	_horse(root, Vector3(-0.62, 0, -5.3), horse_mat, dark)
	_horse(root, Vector3(0.62, 0, -5.3), horse_mat, dark)

	# Royal parasol.
	var pole := MeshInstance3D.new()
	var pole_mesh := CylinderMesh.new()
	pole_mesh.top_radius = 0.035
	pole_mesh.bottom_radius = 0.045
	pole_mesh.height = 2.4
	pole_mesh.radial_segments = 6
	pole.mesh = pole_mesh
	pole.material_override = gold
	pole.position = Vector3(-0.62, 2.55, 0.8)
	root.add_child(pole)

	var shade := MeshInstance3D.new()
	var shade_mesh := CylinderMesh.new()
	shade_mesh.top_radius = 0.04
	shade_mesh.bottom_radius = 0.85
	shade_mesh.height = 0.22
	shade_mesh.radial_segments = 16
	shade.mesh = shade_mesh
	shade.material_override = gold
	shade.position = Vector3(-0.62, 3.75, 0.8)
	root.add_child(shade)

	return root


static func _wheel(root: Node3D, pos: Vector3, wood: StandardMaterial3D, gold: StandardMaterial3D) -> void:
	var rim := MeshInstance3D.new()
	var cyl := CylinderMesh.new()
	cyl.top_radius = 0.62
	cyl.bottom_radius = 0.62
	cyl.height = 0.10
	cyl.radial_segments = 20
	rim.mesh = cyl
	rim.material_override = wood
	rim.position = pos
	rim.rotation_degrees = Vector3(0, 0, 90)
	root.add_child(rim)

	var hub := MeshInstance3D.new()
	var hub_mesh := CylinderMesh.new()
	hub_mesh.top_radius = 0.13
	hub_mesh.bottom_radius = 0.13
	hub_mesh.height = 0.18
	hub_mesh.radial_segments = 10
	hub.mesh = hub_mesh
	hub.material_override = gold
	hub.position = pos
	hub.rotation_degrees = Vector3(0, 0, 90)
	root.add_child(hub)

	for i in range(8):
		var spoke := MeshInstance3D.new()
		var mesh := BoxMesh.new()
		mesh.size = Vector3(0.05, 0.56, 0.05)
		spoke.mesh = mesh
		spoke.material_override = wood
		var angle := TAU * float(i) / 8.0
		spoke.position = pos + Vector3(0, cos(angle) * 0.28, sin(angle) * 0.28)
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
	# Barrel of the body, lying along Z.
	var body := MeshInstance3D.new()
	var capsule := CapsuleMesh.new()
	capsule.radius = 0.34
	capsule.height = 1.55
	body.mesh = capsule
	body.material_override = mat
	body.position = pos + Vector3(0, 1.15, 0)
	body.rotation_degrees = Vector3(90, 0, 0)
	root.add_child(body)

	# Chest, slightly thicker at the front.
	var chest := MeshInstance3D.new()
	var chest_mesh := SphereMesh.new()
	chest_mesh.radius = 0.36
	chest_mesh.height = 0.72
	chest.mesh = chest_mesh
	chest.material_override = mat
	chest.position = pos + Vector3(0, 1.18, -0.62)
	root.add_child(chest)

	# Neck leaning forward and up (negative X rotation tilts the top toward -Z).
	var neck := MeshInstance3D.new()
	var neck_cap := CapsuleMesh.new()
	neck_cap.radius = 0.15
	neck_cap.height = 0.92
	neck.mesh = neck_cap
	neck.material_override = mat
	neck.position = pos + Vector3(0, 1.72, -0.72)
	neck.rotation_degrees = Vector3(-38, 0, 0)
	root.add_child(neck)

	# Head at the top of the neck.
	var head := MeshInstance3D.new()
	var head_mesh := BoxMesh.new()
	head_mesh.size = Vector3(0.20, 0.24, 0.50)
	head.mesh = head_mesh
	head.material_override = mat
	head.position = pos + Vector3(0, 2.06, -1.04)
	head.rotation_degrees = Vector3(-12, 0, 0)
	root.add_child(head)

	for dx in [-0.08, 0.08]:
		var ear := MeshInstance3D.new()
		var ear_mesh := BoxMesh.new()
		ear_mesh.size = Vector3(0.05, 0.16, 0.05)
		ear.mesh = ear_mesh
		ear.material_override = dark
		ear.position = pos + Vector3(dx, 2.18, -0.90)
		root.add_child(ear)

	# Tail.
	var tail := MeshInstance3D.new()
	var tail_mesh := CylinderMesh.new()
	tail_mesh.top_radius = 0.04
	tail_mesh.bottom_radius = 0.11
	tail_mesh.height = 0.75
	tail_mesh.radial_segments = 6
	tail.mesh = tail_mesh
	tail.material_override = dark
	tail.position = pos + Vector3(0, 1.02, 0.86)
	tail.rotation_degrees = Vector3(-28, 0, 0)
	root.add_child(tail)

	for dx in [-0.19, 0.19]:
		for dz in [-0.58, 0.58]:
			var leg := MeshInstance3D.new()
			var leg_mesh := CylinderMesh.new()
			leg_mesh.top_radius = 0.075
			leg_mesh.bottom_radius = 0.095
			leg_mesh.height = 0.92
			leg_mesh.radial_segments = 6
			leg.mesh = leg_mesh
			leg.material_override = mat
			leg.position = pos + Vector3(dx, 0.46, dz)
			root.add_child(leg)


static func _box(root: Node3D, size: Vector3, pos: Vector3, mat: StandardMaterial3D) -> void:
	var node := MeshInstance3D.new()
	var mesh := BoxMesh.new()
	mesh.size = size
	node.mesh = mesh
	node.material_override = mat
	node.position = pos
	root.add_child(node)
