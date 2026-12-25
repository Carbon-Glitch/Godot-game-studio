extends SceneTree
## Consumes prepared PNGs only. Does not change gameplay, collisions or existing themes.
func _initialize() -> void:
	call_deferred("build_resources")

func build_resources() -> void:
	var args := OS.get_cmdline_user_args()
	var base := ""
	for i in range(args.size() - 1):
		if args[i] == "--bundle": base = args[i + 1]
	if base.is_empty():
		push_error("Missing --bundle")
		quit(1)
		return
	var index: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(base + "/asset-index.json"))
	var theme := Theme.new()
	var records: Array = []
	var problems: Array = []
	for item: Dictionary in index.assets:
		var id: String = item.id
		var prefix := base + "/" + id + "/"
		var node: Node2D
		if item.kind == "sprite":
			var atlas := load(base + "/" + item.sheet) as Texture2D
			if atlas == null:
				problems.append(id + ": atlas unavailable")
				continue
			var frames := SpriteFrames.new()
			frames.clear_all()
			for anim: String in item.animations:
				frames.add_animation(anim)
				frames.set_animation_speed(anim, 1.0)
				frames.set_animation_loop(anim, item.animations[anim].loop)
				for n in item.animations[anim].frames:
					var rect: Array = item.regions[int(n)]
					var texture := AtlasTexture.new()
					texture.atlas = atlas
					texture.region = Rect2(rect[0], rect[1], rect[2], rect[3])
					texture.filter_clip = true
					frames.add_frame(anim, texture, float(item.frames[int(n)].duration_ms) / 1000.0)
			if ResourceSaver.save(frames, prefix + "sprite_frames.tres") != OK: problems.append(id + ": save SpriteFrames failed")
			var sprite := AnimatedSprite2D.new()
			sprite.name = id
			sprite.sprite_frames = frames
			sprite.centered = false
			sprite.offset = -Vector2(item.anchor[0], item.anchor[1])
			sprite.animation = item.animations.keys()[0]
			node = sprite
		elif item.kind == "texture":
			var sprite := Sprite2D.new()
			sprite.name = id
			sprite.texture = load(base + "/" + item.frames[0].file)
			sprite.centered = false
			sprite.offset = -Vector2(item.anchor[0], item.anchor[1])
			node = sprite
		else:
			var style := StyleBoxTexture.new()
			style.texture = load(base + "/" + item.frames[0].file)
			for side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
				var slot: int = [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM].find(side)
				style.set_texture_margin(side, item.margins[slot])
				style.set_content_margin(side, item.content_margins[slot])
			var mode: int = {"stretch":0,"tile":1,"tile_fit":2}[item.axis_mode]
			style.axis_stretch_horizontal = mode
			style.axis_stretch_vertical = mode
			if ResourceSaver.save(style, prefix + "stylebox.tres") != OK: problems.append(id + ": save StyleBox failed")
			for binding: Dictionary in item.theme_bindings:
				var state_style := style.duplicate() as StyleBoxTexture
				var tint: Array = binding.get("modulate", [1, 1, 1, 1])
				state_style.modulate_color = Color(tint[0], tint[1], tint[2], tint[3])
				theme.set_stylebox(binding.item, binding.type, state_style)
			records.append({"id":id,"kind":item.kind,"resource":prefix + "stylebox.tres","margins":item.margins})
			continue
		node.texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST if item.filter == "nearest" else CanvasItem.TEXTURE_FILTER_LINEAR
		var packed := PackedScene.new()
		if packed.pack(node) != OK or ResourceSaver.save(packed, prefix + "visual.tscn") != OK: problems.append(id + ": scene export failed")
		node.free()
		records.append({"id":id,"kind":item.kind,"scene":prefix + "visual.tscn","anchor":item.anchor})
	if ResourceSaver.save(theme, base + "/theme.tres") != OK: problems.append("Theme save failed")
	var output := {"status":"passed" if problems.is_empty() else "failed","records":records,"problems":problems,"visual":"not_measured"}
	var result := FileAccess.open(base + "/godot-result.json", FileAccess.WRITE)
	result.store_string(JSON.stringify(output, "\t"))
	quit(0 if problems.is_empty() else 1)
