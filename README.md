# 🔵 SimpCo:De :D

### Coding made simple, with a smile.

**SimpCode** is an experimental, beginner-friendly programming language translator designed to make programming easier to understand.

Instead of writing complicated code, you can write simple instructions and translate them into other programming languages.

Whether you're learning programming, experimenting with game development, or just curious about coding, SimpCode aims to make the process easier.

**Current Version: Alpha 0.6**

> ⚠️ SimpCode is experimental software. Some features may contain bugs or require additional setup.

---

## 💙 Why SimpCode Exists

Programming can be difficult for beginners.

Complicated syntax, confusing errors, and unfamiliar programming concepts can make creating games feel overwhelming.

SimpCode was created around one question:

**What if programming could be simpler?**

The project was partly inspired by Malbolge, a programming language intentionally designed to be extremely difficult.

SimpCode takes the opposite approach.

Our goal is to make programming easier to read, understand, and eventually use across different development environments.

---

## 🌍 Supported Languages

SimpCo:De Alpha 0.6 includes translation targets for:

| Language | Intended Use |
|---|---|
| C# | Unity game development |
| GDScript | Godot game development |
| Python | Programming simulations |
| JavaScript | General programming simulations |
| TypeScript | Typed programming simulations |
| Java | Console applications and simulations |
| SQL | Basic data operations |

### Important

Not every SimpCode command works with every translation target.

Unity and Godot are the primary targets for 3D game-development features.

Other targets currently provide more limited functionality.

More languages are planned for future releases.

---

## 🚀 Getting Started

### Requirements

- Python 3
- Tkinter
- A compatible desktop operating system

### Installation

1. Download the latest SimpCo:De Python file from this repository.
2. Open it using Python IDLE.
3. Press F5 to launch the translator.
4. Write SimpCode in the source editor.
5. Choose your desired output language.
6. Click **Translate**.
7. Copy or export the generated code.

The translator itself does not require Unity or Godot to launch.

However, generated game scripts require their respective engines to run.

---

# 🎮 SimpCode Programming Guide

SimpCode uses readable instructions to describe programming behavior.

Below are examples of the currently supported game-development commands.

## ❤️ Health

Create a health variable:

```simpcode
create-variable healthbar
set healthbar = 100
```

This configures a character's starting health.

---

## 🎮 Player Movement

Create a basic WASD movement system:

```simpcode
if event/w = true than move dir forward until stop at pace "4mps"
if event/s = true than move dir backwards until stop at pace "4mps"
if event/a = true than move dir left until stop at pace "4mps"
if event/d = true than move dir right until stop at pace "4mps"
```

### How it works

- W moves forward.
- S moves backward.
- A moves left.
- D moves right.

The movement speed is measured in meters per second.

The `until stop` instruction means movement continues while the assigned key is held.

---

## 🦘 Jumping

```simpcode
if event/space = true than jump at pace "5mps"
```

This generates jumping behavior for supported game-engine targets.

The character must have the required collision and movement components configured.

---

# 🎥 Camera Movement

**New in Alpha 0.6!**

SimpCode now includes experimental camera-control translation for Unity and Godot.

Camera commands allow developers to configure mouse movement, sensitivity, camera positioning, and rotation limits.

## Third-Person Camera

```simpcode
create-camera player.camera

set camera.mode = thirdperson
set camera.sensitivity = 0.002
set camera.distance = 7
set camera.height = 3

set camera.pitch.min = -60
set camera.pitch.max = 60

if event/mousemove = true than rotate camera relative mouse

on game.start than lock mouse
if event/escape = true than unlock mouse
```

### Camera Features

- Mouse-controlled camera rotation
- Adjustable sensitivity
- Camera distance
- Camera height
- Vertical rotation limits
- Mouse capture
- Mouse unlocking
- First-person and third-person settings

### Godot Setup

For the Godot translation:

1. Create a CharacterBody3D.
2. Add a CollisionShape3D.
3. Add a Camera3D as a child of the player.
4. Attach the generated GDScript.
5. Configure the scene's floor and collisions.

The camera node should be named `Camera3D`.

### Unity Setup

For the Unity translation:

1. Create a player GameObject.
2. Add the required character controller.
3. Add a child Camera.
4. Attach the generated C# script.
5. Configure the camera and player settings.

### Camera Compatibility

Camera translation is experimental.

Generated camera scripts may require adjustments depending on the scene structure and engine configuration.

---

## 🎒 Inventory

Create an inventory:

```simpcode
create-inventory player slots 20
```

This configures an inventory with a maximum capacity of 20 items.

Current inventory support is basic.

Advanced features such as equipment slots, item stacking, and inventory interfaces are planned.

---

## ⚔️ Combat

Create a basic attack:

```simpcode
if event/click = true than attack enemy damage 20
```

Configure the attack:

```simpcode
set attack.cooldown = 0.5
set attack.range = 2
```

### Combat Features

- Mouse-triggered attacks
- Damage values
- Attack cooldowns
- Attack range
- Basic target detection

Combat behavior depends on the target engine.

Enemies must be configured with compatible collision and damage-handling systems.

---

## 🧠 Enemy Following

SimpCode includes experimental enemy-following commands:

```simpcode
follow player at pace "2mps"
```

This can generate basic following behavior for supported targets.

**Note:** Basic following is not the same as advanced pathfinding.

