"""SimpCode Multi-Target Alpha 0.6. Python 3 standard library only."""
import json
import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox

SAMPLE = '''# SimpCode multi-target example
create-variable healthbar
set healthbar = 100
create-inventory player slots 20
if event/w = true than move dir forward until stop at pace "4mps"
if event/s = true than move dir backwards until stop at pace "4mps"
if event/a = true than move dir left until stop at pace "4mps"
if event/d = true than move dir right until stop at pace "4mps"
if event/space = true than jump at pace "5mps"
if event/click = true than attack enemy damage 20
set attack.cooldown = 0.5
set attack.range = 2
# Camera: add Camera3D as a child of Player in Godot, or child Camera in Unity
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
print "Welcome to SimpCode!"
'''

TARGETS = {"Unity C#": ".cs", "Godot GDScript": ".gd", "Python (simulation)": ".py", "JavaScript (simulation)": ".js", "TypeScript (simulation)": ".ts", "Java (simulation)": ".java", "SQL (data only)": ".sql"}
DIRECTIONS = {"forward": (0, 1), "backwards": (0, -1), "left": (-1, 0), "right": (1, 0)}

class SimpError(ValueError):
    pass

def parse(source):
    ir = {"health": 100, "slots": 20, "movement": [], "jump": None,
          "damage": None, "cooldown": 0.5, "range": 2.0, "logs": [], "camera": False, "camera_mode": "thirdperson", "camera_sensitivity": 0.002,
          "camera_distance": 7.0, "camera_height": 3.0, "camera_pitch_min": -60.0,
          "camera_pitch_max": 60.0, "camera_mouse": False, "camera_lock": False,
          "camera_unlock": False}
    for n, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'):
            continue
        if line == 'create-variable healthbar':
            continue
        camera_flags = {
            'create-camera player.camera': 'camera',
            'if event/mousemove = true than rotate camera relative mouse': 'camera_mouse',
            'on game.start than lock mouse': 'camera_lock',
            'if event/escape = true than unlock mouse': 'camera_unlock'
        }
        if line in camera_flags:
            ir[camera_flags[line]] = True
            ir['camera'] = True
            continue
        m = re.fullmatch(r'set camera.mode = (firstperson|thirdperson)', line)
        if m:
            ir['camera_mode'] = m.group(1)
            ir['camera'] = True
            continue
        m = re.fullmatch(r'set camera.(sensitivity|distance|height|pitch.min|pitch.max) = (-?\d+(?:\.\d+)?)', line)
        if m:
            name, value = m.groups()
            value = float(value)
            if abs(value) > 10000 or (name in ('sensitivity','distance') and value <= 0):
                raise SimpError(f'Line {n}: invalid camera {name}.')
            ir['camera_' + name.replace('.', '_')] = value
            ir['camera'] = True
            continue
        patterns = [
            (r'set healthbar\s*=\s*(\d+)', 'health'),
            (r'create-inventory player slots (\d+)', 'slots'),
            (r'if event/([wasd]) = true than move dir (forward|backwards|left|right) until stop at pace "(\d+(?:\.\d+)?)mps"', 'movement'),
            (r'if event/space = true than jump at pace "(\d+(?:\.\d+)?)mps"', 'jump'),
            (r'if event/click = true than attack enemy damage (\d+)', 'damage'),
            (r'set attack.cooldown\s*=\s*(\d+(?:\.\d+)?)', 'cooldown'),
            (r'set attack.range\s*=\s*(\d+(?:\.\d+)?)', 'range'),
            (r'(?:print|say) "(.*)"', 'logs')]
        for regex, kind in patterns:
            match = re.fullmatch(regex, line)
            if match:
                groups = match.groups()
                if kind == 'movement':
                    key, direction, speed = groups
                    if float(speed) > 10000: raise SimpError(f'Line {n}: movement speed is too large.')
                    ir['movement'].append((key, direction, float(speed)))
                elif kind == 'logs': ir['logs'].append(groups[0])
                elif kind in ('health','slots','damage'):
                    val = int(groups[0]);
                    if val > 1000000: raise SimpError(f'Line {n}: number is too large.')
                    ir[kind] = val
                else:
                    val = float(groups[0])
                    if val > 10000: raise SimpError(f'Line {n}: number is too large.')
                    ir[kind] = val
                break
        else:
            hint = ' Try: if event/w = true than move dir forward until stop at pace "4mps"' if 'event/' in line else ''
            raise SimpError(f'Line {n}: SimpCode does not understand "{line}".{hint}')
    if ir['camera_pitch_min'] >= ir['camera_pitch_max']:
        raise SimpError('Camera pitch minimum must be less than maximum.')
    return ir

