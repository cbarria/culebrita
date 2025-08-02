# 🐍 Snake Multiplayer - Snake Game

A multiplayer snake game for Windows developed in Python with Pygame.

## 🎮 Features

- **Local multiplayer**: Two players on the same keyboard
- **Countdown**: 3 seconds of preparation before starting
- **Progressive speed**: Starts slow (5 FPS) and increases to normal speed (10 FPS) after 30 seconds
- **Time limit**: 5 minutes maximum per game
- **Improved collision detection**: Precise system that avoids false collisions
- **Debug mode**: Press F1 to activate/deactivate debug messages
- **Modern interface**: Grid, real-time scores, speed and time indicators

## 🚀 Installation

### Option 1: Automatic installer (Recommended)
```bash
# Run the installer
install.bat
```

### Option 2: Manual installation
```bash
# Install dependencies
pip install -r requirements.txt
```

## 🎯 How to play

### Run the game
```bash
# Option 1: Use the run script
run.bat

# Option 2: Run directly
python snake_multiplayer.py
```

### Controls

**Player 1 (Green):**
- **W**: Up
- **S**: Down  
- **A**: Left
- **D**: Right

**Player 2 (Blue):**
- **↑**: Up
- **↓**: Down
- **←**: Left
- **→**: Right

**Game controls:**
- **R**: Restart (when game ends)
- **ESC**: Exit
- **F1**: Activate/deactivate debug mode

## 🏆 Game rules

1. **Objective**: Eat the food (red dots) to grow and earn points
2. **Collisions**: Avoid hitting:
   - The borders of the game area
   - Your own body
   - The other snake's body
3. **Scoring**: Each food is worth 10 points
4. **Time limit**: 5 minutes per game
5. **Winner**: The player with the most points at the end

## 🔧 Technical features

### Game speed
- **Initial**: 5 FPS (slow for easier control)
- **Normal**: 10 FPS (after 30 seconds)
- **Visual indicator**: Shows current speed on screen

### Collision system
- **Precise detection**: Excludes the moving tail to avoid false collisions
- **Head collision**: Both snakes die if they collide head to head
- **Body collision**: Only the snake that hits dies

### Debug mode
- **F1**: Activate/deactivate
- **Informative messages**: Explains exactly what caused the game to end
- **Visual indicator**: "DEBUG: ON" in the bottom right corner

## 📁 Project structure

```
shitblocks/
├── snake_multiplayer.py      # Main game (final version)
├── requirements.txt          # Python dependencies
├── install.bat              # Automatic installer
├── run.bat                  # Game runner
└── README.md               # This file
```

## 🐛 Troubleshooting

### Problem: "Python is not installed"
**Solution**: Install Python from [python.org](https://python.org)

### Problem: "pygame is not installed"
**Solution**: Run `install.bat` or `pip install pygame`

### Problem: Game doesn't respond
**Solution**: 
- Make sure the game window is active
- Check that no other programs are using the keys

### Problem: Strange collisions
**Solution**: 
- The collision system has been improved to avoid false positives
- If it persists, activate debug mode (F1) to see what's happening

## 🎨 Customization

### Change speed
Edit the constants in `snake_multiplayer.py`:
```python
INITIAL_SPEED = 5      # Initial speed
NORMAL_SPEED = 10      # Normal speed
SPEED_INCREASE_AFTER = 30  # Seconds to change speed
```

### Change time limit
```python
GAME_TIME_LIMIT = 300  # Time in seconds (5 minutes)
```

### Change countdown
```python
COUNTDOWN_SECONDS = 3   # Preparation seconds
```

## 📝 Version history

### v2.0 (Final)
- ✅ 3-second countdown
- ✅ Progressive speed (5 → 10 FPS)
- ✅ 5-minute time limit
- ✅ Improved collision system
- ✅ Debug mode with F1
- ✅ Enhanced interface with indicators

### v1.0 (Initial)
- ✅ Basic multiplayer
- ✅ WASD and arrow controls
- ✅ Scoring system

## 🤝 Contributing

If you find bugs or want to add features:
1. Activate debug mode (F1)
2. Reproduce the problem
3. Check debug messages in console
4. Report the problem with details

---

**Enjoy the game! 🐍🎮** 