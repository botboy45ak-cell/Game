extends "res://scripts/title_screen.gd"

## Title screen with a chapter row, on top of the plain title.
##
## Nine small buttons under the title let a player jump straight to any chapter,
## which is how the game gets play tested without replaying the whole story.
## A tap anywhere else still starts the story the way the base screen does.

const CHAPTER_BUTTONS := 9


func _ready() -> void:
	super()
	_build_chapter_row()


func _build_chapter_row() -> void:
	var layer := CanvasLayer.new()
	layer.layer = 3
	add_child(layer)

	var row := HBoxContainer.new()
	row.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	row.offset_left = -330.0
	row.offset_right = 330.0
	row.offset_top = -170.0
	row.offset_bottom = -110.0
	row.add_theme_constant_override("separation", 10)
	layer.add_child(row)

	for i in range(CHAPTER_BUTTONS):
		var pick := Button.new()
		pick.text = str(i)
		pick.custom_minimum_size = Vector2(64.0, 60.0)
		pick.add_theme_font_size_override("font_size", 26)
		pick.tooltip_text = "Chapter %d" % i
		pick.pressed.connect(_jump_to.bind(i))
		row.add_child(pick)

	var caption := Label.new()
	caption.text = "jump to a chapter"
	caption.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	caption.add_theme_font_size_override("font_size", 22)
	caption.add_theme_color_override("font_color", Color(0.93, 0.86, 0.72))
	caption.add_theme_color_override("font_outline_color", Color(0.08, 0.06, 0.04))
	caption.add_theme_constant_override("outline_size", 6)
	caption.anchor_left = 0.0
	caption.anchor_right = 1.0
	caption.anchor_top = 1.0
	caption.anchor_bottom = 1.0
	caption.offset_top = -212.0
	caption.offset_bottom = -174.0
	layer.add_child(caption)


## Writes the chapter into the save, so the runner opens there.
func _jump_to(index: int) -> void:
	if started:
		return
	started = true
	var file := FileAccess.open("user://progress.json", FileAccess.WRITE)
	if file != null:
		file.store_string(JSON.stringify({"index": index, "path": {"duty": 0, "devotion": 0, "knowledge": 0}}))
		file.close()
	get_tree().change_scene_to_file(STORY_SCENE)
