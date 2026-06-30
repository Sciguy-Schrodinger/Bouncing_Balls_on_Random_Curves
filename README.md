# 🏀 Bouncing Balls on Curves

An interactive physics simulation built with **Pygame** where balls bounce off custom mathematical curves.  
Supports both **explicit** (`y = f(x)`) and **implicit** (`F(x, y) = 0`) curves.

---

## 🎮 Features

- **Custom curve input** — enter any mathematical function (e.g., `sin(x)`, `x**2`, `cos(x) + sin(y)`)
- **Explicit & implicit curve support** — choose between `y = f(x)` or `F(x, y) = 0`
- **Elasticity control** — adjustable coefficient of restitution (`0` = perfectly inelastic, `1` = perfectly elastic)
- **Interactive ball placement** — click to add balls at specific positions
- **Realistic physics** — gravity, velocity, and collision with curves
- **Ball-to-ball collisions** — balls bounce off each other
- **Live feedback** — displays number of balls, curve equation, elasticity, and simulation parameters
- **Restart functionality** — press Space to restart with the same settings

---

## 🛠️ Technologies Used

- **Python 3** — core logic
- **Pygame** — 2D rendering and input handling

---

## 🚀 How to Run

python3 bouncing_balls.py

### Requirements

Install Pygame:

```bash
pip install pygame

Input Prompts

The program will ask for:
Prompt	Description
Curve type	E for explicit (y = f(x)), I for implicit (F(x, y) = 0)
Curve equation	e.g., sin(x), x**2, cos(x) + sin(y)
Elasticity	0 = perfectly inelastic, 1 = perfectly elastic
Iterations	Number of iterations for implicit curve root-finding
Epsilon	Tolerance for implicit curve root-finding

🎮 Controls
Mouse / Key	Action
Left Click	Place a ball at the cursor position
Enter	Start the simulation
Space	Restart the simulation (with the same settings)
Q	Quit the application

🧠 How It Works

1.    Curve parsing — the user enters a mathematical function

2.    Curve rendering — the curve is drawn on the screen

3.    Ball placement — clicking places a ball at that position

4.   Physics simulation — balls fall with gravity and bounce off the curve

5.    Collision detection — balls detect and respond to collisions with the curve and each other

6.    Elasticity — the e parameter controls energy loss during bounces
