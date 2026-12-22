extends "res://scripts/chapter8_sunset.gd"

## Chapter 8 look, on top of its own script.
##
## The two men face the camera for the last scene, so the shot is about their
## faces and not their backs. Krishna stands at Arjuna's left shoulder, and the
## last arrow sits on the string in front of them, small and bright.

const ARJUNA_SPOT := Vector3(-0.55, 0.0, -8.4)
const KRISHNA_SPOT := Vector3(1.15, 0.0, -8.8)


func _ready() -> void:
	super()
	_nock_arrow()


## Overrides the base so both men face the lens.
func build_people() -> void:
	Characters.stand(self, HERO, 1.82, ARJUNA_SPOT, 190.0)
	Characters.stand(self, KRISHNA, 1.80, KRISHNA_SPOT, 165.0)


## The one arrow left, held on the string at his chest.
func _nock_arrow() -> void:
	var shaft := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.018
	mesh.bottom_radius = 0.018
	mesh.height = 0.9
	shaft.mesh = mesh
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.94, 0.86, 0.62)
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	shaft.material_override = mat
	shaft.position = ARJUNA_SPOT + Vector3(0.34, 1.28, 0.42)
	shaft.rotation_degrees = Vector3(0.0, 0.0, 90.0)
	add_child(shaft)

	var head := MeshInstance3D.new()
	var tip := CylinderMesh.new()
	tip.top_radius = 0.0
	tip.bottom_radius = 0.045
	tip.height = 0.16
	head.mesh = tip
	head.material_override = mat
	head.position = ARJUNA_SPOT + Vector3(0.80, 1.28, 0.42)
	head.rotation_degrees = Vector3(0.0, 0.0, -90.0)
	add_child(head)
