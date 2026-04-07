# Dot Game

A 2-player competitive arcade game that accidentally became a full game engine. Built entirely from scratch in 2 weeks — somewhere along the way the engine became more interesting than the game itself.

![Dot Game](assets/screenshots/level_1.png)

---

## The game

Two dots (red vs green). Shoot each other. First to 10 hits wins.

- **Red player**: WASD to move, G to shoot, Q/E to rotate direction while stationary
- **Green player**: Arrow keys to move, 0 to shoot, ,/. to rotate
- Fullscreen, scales to any resolution
- F3 toggles debug overlay (positions, velocities, distances, projectile count)

---

## The engine underneath

What started as a simple game turned into a proper engine architecture:

```
src/
├── core/
│   └── game.py          # Main game loop + state management
├── managers/
│   ├── input_manager.py     # Keyboard input for both players
│   ├── collision_manager.py # Hit detection + scoring
│   ├── render_manager.py    # All drawing — grid, dots, projectiles, UI
│   └── audio_manager.py     # Sound loading + cooldown anti-spam system
├── entities/
│   ├── dot.py           # Player — velocity, acceleration, friction, bouncing
│   └── projectile.py    # Projectile — lifetime, wall bouncing
└── settings.py          # All game balance constants in one place
```

**10,348 lines total** across 27 Python files.

### Features that got built along the way

- World-to-screen coordinate system — game world scales seamlessly to any screen resolution
- Physics: velocity, acceleration, friction, bounce with energy loss, max speed limits
- Audio cooldown system — prevents sound spam when multiple hits happen simultaneously
- 1,479-line animated start menu with starfield background, button hover states, smooth animations
- Secret dev access (click top-left corner 7 times)

---

## The dev_demo folder

8 experimental feature files built during development — each explores a different mechanic:

| File | What it is |
|------|-----------|
| `demo-Magic.py` | Magic spell system |
| `demo-wall_fusion_algorithm.py` | Wall fusion / merging algorithm |
| `demo-wall_fusion_blocky.py` | Blocky variant of wall fusion |
| `demo-landmine.py` | Landmine mechanic |
| `demo-landmine_SystemV3.py` | Landmine system v3 |
| `demo-training_ground.py` | Training/practice mode |
| `demo-perspective_toggle.py` | Perspective switching |
| `demo-shake.py` | Screen shake system |

These never made it into the main game — but they show how the engine grew.

---

## Running it

```bash
pip install pygame
python Start.py
```

---

## Dev mode

Hidden dev access: click the top-left corner of the screen 7 times, then enter password `1211`. Left in as-is for transparency since the source is open.
