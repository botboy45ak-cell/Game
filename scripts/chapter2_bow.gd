extends "res://scripts/chapter2_archery.gd"

## Chapter 2, seen from Arjuna's own eyes: a wooden bow and an arrow sit at the
## lower right of the screen, the string pulls back as you draw and snaps forward
## when you let go. Everything else comes from chapter2_archery.gd.

const BOW_UP := 0.17      # half the height of the bow, in metres
const BOW_CURVE := 0.08   # how far the limbs bend away from the string
const LIMB_SEGMENTS := 6
const REST_NOCK := 0.0    # the string at rest, in bow space
const PULL_NOCK := 0.10   # how far the string comes back at full draw
const ARROW_LEN := 0.30   # how much of the arrow shows past the bow

var bow_root: Node3D
var string_top: MeshInstance3D
var string_bottom: MeshInstance3D
var arrow_shaft: MeshInstance3D
var nock_z := REST_NOCK


func _ready() -> void:
	super()
	_build_first_person_bow()


func _process(delta: float) -> void:
	super(delta)
	_update_bow()


func _build_first_person_bow() -> void:
	bow_root = Node3D.new()
	cam.add_child(bow_root)
	bow_root.position = Vector3(0.30, -0.24, -0.50)

	var wood := StandardMaterial3D.new()
	wood.albedo_color = Color(0.28, 0.18, 0.11)
	wood.roughness = 0.7
	var string_mat := StandardMaterial3D.new()
	string_mat.albedo_color = Color(0.95, 0.93, 0.86)
	string_mat.emission_enabled = true
	string_mat.emission = Color(0.12, 0.11, 0.09)

	# The limbs: short sticks along a gentle arc, thicker near the grip.
	var points: Array[Vector3] = []
	for i in range(LIMB_SEGMENTS + 1):
		var t := float(i) / float(LIMB_SEGMENTS) * 2.0 - 1.0
		points.append(Vector3(0.0, BOW_UP * t, -BOW_CURVE * (1.0 - t * t)))
	for i in range(LIMB_SEGMENTS):
		var a := points[i]
		var b := points[i + 1]
		var near_grip := absf((a.y + b.y) * 0.5) < BOW_UP * 0.34
		var limb := _stick(wood, 0.009 if near_grip else 0.006)
		bow_root.add_child(limb)
		_place_stick(limb, a, b)

	# The grip in the middle of the bow.
	var grip := _stick(wood, 0.013)
	bow_root.add_child(grip)
	_place_stick(grip, Vector3(0.0, -0.04, -BOW_CURVE * 0.9), Vector3(0.0, 0.04, -BOW_CURVE * 0.9))

	# The string, in two halves that meet at the nock.
	string_top = _stick(string_mat, 0.0025)
	string_bottom = _stick(string_mat, 0.0025)
	bow_root.add_child(string_top)
	bow_root.add_child(string_bottom)

	# The arrow lying on the string, pointing down the field.
	arrow_shaft = _stick(wood, 0.0035)
	bow_root.add_child(arrow_shaft)
	_update_bow()


func _update_bow() -> void:
	if bow_root == null:
		return
	var tip_top := Vector3(0.0, BOW_UP, 0.0)
	var tip_bottom := Vector3(0.0, -BOW_UP, 0.0)
	nock_z = lerpf(nock_z, REST_NOCK + PULL_NOCK * draw, 0.35)
	var nock := Vector3(0.0, 0.0, nock_z)
	_place_stick(string_top, tip_top, nock)
	_place_stick(string_bottom, tip_bottom, nock)
	_place_stick(arrow_shaft, nock, nock + Vector3(0.0, 0.0, -ARROW_LEN))
	# The whole bow comes up a little as the draw builds.
	bow_root.rotation_degrees = Vector3(-2.0 * draw, 0.0, -1.5 * draw)


func _stick(mat: StandardMaterial3D, radius: float) -> MeshInstance3D:
	var node := MeshInstance3D.new()
	var mesh := CylinderMesh.new()
	mesh.top_radius = radius
	mesh.bottom_radius = radius
	mesh.height = 1.0
	mesh.radial_segments = 6
	node.mesh = mesh
	node.material_override = mat
	return node


# A one-metre stick placed between two points: scale it to the span first, then
# turn it, then move it to the middle of the span.
func _place_stick(node: MeshInstance3D, a: Vector3, b: Vector3) -> void:
	var span := b - a
	var length := span.length()
	if length < 0.0001:
		node.visible = false
		return
	node.visible = true
	var turn := Basis(Quaternion(Vector3.UP, span.normalized()))
	var stretch := Basis.from_scale(Vector3(1.0, length, 1.0))
	node.transform = Transform3D(turn * stretch, (a + b) * 0.5)
