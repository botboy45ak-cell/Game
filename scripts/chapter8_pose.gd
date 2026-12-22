extends "res://scripts/chapter8_sunset.gd"

## Chapter 8 look, on top of its own script.
##
## Both men face the camera for the last scene, so the shot is about their faces
## and not their backs. The one arrow left is a small bright shaft held at
## Arjuna's chest, tilted the way a nocked arrow sits.

const ARJUNA_SPOT := Vector3(-0.55, 0.0, -8.4)
const KRISHNA_SPOT := Vector3(1.15, 0.0, -8.8)


func _ready() -> void:
	super()
	_nock_arrow()


## Overrides the base so both men face the lens.
func build_people() -> void:
	Characters.stand(self, HERO, 1.82, ARJUNA_SPOT, 8.0)
	Characters.stand(self, KRISHNA, 1.80, KRISHNA_SPOT, -14.0)


## The one arrow left, small and bright, held at his chest.
func _nock_arrow() -> void:
	var bright := StandardMaterial3D.new()
	bright.albedo_color = Color(0.96, 0.88, 0.66)
	bright.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED

	var shaft := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = 0.012
	mesh.bottom_radius = 0.012
	mesh.height = 0.52
	shaft.mesh = mesh
	shaft.material_override = bright
	shaft.position = ARJUNA_SPOT + Vector3(0.30, 1.24, 0.30)
	shaft.rotation_degrees = Vector3(-12.0, 0.0, 28.0)
	add_child(shaft)

	var head := MeshInstance3D.new()
	var tip := CylinderMesh.new()
	tip.top_radius = 0.0
	tip.bottom_radius = 0.028
	tip.height = 0.09
	head.mesh = tip
	head.material_override = bright
	head.position = ARJUNA_SPOT + Vector3(0.42, 1.36, 0.30)
	head.rotation_degrees = Vector3(-12.0, 0.0, 28.0)
	add_child(head)
