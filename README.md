# Learn2Slither

Learn2Slither is a reinforcement-learning Snake project built with Python,
PyTorch, NumPy, and Pygame. A Deep Q-Network learns to collect green apples
while avoiding walls, its own body, and red apples.

The project includes:

- a configurable grid environment;
- a PyTorch Deep Q-Network agent using Q-learning and experience replay;
- a Pygame graphical interface;
- terminal radar output for inspecting the agent's decisions;
- optional step-by-step execution;
- pre-trained model checkpoints in `models/`.

## How it works

Each episode starts with a three-cell snake, two green apples, and one red
apple. The agent chooses between moving up, down, left, or right.

The rewards are:

| Event | Reward |
|---|---:|
| Eat a green apple | `+25` |
| Eat a red apple | `-10` and lose two body cells |
| Hit a wall or collide with the snake | `-100` / `-150` |
| Move | from `-2.0` to `+0.1` based on progress and loop behavior |
| Episode timeout | `-10` |
| Eat a red apple with only two cells remaining | `-100` and end the episode |

A successful green-apple pickup adds five points and resets the episode timer.
Eating a red apple can reduce the snake's length but does not affect the score.

## State and network

The state interpreter creates a 20-value input vector:

- 12 radar values: green-apple presence, wall distance, and body distance in
  four directions;
- 4 direction values: current movement direction;
- 4 immediate-danger values: danger immediately up, down, left, and right.

The network has:

- 20 input neurons;
- 256 neurons in the first hidden layer;
- 128 neurons in the second hidden layer;
- 4 output neurons, one for each direction.

## Requirements

- Python 3.10 or newer
- PyTorch
- NumPy
- Pygame

Install the dependencies:

```bash
python -m pip install torch numpy pygame
```

## Running the project

### Command-line interface

Run the default training session:

```bash
python src/main.py
```

Run 1,000 sessions on a 10-by-10 board with graphics enabled:

```bash
python src/main.py -sessions 1000 -visual on 10
```

Load a checkpoint and evaluate it without learning:

```bash
python src/main.py -load models/5000sess.pth -sessions 10 -dontlearn -visual on 10
```

Run headless for faster training:

```bash
python src/main.py -sessions 5000 -visual off 10
```

Enable one-step console inspection:

```bash
python src/main.py -sessions 10 -visual off -step-by-step 10
```

### Pygame menu

The graphical menu can be started with:

```bash
python src/gui.py
```

It provides screens for configuring sessions, board size, learning mode, model
loading, and model saving, as well as a results screen with aggregate statistics
and a score chart.

## Command-line arguments

| Argument | Default | Description |
|---|---|---|
| `-sessions` | `1000` | Number of games to run |
| `-save` | `models/model.pth` | Where to save newly generated best models |
| `-load` | none | Pre-trained `.pth` checkpoint to load |
| `-visual on/off` | `on` | Enable or disable Pygame rendering |
| `-dontlearn` | disabled | Disable training and epsilon-greedy exploration |
| `-step-by-step` | disabled | Pause after each move |
| positional `board_size` | `10` | Board width and height |

When `-dontlearn` is enabled, the agent sets epsilon to zero and uses the loaded
or randomly initialized network only for action selection.

## Model files

The repository includes checkpoints in `models/`. For example:

```text
10sess.pth
100sess.pth
5000sess.pth
5000model.pth
10000sess.pth
10000session.pth
```

To evaluate a checkpoint, use:

```bash
python src/main.py -load models/10000sess.pth -dontlearn -sessions 10 -visual on 10
```

During learning, a new checkpoint is saved whenever the agent exceeds its
current record.

## Project structure

```text
Learn2Slither/
├── src/
│   ├── main.py          # Command-line entry point
│   ├── gui.py           # Pygame menu and GUI runner
│   ├── environment.py   # Snake environment and Pygame rendering
│   ├── agent.py         # DQN agent, epsilon schedule, and replay memory
│   ├── interpreter.py   # Converts environment state to network input
│   └── interface.py     # PyTorch network and Q-learning trainer
├── models/              # Saved model checkpoints
├── requirements.txt     # Project dependency file
└── README.md
```

## Training details

- Replay memory: up to 100,000 transitions
- Replay batch: 1024 transitions
- Learning rate: `0.001`
- Discount factor (gamma): `0.99`
- Optimizer: Adam
- Loss function: mean squared error
- Epsilon starts at 1 and decays from approximately 80 toward 0 as games finish

The environment ends an episode after `100 * board_size` frames without success
or when the snake collides with a wall or itself.



