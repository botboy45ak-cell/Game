extends RefCounted

## Small procedural sounds, built in code so the game needs no audio files.
## A bow release is a short falling tone with a wood click; a hit is a lower
## thud with a little noise. Each call makes a player, plays it and frees it.

const RATE := 22050


static func play(kind: String, parent: Node, volume_db: float = 0.0) -> void:
	if parent == null or not parent.is_inside_tree():
		return
	var stream := build(kind)
	if stream == null:
		return
	var player := AudioStreamPlayer.new()
	player.stream = stream
	player.volume_db = volume_db
	parent.add_child(player)
	player.finished.connect(player.queue_free)
	player.play()


static func build(kind: String) -> AudioStreamWAV:
	match kind:
		"bow":
			# A short twang: the pitch falls, a click at the start.
			return _sweep(0.20, 620.0, 210.0, 0.35, 0.55)
		"hit":
			# A body thud: low, fast decay, some dirt.
			return _sweep(0.26, 180.0, 70.0, 0.55, 1.0)
		"draw":
			return _sweep(0.35, 90.0, 130.0, 0.35, 0.25)
		"win":
			return _sweep(0.6, 320.0, 640.0, 0.15, 0.35)
	return null


# A falling or rising tone with a noise skirt and a linear fade out.
static func _sweep(duration: float, from_hz: float, to_hz: float, noise: float, loudness: float) -> AudioStreamWAV:
	var count := int(RATE * duration)
	var data := PackedByteArray()
	data.resize(count * 2)
	var phase := 0.0
	var rng := RandomNumberGenerator.new()
	rng.seed = 7
	for i in count:
		var t := float(i) / float(count)
		var hz: float = lerpf(from_hz, to_hz, t)
		phase += TAU * hz / float(RATE)
		var tone := sin(phase)
		var grit := rng.randf_range(-1.0, 1.0) * noise
		var env: float = pow(1.0 - t, 1.8) * loudness
		var value: float = clampf((tone * (1.0 - noise) + grit) * env, -1.0, 1.0)
		var sample := int(value * 32767.0)
		data[i * 2] = sample & 0xFF
		data[i * 2 + 1] = (sample >> 8) & 0xFF
	var stream := AudioStreamWAV.new()
	stream.format = AudioStreamWAV.FORMAT_16_BITS
	stream.mix_rate = RATE
	stream.stereo = false
	stream.data = data
	return stream
