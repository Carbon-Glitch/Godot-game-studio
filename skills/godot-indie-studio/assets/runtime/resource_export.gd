extends SceneTree
## Read project Resource data through the real engine; do not hand-copy balance numbers.
var output_path: String = ""
var resource_path: String = ""
var seen: Dictionary = {}

func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	for i: int in range(args.size() - 1):
		if args[i] == "--result": output_path = args[i + 1]
		if args[i] == "--resource": resource_path = args[i + 1]
	call_deferred("export_data")

func encode(value: Variant, depth: int = 0) -> Variant:
	if depth > 12: return {"truncated": true}
	if value is Vector2: return {"x": value.x, "y": value.y}
	if value is Vector3: return {"x": value.x, "y": value.y, "z": value.z}
	if value is Color: return value.to_html(true)
	if value is Resource:
		var id: int = value.get_instance_id()
		if seen.has(id): return {"resource_path": value.resource_path, "reference": true}
		seen[id] = true
		var data: Dictionary = {}
		for property: Dictionary in value.get_property_list():
			var name: String = str(property.name)
			if name in ["script", "resource_local_to_scene", "resource_name", "resource_path"]: continue
			if (int(property.usage) & PROPERTY_USAGE_SCRIPT_VARIABLE) != 0 and (int(property.usage) & PROPERTY_USAGE_STORAGE) != 0:
				data[name] = encode(value.get(name), depth + 1)
		return data
	if value is Dictionary:
		var data: Dictionary = {}
		for key: Variant in value: data[str(key)] = encode(value[key], depth + 1)
		return data
	if value is Array or value is PackedStringArray or value is PackedFloat32Array or value is PackedInt32Array:
		var data: Array = []
		for item: Variant in value: data.append(encode(item, depth + 1))
		return data
	if value is Object: return {"unsupported_object": value.get_class()}
	return value

func export_data() -> void:
	var payload: Dictionary
	var code: int = 0
	if resource_path.is_empty() or not ResourceLoader.exists(resource_path):
		payload = {"status": "unavailable", "reason": "Resource missing", "resource": resource_path}
		code = 3
	else:
		var resource: Resource = ResourceLoader.load(resource_path)
		if resource == null:
			payload = {"status": "failed", "reason": "Resource failed to load", "resource": resource_path}
			code = 1
		else: payload = {"status": "passed", "resource": resource_path, "data": encode(resource)}
	if not output_path.is_empty():
		var file := FileAccess.open(output_path, FileAccess.WRITE)
		if file: file.store_string(JSON.stringify(payload, "  "))
	print("STUDIO_RESOURCE: " + JSON.stringify(payload))
	quit(code)