def num(value):
    return format(value, 'g')

def unity(ir):
    moves = '\n'.join(f'        if (Input.GetKey(KeyCode.{key.upper()})) move += new Vector3({DIRECTIONS[direction][0]}, 0, {DIRECTIONS[direction][1]}) * {num(speed)}f;'
                      for key,direction,speed in ir['movement'])
    max_speed = max((speed for _,_,speed in ir['movement']), default=0)
    logs = '\n'.join('        Debug.Log(' + json.dumps(s,ensure_ascii=True) + ');' for s in ir['logs'])
    jump = f'if (grounded && Input.GetKeyDown(KeyCode.Space)) verticalSpeed = {num(ir["jump"])}f;' if ir['jump'] is not None else '// No jump configured.'
    attack = 'if (Input.GetMouseButtonDown(0)) Attack();' if ir['damage'] is not None else '// No attack configured.'
    cam = ir['camera']
    cam_fields = (f"""    public float cameraSensitivity = {num(ir['camera_sensitivity'])}f;
    public float cameraHeight = {num(ir['camera_height'])}f;
    public float cameraDistance = {num(ir['camera_distance'] if ir['camera_mode'] == 'thirdperson' else 0)}f;
    public float cameraPitchMin = {num(ir['camera_pitch_min'])}f;
    public float cameraPitchMax = {num(ir['camera_pitch_max'])}f;
    private Transform cameraTransform;
    private float cameraPitch;
""" if cam else '')
    cam_start = ("""        cameraTransform = GetComponentInChildren<Camera>(true)?.transform;
        if (cameraTransform == null) Debug.LogWarning("SimpCode: add a Camera as a child of this player.");
        else cameraTransform.localPosition = new Vector3(0f, cameraHeight, -cameraDistance);
""" + ('        Cursor.lockState = CursorLockMode.Locked;\n        Cursor.visible = false;\n' if ir['camera_lock'] else '') if cam else '')
    cam_update = ''
    if cam:
        if ir['camera_unlock']:
            cam_update += """        if (Input.GetKeyDown(KeyCode.Escape)) { Cursor.lockState = CursorLockMode.None; Cursor.visible = true; }
        if (Input.GetMouseButtonDown(0) && Cursor.lockState != CursorLockMode.Locked) { Cursor.lockState = CursorLockMode.Locked; Cursor.visible = false; }
"""
        if ir['camera_mouse']:
            cam_update += """        if (cameraTransform != null && Cursor.lockState == CursorLockMode.Locked) {
            transform.Rotate(0f, Input.GetAxis("Mouse X") * cameraSensitivity * 100f, 0f);
            cameraPitch = Mathf.Clamp(cameraPitch - Input.GetAxis("Mouse Y") * cameraSensitivity * 100f, cameraPitchMin, cameraPitchMax);
            cameraTransform.localRotation = Quaternion.Euler(cameraPitch, 0f, 0f);
        }
"""
    return f'''using System.Collections.Generic;
using UnityEngine;

// Generated by SimpCode Alpha 0.6. Legacy Input Manager required.
[RequireComponent(typeof(CharacterController))]
public class SimpCodePlayer : MonoBehaviour
{{
    public int maxHealth = {ir['health']};
    public int health;
    public int inventorySlots = {ir['slots']};
    public List<string> inventory = new List<string>();
    public int attackDamage = {ir['damage'] if ir['damage'] is not None else 0};
    public float attackRange = {num(ir['range'])}f;
    public float attackCooldown = {num(ir['cooldown'])}f;
    public LayerMask targetLayers = ~0;
{cam_fields}    private CharacterController controller;
    private float verticalSpeed;
    private float nextAttackTime;

    void Start()
    {{
        controller = GetComponent<CharacterController>();
        health = maxHealth;
{cam_start}{logs}
    }}

    void Update()
    {{
{cam_update}        if (health <= 0) return;
        Vector3 move = Vector3.zero;
{moves}
        move = Vector3.ClampMagnitude(move, {num(max_speed)}f);
        bool grounded = controller.isGrounded;
        if (grounded && verticalSpeed < 0) verticalSpeed = -1f;
        {jump}
        verticalSpeed += Physics.gravity.y * Time.deltaTime;
        Vector3 velocity = transform.TransformDirection(move);
        velocity.y = verticalSpeed;
        controller.Move(velocity * Time.deltaTime);
        {attack}
    }}

    public void TakeDamage(int amount)
    {{
        health = Mathf.Max(0, health - Mathf.Max(0, amount));
    }}
    public void Heal(int amount)
    {{
        health = Mathf.Min(maxHealth, health + Mathf.Max(0, amount));
    }}
    public bool AddItem(string item)
    {{
        if (inventory.Count >= inventorySlots) return false;
        inventory.Add(item);
        return true;
    }}
    public void Attack()
    {{
        if (Time.time < nextAttackTime) return;
        nextAttackTime = Time.time + attackCooldown;
        foreach (Collider hit in Physics.OverlapSphere(transform.position + transform.forward, attackRange, targetLayers))
        {{
            if (hit.transform.root == transform.root) continue;
            Vector3 direction = hit.transform.position - transform.position;
            direction.y = 0;
            if (direction.sqrMagnitude < 0.001f || Vector3.Angle(transform.forward, direction) > 60f) continue;
            SimpCodePlayer enemy = hit.GetComponentInParent<SimpCodePlayer>();
            if (enemy != null && enemy.health > 0)
            {{
                enemy.TakeDamage(attackDamage);
                break;
            }}
        }}
    }}
}}
'''

