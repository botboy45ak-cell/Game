class_name Player
extends CharacterBody3D

## Third-person hero: Ash. Moves relative to the camera, jumps, swings a sword,
## and grows stronger each time he collects an ember orb.

signal health_changed(current: int, maximum: int)
signal died

const MOVE_SPEED := 6.0
const ACCEL := 40.0
const JUMP_VELOCITY := 7.5
const GRAVITY := 22.0
const ATTACK_TIME := 0.45
const ATTACK_RANGE := 2.6
const LOOK_SENS := 0.006

var max_health := 100
var health := 100
var power := 0
var attack_damage := 20
var attack_timer := 0.0
var invuln := 0.0
var yaw := 0.0
var pitch := -0.35

var rig: Node3D
var camera: Camera3D
var model: Node3D
var sword_pivot: Node3D


func _ready() -> void:
	add_to_group("player")
	_build_collision()
	_build_model()
	_build_camera()


func _build_collision() -> void:
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.35
	cap.height = 1.8
	col.shape = cap
	col.position.y = 0.9
	add_child(col)


func _build_model() -> void:
	model = Node3D.new()
	add_child(model)

	var tunic := MeshInstance3D.new()
	var body_mesh := CapsuleMesh.new()
	body_mesh.radius = 0.35
	body_mesh.height = 1.5
	tunic.mesh = body_mesh
	tunic.position.y = 0.75
	tunic.material_override = _mat(Color(0.55, 0.52, 0.48), 0.7)
	model.add_child(tunic)

	var head := MeshInstance3D.new()
	var head_mesh := SphereMesh.new()
	head_mesh.radius = 0.22
	head_mesh.height = 0.44
	head.mesh = head_mesh
	head.position.y = 1.7
	head.material_override = _mat(Color(0.85, 0.68, 0.55), 0.5)
	model.add_child(head)

	sword_pivot = Node3D.new()
	sword_pivot.position = Vector3(0.4, 1.0, -0.2)
	model.add_child(sword_pivot)

	var blade := MeshInstance3D.new()
	var blade_mesh := BoxMesh.new()
	blade_mesh.size = Vector3(0.08, 0.1, 1.1)
	blade.mesh = blade_mesh
	blade.position = Vector3(0, 0, -0.55)
	var metal := _mat(Color(0.8, 0.8, 0.85), 0.25)
	metal.metallic = 1.0
	blade.material_override = metal
	sword_pivot.add_child(blade)


func _build_camera() -> void:
	rig = Node3D.new()
	rig.top_level = true
	add_child(rig)
	camera = Camera3D.new()
	camera.position = Vector3(0, 0, 4.5)
	camera.fov = 70.0
	camera.near = 0.05
	camera.far = 300.0
	rig.add_child(camera)
	camera.current = true
	rig.global_position = global_position + Vector3(0, 1.6, 0)


func _unhandled_input(event: InputEvent) -> void:
	# Drag with one finger (or the mouse) anywhere that is not a control to look around.
	if event is InputEventMouseMotion:
		var mm := event as InputEventMouseMotion
		if mm.button_mask != 0:
			yaw -= mm.relative.x * LOOK_SENS
			pitch = clamp(pitch - mm.relative.y * LOOK_SENS, -1.1, 0.25)


func _physics_process(delta: float) -> void:
	invuln = max(0.0, invuln - delta)
	attack_timer = max(0.0, attack_timer - delta)
	if health <= 0:
		velocity.x = 0.0
		velocity.z = 0.0
		return

	var input := Input.get_vector("move_left", "move_right", "move_forward", "move_back")
	var dir := Basis(Vector3.UP, yaw) * Vector3(input.x, 0.0, input.y)

	if is_on_floor():
		if Input.is_action_just_pressed("jump"):
			velocity.y = JUMP_VELOCITY
	else:
		velocity.y -= GRAVITY * delta

	var target_vel := dir * MOVE_SPEED
	velocity.x = move_toward(velocity.x, target_vel.x, ACCEL * delta)
	velocity.z = move_toward(velocity.z, target_vel.z, ACCEL * delta)

	if dir.length() > 0.1:
		model.rotation.y = lerp_angle(model.rotation.y, atan2(-dir.x, -dir.z), min(1.0, 12.0 * delta))

	if Input.is_action_just_pressed("attack") and attack_timer <= 0.0:
		_attack()

	if attack_timer > 0.0:
		var progress := 1.0 - attack_timer / ATTACK_TIME
		sword_pivot.rotation.x = sin(progress * PI) * -1.4
	else:
		sword_pivot.rotation.x = 0.0

	move_and_slide()


func _process(delta: float) -> void:
	var target := global_position + Vector3(0, 1.6, 0)
	rig.global_position = rig.global_position.lerp(target, min(1.0, 14.0 * delta))
	rig.rotation = Vector3(pitch, yaw, 0.0)


func _attack() -> void:
	attack_timer = ATTACK_TIME
	var forward := -model.global_transform.basis.z
	forward.y = 0.0
	forward = forward.normalized()
	for node in get_tree().get_nodes_in_group("enemies"):
		var enemy := node as Enemy
		if enemy == null or not is_instance_valid(enemy):
			continue
		var to_enemy := enemy.global_position - global_position
		to_enemy.y = 0.0
		if to_enemy.length() > 0.01 and to_enemy.length() < ATTACK_RANGE:
			if to_enemy.normalized().dot(forward) > 0.3:
				enemy.take_hit(attack_damage, to_enemy.normalized())


func take_damage(amount: int) -> void:
	if invuln > 0.0 or health <= 0:
		return
	health = max(0, health - amount)
	invuln = 0.5
	health_changed.emit(health, max_health)
	if health == 0:
		died.emit()


func gain_power() -> int:
	power += 1
	attack_damage = 20 + 5 * power
	max_health += 10
	health = min(max_health, health + 10)
	health_changed.emit(health, max_health)
	return power


func _mat(color: Color, rough: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	return m
