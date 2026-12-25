extends SceneTree
## Real-scene, real-input functional probe. Headless output is not visual evidence.

var output_path: String = ""
var scenario_path: String = ""
var scenario: Dictionary = {}
var observations: Array = []
var assertions: Array = []
var held: Dictionary = {}
var input_count: int = 0

func _initialize() -> void:
	var args: PackedStringArray = OS.get_cmdline_user_args()
	for i: int in range(args.size() - 1):
		if args[i] == "--result": output_path = args[i + 1]
		if args[i] == "--scenario": scenario_path = args[i + 1]
	call_deferred("run_probe")

func finish(status: String, reason: String = "") -> void:
	for action: String in held:
		var event := InputEventAction.new()
		event.action = action
		event.pressed = false
		Input.parse_input_event(event)
	var payload := {"status": status, "reason": reason, "observations": observations, "assertions": assertions, "input_events": input_count, "visual": "not_measured", "fun": "not_measured"}
	if not output_path.is_empty():
		var file := FileAccess.open(output_path, FileAccess.WRITE)
		if file: file.store_string(JSON.stringify(payload, "  "))
	print("STUDIO_RESULT: " + JSON.stringify(payload))
	quit({"passed": 0, "failed": 1, "skipped": 2, "unavailable": 3}.get(status, 1))

func clean(value: Variant) -> Variant:
	if value is Vector2: return {"x": value.x, "y": value.y}
	if value is Vector3: return {"x": value.x, "y": value.y, "z": value.z}
	if value is Dictionary:
		var out: Dictionary = {}
		for key: Variant in value: out[str(key)] = clean(value[key])
		return out
	if value is Array:
		var out: Array = []
		for entry: Variant in value: out.append(clean(entry))
		return out
	if value is Object: return str(value)
	return value

func lookup(state: Dictionary, path: String) -> Dictionary:
	var value: Variant = state
	for key: String in path.split("."):
		if value is Dictionary and value.has(key): value = value[key]
		elif value is Array and key.is_valid_int() and int(key) >= 0 and int(key) < value.size(): value = value[int(key)]
		else: return {"found": false, "value": null}
	return {"found": true, "value": value}

func evaluate(state: Dictionary, rule: Dictionary, frame: int) -> void:
	var found := lookup(state, str(rule.get("path", "")))
	var actual: Variant = found.value
	var expected: Variant = rule.get("value")
	var op: String = str(rule.get("op", "eq"))
	var passed: bool = false
	if found.found:
		match op:
			"eq": passed = actual == expected
			"ne": passed = actual != expected
			"gt", "gte", "lt", "lte", "approx":
				if (actual is float or actual is int) and (expected is float or expected is int):
					match op:
						"gt": passed = actual > expected
						"gte": passed = actual >= expected
						"lt": passed = actual < expected
						"lte": passed = actual <= expected
						"approx": passed = absf(float(actual) - float(expected)) <= float(rule.get("tolerance", 0.001))
			"contains":
				if actual is Array or actual is Dictionary or actual is String: passed = expected in actual
	assertions.append({"frame": frame, "path": rule.get("path"), "op": op, "expected": expected, "actual": actual, "path_found": found.found, "passed": passed})

func apply_event(event: Dictionary) -> bool:
	if event.has("action"):
		var action: String = str(event.action)
		if not InputMap.has_action(action): return false
		var pressed: bool = bool(event.get("pressed", true))
		var input := InputEventAction.new()
		input.action = action
		input.pressed = pressed
		input.strength = float(event.get("strength", 1.0 if pressed else 0.0))
		Input.parse_input_event(input)
		if pressed: held[action] = true
		else: held.erase(action)
	elif event.has("mouse_position"):
		var motion := InputEventMouseMotion.new()
		var coordinates: Array = event.mouse_position
		motion.position = Vector2(float(coordinates[0]), float(coordinates[1]))
		motion.global_position = motion.position
		Input.parse_input_event(motion)
	elif event.has("mouse_button"):
		var button := InputEventMouseButton.new()
		button.button_index = MOUSE_BUTTON_LEFT if str(event.mouse_button) == "left" else MOUSE_BUTTON_RIGHT
		button.position = root.get_mouse_position()
		button.pressed = bool(event.get("pressed", true))
		Input.parse_input_event(button)
	else: return false
	input_count += 1
	return true

func run_probe() -> void:
	if scenario_path.is_empty() or not FileAccess.file_exists(scenario_path):
		finish("unavailable", "Scenario file missing")
		return
	var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(scenario_path))
	if not parsed is Dictionary:
		finish("failed", "Scenario must be a JSON object")
		return
	scenario = parsed
	var rules: Array = scenario.get("assertions", [])
	if rules.is_empty():
		finish("skipped", "No assertions supplied; no functional success claimed")
		return
	var total: int = int(scenario.get("frames", 120))
	if total < 1 or total > 36000:
		finish("failed", "frames must be between 1 and 36000")
		return
	if int(scenario.get("sample_every", 30)) < 1:
		finish("failed", "sample_every must be positive")
		return
	seed(int(scenario.get("seed", 1)))
	var scene: String = str(scenario.get("scene", ProjectSettings.get_setting("application/run/main_scene", "")))
	if scene.is_empty() or change_scene_to_file(scene) != OK:
		finish("unavailable", "Main scene could not be loaded")
		return
	await process_frame
	await process_frame
	if current_scene == null or not current_scene.has_method("studio_probe_snapshot"):
		finish("skipped", "Project must implement studio_probe_snapshot() on its main scene")
		return
	var events: Array = scenario.get("events", [])
	for frame: int in range(total + 1):
		for event: Dictionary in events:
			if int(event.get("frame", -1)) == frame and not apply_event(event):
				finish("failed", "Unknown action or invalid input event: " + JSON.stringify(event))
				return
		await physics_frame
		await process_frame
		var sample: Variant = current_scene.call("studio_probe_snapshot")
		if not sample is Dictionary:
			finish("failed", "Snapshot method did not return a Dictionary")
			return
		var state: Dictionary = clean(sample)
		var needed: bool = frame == 0 or frame == total or frame % int(scenario.get("sample_every", 30)) == 0
		for rule: Dictionary in rules:
			if int(rule.get("frame", total)) == frame:
				evaluate(state, rule, frame)
				needed = true
		if needed: observations.append({"frame": frame, "state": state})
	if assertions.size() != rules.size():
		finish("failed", "Some assertions were outside the executed frame range")
		return
	for verdict: Dictionary in assertions:
		if not verdict.passed:
			finish("failed", "An observed state did not match the scenario")
			return
	finish("passed")