def godot(ir):
    moves = '\n'.join(f'    if Input.is_key_pressed(KEY_{key.upper()}): direction += Vector2({DIRECTIONS[d][0]}, {-DIRECTIONS[d][1]}) * {num(speed)}'
                      for key,d,speed in ir['movement'])
    speed = max((s for _,_,s in ir['movement']), default=0)
    logs = '\n'.join('    print(' + json.dumps(s,ensure_ascii=True) + ')' for s in ir['logs'])
    jump = f'if is_on_floor() and Input.is_key_pressed(KEY_SPACE) and not jump_held:\n        velocity.y = {num(ir["jump"])}\n    jump_held = Input.is_key_pressed(KEY_SPACE)' if ir['jump'] is not None else '# No jump configured.'
    attack = 'if Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT) and not click_held:\n        attack()\n    click_held = Input.is_mouse_button_pressed(MOUSE_BUTTON_LEFT)' if ir['damage'] is not None else '# No attack configured.'
    cam = ir['camera']
    cam_fields = (f"""var camera_sensitivity: float = {num(ir['camera_sensitivity'])}
var camera_height: float = {num(ir['camera_height'])}
var camera_distance: float = {num(ir['camera_distance'] if ir['camera_mode'] == 'thirdperson' else 0)}
var camera_pitch_min: float = {num(ir['camera_pitch_min'])}
var camera_pitch_max: float = {num(ir['camera_pitch_max'])}
@onready var simp_camera: Camera3D = get_node_or_null("Camera3D") as Camera3D
""" if cam else '')
    cam_ready = ''
    cam_input = ''
    if cam:
        cam_ready = """    if simp_camera:
        simp_camera.position = Vector3(0, camera_height, camera_distance)
    else:
        push_warning("SimpCode: add Camera3D as a child of Player")
"""
        if ir['camera_lock']:
            cam_ready += '    Input.mouse_mode = Input.MOUSE_MODE_CAPTURED\n'
        cam_input = 'func _input(event: InputEvent) -> void:\n'
        if ir['camera_mouse']:
            cam_input += """    if event is InputEventMouseMotion and Input.mouse_mode == Input.MOUSE_MODE_CAPTURED and simp_camera:
        rotate_y(-event.screen_relative.x * camera_sensitivity)
        simp_camera.rotate_x(-event.screen_relative.y * camera_sensitivity)
        simp_camera.rotation.x = clamp(simp_camera.rotation.x, deg_to_rad(camera_pitch_min), deg_to_rad(camera_pitch_max))
"""
        if ir['camera_unlock']:
            cam_input += """    if event is InputEventKey and event.pressed and event.keycode == KEY_ESCAPE:
        Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
    if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT and Input.mouse_mode == Input.MOUSE_MODE_VISIBLE:
        Input.mouse_mode = Input.MOUSE_MODE_CAPTURED
"""
        if not (ir['camera_mouse'] or ir['camera_unlock']):
            cam_input += '    pass\n'
    return f'''extends CharacterBody3D
# Generated by SimpCode Alpha 0.6 for Godot 4.
# Attach to CharacterBody3D; add CollisionShape3D and a floor.
var max_health: int = {ir['health']}
var health: int = max_health
var inventory_slots: int = {ir['slots']}
var inventory: Array[String] = []
var attack_damage: int = {ir['damage'] if ir['damage'] is not None else 0}
var attack_range: float = {num(ir['range'])}
var attack_cooldown: float = {num(ir['cooldown'])}
var next_attack_time: float = 0.0
var click_held: bool = false
var jump_held: bool = false
{cam_fields}
func _ready() -> void:
{cam_ready}{logs if logs else '    pass'}

{cam_input}func _physics_process(delta: float) -> void:
    if health <= 0:
        return
    var direction := Vector2.ZERO
{moves}
    direction = direction.limit_length({num(speed)})
    var local_motion := Vector3(direction.x, 0, direction.y)
    var world_motion := global_transform.basis * local_motion
    velocity.x = world_motion.x
    velocity.z = world_motion.z
    if not is_on_floor():
        velocity.y -= 9.8 * delta
    elif velocity.y < 0:
        velocity.y = 0
    {jump}
    {attack}
    move_and_slide()

func take_damage(amount: int) -> void:
    health = maxi(0, health - maxi(0, amount))

func heal(amount: int) -> void:
    health = mini(max_health, health + maxi(0, amount))

func add_item(item: String) -> bool:
    if inventory.size() >= inventory_slots:
        return false
    inventory.append(item)
    return true

func attack() -> void:
    var now := Time.get_ticks_msec() / 1000.0
    if now < next_attack_time:
        return
    next_attack_time = now + attack_cooldown
    var shape := SphereShape3D.new()
    shape.radius = attack_range
    var query := PhysicsShapeQueryParameters3D.new()
    query.shape = shape
    query.transform = Transform3D(Basis(), global_position - global_transform.basis.z * attack_range)
    query.exclude = [get_rid()]
    var hits := get_world_3d().direct_space_state.intersect_shape(query, 32)
    for hit in hits:
        var target = hit["collider"]
        if target == self or not target.has_method("take_damage"):
            continue
        var to_target: Vector3 = target.global_position - global_position
        to_target.y = 0
        if to_target.length_squared() < 0.001:
            continue
        var forward := -global_transform.basis.z
        forward.y = 0
        if forward.normalized().dot(to_target.normalized()) < 0.5:
            continue
        target.take_damage(attack_damage)
        break
'''

