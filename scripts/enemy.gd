class_name Enemy
extends CharacterBody3D

## Ice-touched raider. Chases the player and strikes when close.

signal died(enemy: Enemy)

const SPEED := 3.2
const CHASE_RANGE := 18.0
const ATTACK_RANGE := 2.0
const DAMAGE := 8
const ATTACK_COOLDOWN := 1.4

var health := 40
var target: Node3D
var cooldown := 0.0
var flash := 0.0
var mat: StandardMaterial3D


func _ready() -> void:
	add_to_group("enemies")
	var col := CollisionShape3D.new()
	var cap := CapsuleShape3D.new()
	cap.radius = 0.45
	cap.height = 1.8
	col.shape = cap
	col.position.y = 0.9
	add_child(col)

	var mesh_inst := MeshInstance3D.new()
	var cap_mesh := CapsuleMesh.new()
	cap_mesh.radius = 0.45
	cap_mesh.height = 1.8
	mesh_inst.mesh = cap_mesh
	mesh_inst.position.y = 0.9
	mat = StandardMaterial3D.new()
	mat.albedo_color = Color(0.45, 0.12, 0.1)
	mat.roughness = 0.6
	mesh_inst.material_override = mat
	add_child(mesh_inst)


func _physics_process(delta: float) -> void:
	cooldown = max(0.0, cooldown - delta)
	if not is_on_floor():
		velocity.y -= 22.0 * delta

	if target != null and is_instance_valid(target):
		var to_target := target.global_position - global_position
		to_target.y = 0.0
		var dist := to_target.length()
		if dist < CHASE_RANGE and dist > 0.01:
			var dir := to_target.normalized()
			if dist > ATTACK_RANGE:
				velocity.x = dir.x * SPEED
				velocity.z = dir.z * SPEED
				look_at(global_position + dir, Vector3.UP)
			else:
				velocity.x = 0.0
				velocity.z = 0.0
				if cooldown <= 0.0:
					cooldown = ATTACK_COOLDOWN
					if target.has_method("take_damage"):
						target.take_damage(DAMAGE)
		else:
			velocity.x = 0.0
			velocity.z = 0.0
	else:
		velocity.x = 0.0
		velocity.z = 0.0

	move_and_slide()

	if flash > 0.0:
		flash -= delta
		mat.emission_enabled = true
		mat.emission = Color(1.0, 0.8, 0.6)
	else:
		mat.emission_enabled = false


func take_hit(amount: int, from_dir: Vector3) -> void:
	health -= amount
	flash = 0.12
	velocity += Vector3(from_dir.x * 6.0, 3.0, from_dir.z * 6.0)
	if health <= 0:
		died.emit(self)
		queue_free()
