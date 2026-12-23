# SimpCo:De :D

**Simple coding, with a smile.**

SimpCode is an experimental, beginner-friendly game scripting translator. Write a short SimpCode script, choose a target, and generate starter code for a game engine or Python simulation.

> **Alpha 0.3:** This is an early prototype, not a complete programming language or game engine. Generated Unity and Godot scripts still need to be tested in their respective editors.

## Supported outputs

- **Unity C#**: Generates a `SimpCodePlayer` component for a 3D GameObject.
- **Godot GDScript**: Generates a script intended for a Godot 4 `CharacterBody3D`.
- **Python (simulation)**: Generates a small non-graphical movement/health/inventory simulation, not a 3D game.

## Getting started

1. Install Python 3 with Tkinter support.
2. Download `SimpCoDe_Alpha_0_3.py` from this repository.
3. Run it with Python, or open it in IDLE and press **F5**.
4. Write SimpCode in the left editor.
5. Select **Unity C#**, **Godot GDScript**, or **Python (simulation)** from the dropdown.
6. Click **Translate**.
7. Use **Copy output** or **Export code** to save the result.

No third-party Python packages are required for the translator itself.

## Example SimpCode

```text
# Player settings
create-variable healthbar
set healthbar = 100
create-inventory player slots 20

# Movement
if event/w = true than move dir forward until stop at pace "4mps"
if event/s = true than move dir backwards until stop at pace "4mps"
if event/a = true than move dir left until stop at pace "4mps"
if event/d = true than move dir right until stop at pace "4mps"

# Jump and combat
if event/space = true than jump at pace "5mps"
if event/click = true than attack enemy damage 20
set attack.cooldown = 0.5
set attack.range = 2

print "Welcome to SimpCode!"
```

## Currently recognized commands

| Feature | Example |
| --- | --- |
| Create health variable | `create-variable healthbar` |
| Set starting health | `set healthbar = 100` |
| Set inventory capacity | `create-inventory player slots 20` |
| Move on W/A/S/D | `if event/w = true than move dir forward until stop at pace "4mps"` |
| Jump | `if event/space = true than jump at pace "5mps"` |
| Attack | `if event/click = true than attack enemy damage 20` |
| Attack cooldown | `set attack.cooldown = 0.5` |
| Attack range | `set attack.range = 2` |
| Startup message | `print "Hello!"` or `say "Hello!"` |

Commands must match the supported syntax. Unsupported instructions produce an error that includes the source line number.

## Using generated code

### Unity C#

Export the code as **`SimpCodePlayer.cs`** and add it to a Unity project. Attach the component to a GameObject. The generated component uses a `CharacterController` and Unity's **legacy Input Manager**. Configure a scene, colliders, and targets as needed. The code has **not been verified by compiling it in Unity**.

### Godot GDScript

Export the code as **`simpcode_player.gd`** and attach it to a Godot 4 `CharacterBody3D`. Set up a collision shape, floor, and any required scene objects. The code has **not been verified by running it in Godot**.

### Python simulation

Export as **`simpcode_sim.py`** and run it with Python. This output simulates basic values and 2D movement; it does not provide interactive keyboard controls, a 3D viewport, or complete jump/combat gameplay.

## Current limitations

- Only a small set of commands is supported; this is **not** a general-purpose C#/GDScript/Python translator.
- Generated game code needs engine setup and testing.
- Inventory support is basic; no full item/equipment UI.
- No full animation, audio, networking, or obstacle-aware pathfinding systems.
- The Python output is a simulation, not a playable 3D game.
- The interface is an early Tkinter desktop prototype.

## Project direction

The long-term goal is to make game scripting more approachable while supporting multiple engines. Future versions may expand the parser, gameplay features, error messages, and target integrations.

## Contributing and licensing

This is an experimental project. Before accepting outside contributions or distributing under an open-source license, the maintainers should add contribution guidelines and an explicit `LICENSE` file. **No open-source license is declared by this README.**

The current prototype was developed with AI coding assistance; it does **not** use an AI model or online AI service at runtime.

---

**SimpCode** is the project name. **SimpCo:De** is the stylized wordmark, with `:D` as its smiley face.