def python_sim(ir):
    lines = ['# Generated SimpCode Python simulation (not a 3D game engine)',
             'health = ' + str(ir['health']), 'inventory_slots = ' + str(ir['slots']),
             'inventory = []', 'position = [0.0, 0.0]', 'events = {"w": False, "a": False, "s": False, "d": False}',
             'movement = ' + repr(ir['movement']), 'attack_damage = ' + repr(ir['damage']),
             'jump_speed = ' + repr(ir['jump']), '',
             'def step(keys, seconds=1.0):',
             '    """Move in a 2D simulation using held key names."""',
             '    dx = dy = 0.0',
             '    vectors = {"forward": (0, 1), "backwards": (0, -1), "left": (-1, 0), "right": (1, 0)}',
             '    for key, direction, speed in movement:',
             '        if key in keys:',
             '            x, y = vectors[direction]',
             '            dx += x * speed', '            dy += y * speed',
             '    magnitude = (dx * dx + dy * dy) ** 0.5',
             '    max_speed = max((speed for _, _, speed in movement), default=0)',
             '    if magnitude > max_speed > 0:',
             '        dx *= max_speed / magnitude', '        dy *= max_speed / magnitude',
             '    position[0] += dx * seconds', '    position[1] += dy * seconds',
             '    return position', '',
             'def take_damage(amount):', '    global health', '    health = max(0, health - max(0, amount))', '',
             'def add_item(item):', '    if len(inventory) >= inventory_slots: return False',
             '    inventory.append(item)', '    return True', '']
    if ir['camera']:
        lines.append('# Camera controls require a 3D engine; not simulated here.')
    lines += ['print(' + repr(s) + ')' for s in ir['logs']]
    lines += ['', 'if __name__ == "__main__":',
              '    print("Test movement with W + D for one second:", step({"w", "d"}))',
              '    print("Health:", health, "Inventory:", inventory)']
    return '\n'.join(lines) + '\n'

