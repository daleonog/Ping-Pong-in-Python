# Neon Ping Pong

A neon-style Ping Pong game written in Python with Tkinter.

## Run

```bash
python ping_pong.py
```

Requires Python 3 with Tkinter. No third-party packages. Sound uses `winsound`, so it only works on Windows.

## Controls

| Key | Action |
| --- | --- |
| `W` / `S` | Move left paddle |
| `Up` / `Down` | Move right paddle (2P mode) |
| `P` / `Esc` | Pause |
| `M` | Back to menu |
| `Space` | Start / new game |

## Menu

| Key | Setting | Options |
| --- | --- | --- |
| `1` | Mode | AI, 2P, SOLO (`W`/`S` move both paddles) |
| `2` | AI difficulty | Easy, Normal, Impossible |
| `3` | Theme | Neon, Cyber, Matrix |
| `4` | Win score | 5, 10, infinite (ends at 999) |

## Gameplay

- Each paddle hit speeds up the ball and grows the combo counter.
- The bounce angle depends on where the ball hits the paddle.
- A power-up appears periodically and goes to the last player who hit the ball (left player if nobody has):
  - `B`: bigger paddle
  - `F`: faster paddle
- Power-ups last about 6 seconds.

## How it works

- `Part`: a single particle (ball trail and hit effects).
- `Pad`: a paddle with movement, buffs and a glow effect.
- `Game`: menu, input, AI, collisions and scoring.

The game loop runs through `after(16)`, about 60 updates per second.

The AI follows the ball with a random aiming error. Difficulty changes the error, paddle speed and reaction distance.