Obstacle avoidance and navigation systems are planned for future development.

---

# 🧪 Complete Player Example

This example combines movement, jumping, health, inventory, combat, and camera controls.

**Use the Alpha 0.6 translator with Unity C# or Godot GDScript selected.**

```simpcode
# SIMPCODE PLAYER CONTROLLER
# Alpha 0.6

# HEALTH

create-variable healthbar
set healthbar = 100

# INVENTORY

create-inventory player slots 20

# MOVEMENT

if event/w = true than move dir forward until stop at pace "4mps"
if event/s = true than move dir backwards until stop at pace "4mps"
if event/a = true than move dir left until stop at pace "4mps"
if event/d = true than move dir right until stop at pace "4mps"

# JUMPING

if event/space = true than jump at pace "5mps"

# COMBAT

if event/click = true than attack enemy damage 20

set attack.cooldown = 0.5
set attack.range = 2

# CAMERA

create-camera player.camera

set camera.mode = thirdperson
set camera.sensitivity = 0.002
set camera.distance = 7
set camera.height = 3

set camera.pitch.min = -60
set camera.pitch.max = 60

if event/mousemove = true than rotate camera relative mouse

on game.start than lock mouse
if event/escape = true than unlock mouse

# STARTUP

print "SimpCode Player Loaded!"
```

### What This Example Demonstrates

- Player movement
- Jumping
- Health configuration
- Inventory capacity
- Basic attacking
- Mouse-controlled camera
- Third-person camera settings
- Mouse locking and unlocking

This is an example controller, not a complete game.

It does not automatically create the player model, environment, enemies, or other required scene objects.

---

# 💻 Translation Examples

## SimpCode

```simpcode
print "Hello World!"
```

## Python

```python
print("Hello World!")
```

## JavaScript

```javascript
console.log("Hello World!");
```

## Unity C#

```csharp
Debug.Log("Hello World!");
```

## Godot GDScript

```gdscript
print("Hello World!")
```

These examples illustrate how equivalent output commands look in different languages.

Exact generated output may vary by translator version.

---

# 🛠️ Error Messages

SimpCode aims to make programming errors easier to understand.

For example:

```text
SimpCode Error | Line 33

Code does not understand "make move".
```

The translator identifies unsupported instructions rather than silently ignoring them.

Future improvements may include:

- Spelling suggestions
- Automatic syntax corrections
- More detailed explanations
- Suggested replacement commands

---

# 📦 Using Generated Code

## Unity

1. Select Unity C#.
2. Write your SimpCode.
3. Click Translate.
4. Export the generated C# file.
5. Import the file into Unity.
6. Attach the script to a compatible GameObject.
7. Configure the required components.

Generated player controllers may require a CharacterController.

Current generated input code uses Unity's legacy Input Manager.

## Godot

1. Select Godot GDScript.
2. Write your SimpCode.
3. Click Translate.
4. Copy the generated script.
5. Create a compatible Godot scene.
6. Attach the script to a CharacterBody3D.
7. Configure the camera, collision shape, and floor.

## Other Languages

Python, JavaScript, TypeScript, and Java currently focus on basic programming simulations.

SQL supports a limited set of data-related commands.

Game-engine-specific features are not available in every target.

---

# ⚠️ Known Limitations

SimpCo:De is still in alpha development.

Current limitations include:

- Limited supported syntax
- Experimental camera controls
- Incomplete game-engine integration
- Basic inventory functionality
- Limited enemy AI
- No advanced pathfinding
- No complete animation system
- No complete audio system
- Limited physics functionality
- Differences between translation targets
- Generated code may require manual adjustments

The translator is not yet a complete replacement for Unity C#, Godot GDScript, or other programming languages.

---

# 🔮 Future Plans

Planned improvements include:

### Game Development

- Advanced physics
- Animation controls
- Audio playback
- NPC behavior
- Navigation and pathfinding
- Improved combat
- Advanced inventory systems
- Vehicle controls
- Scene management

### Programming

- More variable types
- Functions
- Loops
- Advanced conditions
- Custom classes
- Better error handling
- More complete language translation

### Software

- Improved interface
- More translation targets
- Community-created translator plugins
- Better documentation
- Improved performance
- Automated translation testing

Our long-term goal is to make SimpCode useful for increasingly complex projects while keeping its syntax understandable.

---

# 🤝 Contributing

SimpCo:De is an experimental project.

Bug reports, suggestions, and feedback are welcome through the repository's available discussion and issue features.

Before contributing code, please check the project's licensing information.

---

# 📜 Licensing

A software license has not yet been specified in this README.

Until a license is added, do not assume that the source code is available for unrestricted redistribution or modification.

---

# 🤖 AI Usage

SimpCo:De was developed with AI coding assistance.

However, the translator itself uses conventional programming logic rather than an AI model to generate code.

It does not require an online AI service to perform its supported translations.

---

# 💙 The SimpCo:De Philosophy

Programming should be approachable.

Beginners should be able to understand what their code is doing without spending hours deciphering complicated syntax.

SimpCode aims to make programming easier while giving developers more ways to express their ideas.

We're still early in development, and there's plenty left to improve.

But every programming language starts somewhere.

---

# :D

**SimpCode** is the language.

**SimpCo:De** is its smiling identity.

### Coding made simple. :D