def javascript(ir, typescript=False):
    '''Standalone simulation, no browser or game-engine bindings.'''
    moves = json.dumps(ir['movement'])
    logs = '\n'.join('console.log(' + json.dumps(s) + ');' for s in ir['logs'])
    declaration = 'let' if not typescript else 'let'
    types = ': number' if typescript else ''
    keys_type = ': Set<string>' if typescript else ''
    sec_type = ': number' if typescript else ''
    result_type = ': number[]' if typescript else ''
    code = f'''// Generated by SimpCo:De. Standalone 2D simulation, not a game engine.
{declaration} health{types} = {ir['health']};
const inventorySlots = {ir['slots']};
const inventory{': string[]' if typescript else ''} = [];
const position{': number[]' if typescript else ''} = [0, 0];
const movement{': [string, string, number][]' if typescript else ''} = {moves};
const attackDamage = {ir['damage'] if ir['damage'] is not None else 0};
const jumpSpeed = {json.dumps(ir['jump'])};
const attackCooldown = {ir['cooldown']};
const attackRange = {ir['range']};
function step(keys{keys_type}, seconds{sec_type} = 1){result_type} {{
  let dx = 0, dy = 0;
  const vectors = {{forward:[0,1], backwards:[0,-1], left:[-1,0], right:[1,0]}};
  for (const [key, direction, speed] of movement) {{
    if (keys.has(key)) {{
      dx += vectors[direction][0] * speed;
      dy += vectors[direction][1] * speed;
    }}
  }}
  const magnitude = Math.hypot(dx, dy);
  const maxSpeed = Math.max(0, ...movement.map(item => item[2]));
  if (magnitude > maxSpeed && maxSpeed > 0) {{
    dx *= maxSpeed / magnitude; dy *= maxSpeed / magnitude;
  }}
  position[0] += dx * seconds;
  position[1] += dy * seconds;
  return [...position];
}}
function takeDamage(amount{sec_type}) {{ health = Math.max(0, health - Math.max(0, amount)); }}
function heal(amount{sec_type}) {{ health = Math.min({ir['health']}, health + Math.max(0, amount)); }}
function addItem(item{': string' if typescript else ''}){': boolean' if typescript else ''} {{
  if (inventory.length >= inventorySlots) return false;
  inventory.push(item); return true;
}}
{logs}
console.log('Movement test:', step(new Set(['w', 'd'])));
'''
    return code


def java(ir):
    '''Java 17+ console simulation, no external dependencies.'''
    moves = '\n'.join('        new Move("%s", "%s", %s),' % (key, direction, num(speed))
                      for key, direction, speed in ir['movement'])
    if moves:
        moves = moves.rstrip().rstrip(',')
    logs = '\n'.join('        System.out.println(' + json.dumps(s, ensure_ascii=True) + ');' for s in ir['logs'])
    camera_note = '// Camera controls require a 3D engine; not simulated here.\n' if ir['camera'] else ''
    return camera_note + f'''// Generated by SimpCo:De. Save as SimpCodeProgram.java (Java 17+).
import java.util.*;
public class SimpCodeProgram {{
    static int health = {ir['health']};
    static final int maxHealth = {ir['health']};
    static final int inventorySlots = {ir['slots']};
    static final List<String> inventory = new ArrayList<>();
    static double x = 0, y = 0;
    static final int attackDamage = {ir['damage'] if ir['damage'] is not None else 0};
    static final double jumpSpeed = {num(ir['jump']) if ir['jump'] is not None else 0};
    record Move(String key, String direction, double speed) {{}}
    static final List<Move> moves = List.of(
{moves}
    );
    static void step(Set<String> keys, double seconds) {{
        double dx = 0, dy = 0, maxSpeed = 0;
        for (Move move : moves) {{
            maxSpeed = Math.max(maxSpeed, move.speed());
            if (!keys.contains(move.key())) continue;
            switch (move.direction()) {{
                case "forward" -> dy += move.speed();
                case "backwards" -> dy -= move.speed();
                case "left" -> dx -= move.speed();
                case "right" -> dx += move.speed();
            }}
        }}
        double length = Math.hypot(dx, dy);
        if (length > maxSpeed && maxSpeed > 0) {{ dx *= maxSpeed / length; dy *= maxSpeed / length; }}
        x += dx * seconds; y += dy * seconds;
    }}
    static void takeDamage(int amount) {{ health = Math.max(0, health - Math.max(0, amount)); }}
    static boolean addItem(String item) {{
        if (inventory.size() >= inventorySlots) return false;
        inventory.add(item); return true;
    }}
    public static void main(String[] args) {{
{logs}
        step(Set.of("w", "d"), 1);
        System.out.println("Position: " + x + ", " + y);
    }}
}}
'''


