# Interactive Pathfinding & Algorithm Visualizer

A comprehensive Python desktop application for visualizing pathfinding algorithms (BFS, DFS, Dijkstra, A*) and search algorithms (Linear Search, Binary Search) with real-time step-by-step animation and performance metrics.

**Course:** CSM216 - Core Python & OOP  
**Technologies:** Python, Pygame

---

## 📁 Project Structure

```
python-project/
├── main.py                 # Main application controller & Pygame loop
├── config.py               # Centralized constants (colors, sizes, speeds, etc.)
├── grid.py                 # Grid & Cell classes for pathfinding
├── algorithms.py           # Step-by-step generators for BFS, DFS, Dijkstra, A*
├── search_visualizer.py    # Linear & Binary Search visualization
├── ui.py                   # Reusable UI components (buttons, panels, tabs)
├── requirements.txt        # Dependencies
└── README.md               # This file
```

---

## 🚀 Installation & Running

### Prerequisites
- Python 3.8+
- pip

### Install Dependencies
```bash
pip install pygame>=2.5.0
```

### Run the Application
```bash
python main.py
```

Or from your IDE: Right-click `main.py` → **Run**

---

## 🎮 Controls & Usage

### Global Shortcuts
| Key | Action |
|-----|--------|
| `SPACE` | Run / Pause animation |
| `S` | Single step |
| `R` | Reset current visualization |
| `Ctrl+1` | Switch to **Grid Pathfinding** tab |
| `Ctrl+2` | Switch to **Linear vs Binary Search** tab |
| `Q` / `W` / `E` / `F` | Set speed: **Slow** / **Medium** / **Fast** / **Instant** |

---

### Mode 1: Grid Pathfinding (`Ctrl+1`)

#### Algorithm Selection
Click **BFS**, **DFS**, **Dijkstra**, or **A*** buttons to choose algorithm.

#### Grid Interaction
| Key | Action |
|-----|--------|
| `1` | **Set Start** mode — click a cell to place start (green) |
| `2` | **Set Goal** mode — click a cell to place goal (red) |
| `3` | **Draw Wall** mode — click/drag to toggle walls (dark) |
| `C` | Clear all walls |
| `M` | Generate random maze (30% density) |
| `P` | Generate perfect maze (DFS carving) |

#### Visual Legend
- 🟢 **Green** — Start node
- 🔴 **Red** — Goal node
- ⬛ **Dark** — Wall / Obstacle
- 🔵 **Blue** — Visited nodes
- 🟡 **Amber** — Frontier (queue/stack/open set)
- 🟣 **Purple** — Final shortest path
- 🟡 **Yellow** — Currently processing node

#### Algorithm Characteristics
| Algorithm | Time Complexity | Space Complexity | Optimal? | Complete? |
|-----------|-----------------|------------------|----------|-----------|
| **BFS** | O(V + E) | O(V) | ✅ Yes | ✅ Yes |
| **DFS** | O(V + E) | O(V) | ❌ No | ✅ Yes |
| **Dijkstra** | O((V + E) log V) | O(V) | ✅ Yes | ✅ Yes |
| **A*** | O(b^d) | O(b^d) | ✅ Yes* | ✅ Yes |

*With admissible heuristic (Manhattan distance used)

---

### Mode 2: Linear vs Binary Search (`Ctrl+2`)

#### Algorithm Selection
Click **Linear** or **Binary** buttons.

#### Array Controls
| Button | Action |
|--------|--------|
| **Random Array** | Generate new unsorted array |
| **Sorted Array** | Generate new sorted array |
| **Sort Array** | Sort current array in-place |
| **Target Value** | Enter search target (numeric input) |

#### Search Execution
- **Run Search** — Start auto-stepping
- **Step** — Single comparison step
- **Reset** — Clear search state, keep array

#### Visual Indicators
- 🟡 **Yellow** — Current element being checked
- 🟠 **Orange** — Binary search bounds (low/high)
- 🟢 **Green** — Target found
- ⚪ **Gray** — Already checked (Linear Search)

#### Algorithm Characteristics
| Algorithm | Time Complexity | Space Complexity | Requires Sorted? |
|-----------|-----------------|------------------|------------------|
| **Linear Search** | O(n) | O(1) | ❌ No |
| **Binary Search** | O(log n) | O(1) | ✅ Yes |

> ⚠️ **Binary Search Warning**: If you run Binary Search on an unsorted array, the app shows a clear error message and offers a **"Sort Array"** button.

---

## 📚 Course Outcome Mapping (CSM216)

| Course Outcome | Project Component |
|----------------|-------------------|
| **CO1**: Core Python syntax, data structures, functions | All modules; type hints, dataclasses, generators |
| **CO2**: Object-Oriented Programming (classes, inheritance, encapsulation) | `Cell`, `Grid`, `SearchVisualizer`, UI component classes |
| **CO3**: Pygame graphics, event loop, animation | `main.py`, `ui.py`, `grid.py` rendering |
| **CO4**: Algorithm implementation & analysis | `algorithms.py` (BFS/DFS/Dijkstra/A*), `search_visualizer.py` |
| **CO5**: Complexity analysis (Big-O) | HUD displays, theoretical complexity reference |

---

## 🏗️ Architecture Highlights

### Modular Design
- **Zero circular imports** — Clean dependency graph
- **Type hints throughout** — Full mypy compatibility
- **Generator-based algorithms** — Yield control each step for smooth animation
- **Separation of concerns** — Logic, rendering, UI, config all separate

### Reliability Features
- **Responsive event loop** — `clock.tick(FPS)`, `pygame.event.pump()`
- **Graceful Matplotlib handling** — Non-blocking charts, 'Agg' backend for thread safety
- **Input validation** — Empty grids, blocked targets, unsorted array detection
- **No audio dependencies** — Pure visual feedback

### Extensibility
- Add new algorithms in `algorithms.py` → register in `ALGORITHMS` dict
- New UI components in `ui.py` — `Button`, `TabBar`, `HUDPanel` reusable
- Configuration via `config.py` — Single source of truth

---

## 🔧 Configuration

Edit `config.py` to customize:
- Window size, FPS, grid dimensions
- Color palette (dark theme default)
- Animation speed presets
- Font sizes
- Keyboard bindings

---

## 🐛 Troubleshooting

### "Module not found" errors
```bash
pip install pygame>=2.5.0
```

### Pygame window doesn't respond
- Ensure no other fullscreen app captures input
- Check `pygame.event.get()` is called (it is in `handle_events()`)

### Import errors when running from subdirectory
```bash
cd python-project
python main.py
```
The `os.chdir()` in `main()` ensures correct import paths.

---

## 📄 License

Educational project for CSM216 course. Free to use and modify for learning purposes.

---

## 🤝 Contributing

This is a course project, but suggestions welcome! Areas for extension:
- Bidirectional search
- Jump Point Search
- More maze generation algorithms
- Theme customization UI