extends Node3D

## Builds the world in code: sky, sun, fog, ruins, ember orbs, enemies, and the hero.

const WORLD_HALF := 55.0
const ORB_COUNT := 14
const ENEMY_MAX := 6

const STORY := {
	1: "Lira: The frost spreads a little farther each night. We must restore the Ember Crown.",
	3: "Ash: My blade remembers the forge. Its fire answers you, Lira.",
	6: "Lira: The ruins still hold embers. Keep going, we are close.",
}

var player: Player
var hud: Hud
var touch: TouchControls
var score := 0
var orbs_collected := 0


func _ready() -> void:
	randomize()
	_setup_input()
	_build_environment()
	_build_world()

	player = Player.new()
	player.position = Vector3(0, 0.5, 0)
	add_child(player)
	player.health_changed.connect(_on_health_changed)
	player.died.connect(_on_player_died)

	hud = Hud.new()
	add_child(hud)
	touch = TouchControls.new()
	add_child(touch)

	for i in range(ORB_COUNT):
		_spawn_orb(_random_point(8.0))
	for i in range(4):
		_spawn_enemy()

	var timer := Timer.new()
	timer.wait_time = 6.0
	timer.autostart = true
	timer.timeout.connect(_maybe_spawn_enemy)
	add_child(timer)

	hud.set_health(player.health, player.max_health)
	hud.set_info(score, player.power, orbs_collected, ORB_COUNT)
	hud.show_story("Ash, a wandering blade-smith, and his apprentice Lira must find the Ember Crown before the frost consumes the land. Collect the ember orbs to grow stronger. Drag to look around.", 12.0)


func _setup_input() -> void:
	_add_action("move_left", [KEY_A, KEY_LEFT])
	_add_action("move_right", [KEY_D, KEY_RIGHT])
	_add_action("move_forward", [KEY_W, KEY_UP])
	_add_action("move_back", [KEY_S, KEY_DOWN])
	_add_action("jump", [KEY_SPACE])
	_add_action("attack", [KEY_J, KEY_ENTER])


func _add_action(action: String, keys: Array) -> void:
	if not InputMap.has_action(action):
		InputMap.add_action(action)
	for k in keys:
		var ev := InputEventKey.new()
		ev.physical_keycode = k
		InputMap.action_add_event(action, ev)


func _build_environment() -> void:
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.22, 0.42, 0.78)
	sky_mat.sky_horizon_color = Color(0.85, 0.72, 0.6)
	sky_mat.ground_horizon_color = Color(0.5, 0.44, 0.38)
	sky_mat.ground_bottom_color = Color(0.14, 0.13, 0.12)
	var sky := Sky.new()
	sky.sky_material = sky_mat

	var env := Environment.new()
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.8
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = true
	env.glow_intensity = 0.6
	env.glow_bloom = 0.1
	env.fog_enabled = true
	env.fog_light_color = Color(0.85, 0.72, 0.6)
	env.fog_density = 0.006

	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)

	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-50, -35, 0)
	sun.light_energy = 1.6
	sun.light_color = Color(1.0, 0.92, 0.8)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 80.0
	add_child(sun)


func _build_world() -> void:
	# Ground
	var ground := StaticBody3D.new()
	var ground_mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = Vector3(WORLD_HALF * 2.0, 1.0, WORLD_HALF * 2.0)
	ground_mesh.mesh = box
	ground_mesh.position = Vector3(0, -0.5, 0)
	ground_mesh.material_override = _mat(Color(0.33, 0.4, 0.26), 0.95)
	ground.add_child(ground_mesh)
	var ground_col := CollisionShape3D.new()
	var ground_shape := BoxShape3D.new()
	ground_shape.size = box.size
	ground_col.shape = ground_shape
	ground_col.position = Vector3(0, -0.5, 0)
	ground.add_child(ground_col)
	add_child(ground)

	# Ancient ruins to climb and hide behind
	for i in range(14):
		var size := Vector3(randf_range(2.0, 4.0), randf_range(1.0, 4.5), randf_range(2.0, 4.0))
		_add_block(_random_point(12.0), size, Color(0.5, 0.47, 0.42))


func _add_block(pos: Vector3, size: Vector3, color: Color) -> void:
	var body := StaticBody3D.new()
	body.position = pos + Vector3(0, size.y * 0.5, 0)
	var mesh := MeshInstance3D.new()
	var box := BoxMesh.new()
	box.size = size
	mesh.mesh = box
	mesh.material_override = _mat(color, 0.8)
	body.add_child(mesh)
	var col := CollisionShape3D.new()
	var shape := BoxShape3D.new()
	shape.size = size
	col.shape = shape
	body.add_child(col)
	add_child(body)


func _spawn_orb(pos: Vector3) -> void:
	var area := Area3D.new()
	area.position = pos + Vector3(0, 1.2, 0)
	var col := CollisionShape3D.new()
	var sh := SphereShape3D.new()
	sh.radius = 0.6
	col.shape = sh
	area.add_child(col)
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.35
	sm.height = 0.7
	mi.mesh = sm
	mi.material_override = _mat(Color(1.0, 0.7, 0.2), 0.3, true)
	area.add_child(mi)
	area.body_entered.connect(_on_orb_body.bind(area))
	add_child(area)


func _on_orb_body(body: Node3D, orb: Area3D) -> void:
	if not (body is Player) or orb.is_queued_for_deletion():
		return
	orb.set_deferred("monitoring", false)
	orb.queue_free()
	orbs_collected += 1
	score += 10
	var power := player.gain_power()
	hud.set_info(score, power, orbs_collected, ORB_COUNT)
	hud.show_message("Ember gained! Power %d" % power, 2.0)
	if STORY.has(power):
		hud.show_story(STORY[power], 8.0)
	if orbs_collected == ORB_COUNT:
		hud.show_message("The Ember Crown is restored! Chapter 1 complete.", 6.0)


func _spawn_enemy() -> void:
	var e := Enemy.new()
	e.position = _random_point(14.0)
	e.target = player
	e.died.connect(_on_enemy_died)
	add_child(e)


func _maybe_spawn_enemy() -> void:
	if get_tree().get_nodes_in_group("enemies").size() < ENEMY_MAX:
		_spawn_enemy()


func _on_enemy_died(_e: Enemy) -> void:
	score += 50
	hud.set_info(score, player.power, orbs_collected, ORB_COUNT)


func _on_health_changed(current: int, maximum: int) -> void:
	hud.set_health(current, maximum)


func _on_player_died() -> void:
	hud.show_message("Ash has fallen... rising again", 2.5)
	get_tree().create_timer(2.5).timeout.connect(func() -> void: get_tree().reload_current_scene())


func _random_point(min_dist: float) -> Vector3:
	for _i in range(30):
		var p := Vector3(randf_range(-WORLD_HALF + 4.0, WORLD_HALF - 4.0), 0.0, randf_range(-WORLD_HALF + 4.0, WORLD_HALF - 4.0))
		if Vector2(p.x, p.z).length() > min_dist:
			return p
	return Vector3(min_dist + 5.0, 0.0, 0.0)


func _mat(color: Color, rough: float, glow: bool = false) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = color
	m.roughness = rough
	if glow:
		m.emission_enabled = true
		m.emission = color
		m.emission_energy_multiplier = 2.5
	return m
