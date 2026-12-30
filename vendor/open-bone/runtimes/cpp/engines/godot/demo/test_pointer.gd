extends SceneTree
## Headless check of OpenBoneSprite's pointer handling:
##   godot --headless --path runtimes/cpp/engines/godot/demo -s test_pointer.gd -- <button.obone>
## Sends mouse events and touches (which Godot turns into mouse events) to the button and checks its `hover` input, plus
## a `clicked` input added here with a click listener. Exits 0 on success, 1 on failure.

const DOC := "user://test_pointer.obone"
var sprite
var failed := false

func check(what: String, hover: bool, clicked: bool) -> void:
	sprite.advance(1.0 / 60.0)
	var h = sprite.get_input("hover")
	var c = sprite.get_input("clicked")
	print(what, ": hover ", h, ", clicked ", c)
	if h != hover or c != clicked:
		failed = true
		printerr("FAIL: ", what, ": expected hover ", hover, ", clicked ", clicked)
	sprite.set_input("clicked", false)

func mouse(pressed: bool, at: Vector2) -> void:
	var e := InputEventMouseButton.new()
	e.button_index = MOUSE_BUTTON_LEFT
	e.pressed = pressed
	e.position = at
	e.global_position = at
	root.push_input(e, true)

func move(at: Vector2) -> void:
	var e := InputEventMouseMotion.new()
	e.position = at
	e.global_position = at
	root.push_input(e, true)

func touch(pressed: bool, at: Vector2, canceled := false) -> void:
	var e := InputEventScreenTouch.new()
	e.pressed = pressed
	e.canceled = canceled
	e.position = root.get_final_transform() * at
	Input.parse_input_event(e)
	Input.flush_buffered_events()

func _initialize() -> void:
	var doc: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(OS.get_cmdline_user_args()[0]))
	var machine: Dictionary = doc["stateMachines"][0]
	var slot: String = machine["listeners"][0]["slot"]
	machine["inputs"].append({"id": "in_clicked", "name": "clicked", "type": "bool", "default": false})
	machine["listeners"].append({"id": "lis_clicked", "name": "clicked", "slot": slot, "event": "click",
		"actions": [{"type": "setInput", "input": "in_clicked", "value": true}]})
	var out := FileAccess.open(DOC, FileAccess.WRITE)
	out.store_string(JSON.stringify(doc))
	out.close()

	sprite = ClassDB.instantiate("OpenBoneSprite")
	sprite.audio_enabled = false
	sprite.playing = false
	sprite.position = Vector2(300, 200)
	root.add_child(sprite)
	# Nodes get input from the first frame on.
	await process_frame
	if not sprite.load(DOC) or not sprite.use_state_machine(machine["name"]):
		printerr("FAIL: could not load the button")
		quit(1)
		return
	sprite.advance(0.0)
	Input.emulate_mouse_from_touch = true
	var on: Vector2 = sprite.to_global(sprite.get_bounds().get_center())
	var off := on + Vector2(5000, 0)

	check("start", false, false)
	touch(true, on)
	check("finger down", true, false)
	touch(false, on)
	check("finger up", false, true)
	touch(true, on)
	check("finger down again", true, false)
	touch(false, on, true)
	check("touch cancelled", false, false)
	mouse(true, on)
	mouse(false, on)
	check("mouse click", true, true)
	move(off)
	check("mouse moved off", false, false)
	move(on)
	check("mouse moved on", true, false)
	sprite.notification(Node.NOTIFICATION_WM_MOUSE_EXIT)
	check("mouse left the window", false, false)

	DirAccess.remove_absolute(DOC)
	if not failed:
		print("OK")
	quit(1 if failed else 0)