def sql_data(source):
    '''SQL has no equivalent to frame-based input or game movement.'''
    lines = ['-- SimpCo:De SQL data output (SQLite-compatible).',
             '-- SQL target supports variables and print/say only.']
    vars_created = set()
    for n, raw in enumerate(source.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith('#'): continue
        m = re.fullmatch(r'create-variable ([A-Za-z_]\w*)', line)
        if m:
            name = m.group(1)
            if name in vars_created: raise SimpError(f'Line {n}: Variable already exists: {name}')
            vars_created.add(name)
            lines.append(f'-- Variable {name} created')
            continue
        m = re.fullmatch(r'set ([A-Za-z_]\w*) = (-?\d+)', line)
        if m:
            name, value = m.groups()
            if name not in vars_created: raise SimpError(f'Line {n}: Create variable {name} first.')
            lines.append(f'SELECT {value} AS "{name}";')
            continue
        m = re.fullmatch(r'(?:print|say) "(.*)"', line)
        if m:
            lines.append("SELECT '" + m.group(1).replace("'", "''") + "' AS message;")
            continue
        raise SimpError(f'Line {n}: SQL cannot translate "{line}". Use variables and print/say only.')
    return '\n'.join(lines) + '\n'

def translate(source, target):
    if target == "SQL (data only)":
        return sql_data(source)
    ir = parse(source)
    result = {"Unity C#": unity, "Godot GDScript": godot, "Python (simulation)": python_sim, "JavaScript (simulation)": javascript, "TypeScript (simulation)": lambda ir: javascript(ir, True), "Java (simulation)": java}[target](ir)
    if ir['camera'] and target not in ('Unity C#', 'Godot GDScript'):
        prefix = '#' if target == 'Python (simulation)' else '//'
        result = prefix + ' Camera controls require a 3D engine and are not simulated in this target.\n' + result
    return result

class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title('SimpCo:De | Multi-Target Translator Alpha 0.6')
        self.root.geometry('1350x760')
        self.root.minsize(720,500)
        self.root.configure(bg='#0d1018')
        header = tk.Frame(self.root, bg='#0d1018')
        header.pack(fill='x',padx=18,pady=(16,8))
        # SimpCo:De wordmark: the blue :D is a smiley embedded in the name.
        logo = tk.Frame(header, bg='#0d1018')
        logo.pack(side='left')
        for piece, color in [('SimpCo', 'white'), (':D', '#349dff'), ('e', 'white')]:
            tk.Label(logo, text=piece, bg='#0d1018', fg=color,
                     font=('Consolas', 23, 'bold'), padx=0, pady=0).pack(side='left')
        tk.Label(header,text='  ALPHA 0.6  |  MULTI-TARGET',bg='#0d1018',fg='#349dff',font=('Segoe UI',10,'bold')).pack(side='left')
        toolbar=tk.Frame(self.root,bg='#0d1018');toolbar.pack(fill='x',padx=18,pady=8)
        self.target=tk.StringVar(value='Unity C#')
        tk.Label(toolbar,text='Translate to:',bg='#0d1018',fg='white').pack(side='left',padx=(0,7))
        ttk.Combobox(toolbar,textvariable=self.target,values=list(TARGETS),state='readonly',width=21).pack(side='left',padx=(0,12))
        for text,fn in [('Translate',self.do_translate),('Copy output',self.copy),('Open .simp',self.open_script),('Save .simp',self.save_script),('Export code',self.export)]:
            tk.Button(toolbar,text=text,command=fn,bg='#1976d2' if text=='Translate' else '#27354a',fg='white',relief='flat',padx=12,pady=7).pack(side='left',padx=3)
        panes=tk.PanedWindow(self.root,orient='horizontal',sashwidth=7,bg='#0d1018',bd=0)
        panes.pack(fill='both',expand=True,padx=18,pady=(4,8))
        self.source=self.make_panel(panes,'SIMPCODE SOURCE',False)
        self.generated=self.make_panel(panes,'GENERATED CODE',True)
        self.source.insert('1.0',SAMPLE)
        self.status=tk.StringVar(value='Ready. Choose an output target and translate.')
        tk.Label(self.root,textvariable=self.status,bg='#171e2b',fg='#c4d6eb',anchor='w',padx=18,pady=8).pack(fill='x')
        self.do_translate()
        self.root.mainloop()

    def make_panel(self,parent,title,readonly):
        frame=tk.Frame(parent,bg='#192231');parent.add(frame,minsize=240)
        tk.Label(frame,text=title,bg='#192231',fg='#349dff',font=('Segoe UI',11,'bold')).pack(anchor='w',padx=12,pady=10)
        text=tk.Text(frame,bg='#111925',fg='#e6f1ff',insertbackground='white',font=('Consolas',10),wrap='none',undo=not readonly,relief='flat',padx=10,pady=10)
        scroll=tk.Scrollbar(frame,command=text.yview);scroll.pack(side='right',fill='y')
        text.config(yscrollcommand=scroll.set)
        text.pack(fill='both',expand=True,padx=(10,0),pady=(0,10))
        if readonly:text.config(state='disabled')
        return text

    def do_translate(self):
        try: result=translate(self.source.get('1.0','end-1c'),self.target.get())
        except (SimpError,ValueError) as exc:
            self.status.set('Error: '+str(exc));messagebox.showerror('SimpCode error',str(exc));return
        self.generated.config(state='normal');self.generated.delete('1.0','end');self.generated.insert('1.0',result);self.generated.config(state='disabled')
        self.status.set('Generated '+self.target.get()+' successfully. Engine setup is still required.')

    def copy(self):
        code=self.generated.get('1.0','end-1c')
        if not code.strip():self.status.set('Translate first.');return
        self.root.clipboard_clear();self.root.clipboard_append(code);self.root.update()
        self.status.set('Copied generated code to clipboard.')

    def open_script(self):
        path=filedialog.askopenfilename(filetypes=[('SimpCode scripts','*.simp'),('Text','*.txt'),('All files','*.*')])
        if not path:return
        try:
            with open(path,encoding='utf-8') as f:content=f.read()
            self.source.delete('1.0','end');self.source.insert('1.0',content)
            self.status.set('Opened '+path)
        except OSError as exc:messagebox.showerror('Open error',str(exc))

    def save_script(self):
        path=filedialog.asksaveasfilename(defaultextension='.simp',filetypes=[('SimpCode scripts','*.simp')])
        if not path:return
        try:
            with open(path,'w',encoding='utf-8') as f:f.write(self.source.get('1.0','end-1c'))
            self.status.set('Saved '+path)
        except OSError as exc:messagebox.showerror('Save error',str(exc))

    def export(self):
        code=self.generated.get('1.0','end-1c')
        if not code.strip():self.status.set('Translate first.');return
        extension=TARGETS[self.target.get()]
        name={'Unity C#':'SimpCodePlayer.cs','Godot GDScript':'simpcode_player.gd','Python (simulation)':'simpcode_sim.py','JavaScript (simulation)':'simpcode_sim.js','TypeScript (simulation)':'simpcode_sim.ts','Java (simulation)':'SimpCodeProgram.java','SQL (data only)':'simpcode_data.sql'}[self.target.get()]
        path=filedialog.asksaveasfilename(initialfile=name,defaultextension=extension,filetypes=[('Generated code','*'+extension)])
        if not path:return
        try:
            with open(path,'w',encoding='utf-8') as f:f.write(code)
            self.status.set('Exported '+path)
        except OSError as exc:messagebox.showerror('Export error',str(exc))

if __name__=='__main__':App()
