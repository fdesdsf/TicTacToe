import tkinter as tk
from itertools import cycle
from tkinter import font
from typing import NamedTuple
import random
import winsound  # For playing sounds
import shelve
import math
import time

# Sound file paths (UPDATE THESE WITH YOUR ACTUAL PATHS)
SOUND_WIN = r"C:\Users\lenovo\Desktop\Y4 Assignment\SEM 1\Computer Game Programming\TicTacToe\win.wav"
SOUND_TIE = r"C:\Users\lenovo\Desktop\Y4 Assignment\SEM 1\Computer Game Programming\TicTacToe\tie.wav"
SOUND_LOSE = r"C:\Users\lenovo\Desktop\Y4 Assignment\SEM 1\Computer Game Programming\TicTacToe\lose.wav"

class Player(NamedTuple):
    label: str
    color: str

class Move(NamedTuple):
    row: int
    col: int
    label: str = ""

class Theme(NamedTuple):
    bg_color: str
    fg_color: str
    button_bg: str
    button_fg: str
    button_active_bg: str
    highlight_color: str

LIGHT_THEME = Theme(
    bg_color='lightblue',
    fg_color='darkblue',
    button_bg='white',
    button_fg='black',
    button_active_bg='lightgreen',
    highlight_color='lightblue'
)

DARK_THEME = Theme(
    bg_color='#2c3e50',
    fg_color='#ecf0f1',
    button_bg='#34495e',
    button_fg='#ecf0f1',
    button_active_bg='#7f8c8d',
    highlight_color='#3498db'
)

BOARD_SIZE = 3
DEFAULT_PLAYERS = (
    Player(label="X", color="blue"),   # Human player
    Player(label="O", color="green"),  # AI player
)

class AnimationManager:
    @staticmethod
    def fade_widget(widget, target_bg, steps=20, duration=300):
        """Fade animation for widget background"""
        def fade_step(step):
            if step <= steps:
                # Calculate intermediate color
                ratio = step / steps
                current_bg = AnimationManager.interpolate_color(widget.cget('bg'), target_bg, ratio)
                widget.config(bg=current_bg)
                widget.after(duration // steps, lambda: fade_step(step + 1))
        
        fade_step(0)
    
    @staticmethod
    def interpolate_color(color1, color2, ratio):
        """Interpolate between two colors"""
        if isinstance(color1, str) and color1.startswith('#'):
            r1, g1, b1 = int(color1[1:3], 16), int(color1[3:5], 16), int(color1[5:7], 16)
        else:
            # For named colors, use a simple approach
            return color2 if ratio > 0.5 else color1
            
        if isinstance(color2, str) and color2.startswith('#'):
            r2, g2, b2 = int(color2[1:3], 16), int(color2[3:5], 16), int(color2[5:7], 16)
        else:
            return color2 if ratio > 0.5 else color1
            
        r = int(r1 + (r2 - r1) * ratio)
        g = int(g1 + (g2 - g1) * ratio)
        b = int(b1 + (b2 - b1) * ratio)
        
        return f'#{r:02x}{g:02x}{b:02x}'
    
    @staticmethod
    def scale_animation(widget, start_scale=0.1, end_scale=1.0, steps=10, duration=200):
        """Scale animation for widgets - fixed font parsing"""
        try:
            original_font = widget.cget('font')
            
            # Handle different font formats safely
            if isinstance(original_font, str):
                # Try to extract font size from string representation
                font_parts = original_font.split()
                font_size = 36  # Default size for game buttons
                for part in font_parts:
                    if part.isdigit():
                        font_size = int(part)
                        break
            elif hasattr(original_font, 'actual'):
                # It's a Font object
                font_info = original_font.actual()
                font_size = font_info.get('size', 36)
            else:
                font_size = 36  # Fallback default
            
            def scale_step(step):
                if step <= steps:
                    scale = start_scale + (end_scale - start_scale) * (step / steps)
                    current_size = max(1, int(font_size * scale))
                    
                    # Create new font with scaled size
                    if isinstance(original_font, str):
                        # Reconstruct font string with new size
                        font_parts = original_font.split()
                        new_font_parts = []
                        for part in font_parts:
                            if part.isdigit():
                                new_font_parts.append(str(current_size))
                            else:
                                new_font_parts.append(part)
                        new_font = ' '.join(new_font_parts)
                    else:
                        # Create new Font object
                        font_info = original_font.actual()
                        new_font = font.Font(
                            family=font_info.get('family', 'Helvetica'),
                            size=current_size,
                            weight=font_info.get('weight', 'normal')
                        )
                    
                    widget.config(font=new_font)
                    widget.after(duration // steps, lambda: scale_step(step + 1))
                else:
                    # Reset to original font
                    widget.config(font=original_font)
            
            scale_step(0)
            
        except Exception as e:
            print(f"Scale animation error: {e}")
            # Fallback: just set the text without animation
            widget.config(text=widget.cget('text'))
    
    @staticmethod
    def typewriter_effect(label, text, delay=50):
        """Typewriter animation for text"""
        label.config(text="")
        full_text = text
        
        def type_step(index):
            if index <= len(full_text):
                current_text = full_text[:index]
                label.config(text=current_text)
                label.after(delay, lambda: type_step(index + 1))
        
        type_step(0)
    
    @staticmethod
    def pulse_animation(widget, original_bg, pulse_color, steps=10, duration=1000):
        """Pulsing animation for widgets"""
        def pulse_step(step):
            if step <= steps * 2:  # Go back and forth
                progress = (step % steps) / steps
                if step >= steps:
                    progress = 1 - progress
                current_bg = AnimationManager.interpolate_color(original_bg, pulse_color, progress)
                widget.config(bg=current_bg)
                widget.after(duration // (steps * 2), lambda: pulse_step(step + 1))
            else:
                widget.config(bg=original_bg)
        
        pulse_step(0)
    
    @staticmethod
    def simple_scale_animation(widget, start_scale=0.1, end_scale=1.0, steps=10, duration=200):
        """Simplified scale animation that doesn't modify fonts"""
        original_width = widget.cget('width')
        original_height = widget.cget('height')
        
        def scale_step(step):
            if step <= steps:
                scale = start_scale + (end_scale - start_scale) * (step / steps)
                # Use a visual effect instead of font scaling
                if step % 2 == 0:  # Blink effect
                    widget.config(bg=widget.cget('activebackground'))
                else:
                    widget.config(bg=widget.cget('bg'))
                widget.after(duration // steps, lambda: scale_step(step + 1))
            else:
                widget.config(bg=widget.cget('bg'))
        
        scale_step(0)

class TicTacToeGame:
    def __init__(self, players=DEFAULT_PLAYERS, board_size=BOARD_SIZE, difficulty="medium"):
        self._players = cycle(players)
        self.board_size = board_size
        self.current_player = next(self._players)
        self.winner_combo = []
        self._current_moves = []
        self._has_winner = False
        self._winning_combos = []
        self.difficulty = difficulty
        self._setup_board()

    def _setup_board(self):
        self._current_moves = [
            [Move(row, col) for col in range(self.board_size)]
            for row in range(self.board_size)
        ]
        self._winning_combos = self._get_winning_combos()

    def _get_winning_combos(self):
        rows = [[(move.row, move.col) for move in row] for row in self._current_moves]
        columns = [list(col) for col in zip(*rows)]
        first_diagonal = [row[i] for i, row in enumerate(rows)]
        second_diagonal = [col[j] for j, col in enumerate(reversed(columns))]
        return rows + columns + [first_diagonal, second_diagonal]

    def toggle_player(self):
        self.current_player = next(self._players)

    def is_valid_move(self, move):
        row, col = move.row, move.col
        return (self._current_moves[row][col].label == "") and not self._has_winner

    def process_move(self, move):
        row, col = move.row, move.col
        self._current_moves[row][col] = move
        for combo in self._winning_combos:
            results = set(self._current_moves[n][m].label for n, m in combo)
            if (len(results) == 1) and ("" not in results):
                self._has_winner = True
                self.winner_combo = combo
                break

    def has_winner(self):
        return self._has_winner

    def is_tied(self):
        no_winner = not self._has_winner
        played_moves = (move.label for row in self._current_moves for move in row)
        return no_winner and all(played_moves)

    def reset_game(self):
        self._current_moves = [
            [Move(row, col) for col in range(self.board_size)]
            for row in range(self.board_size)
        ]
        self._has_winner = False
        self.winner_combo = []

    # Minimax algorithm for the perfect AI
    def _minimax(self, board, depth, is_maximizing):
        # Check for terminal states within the recursive call
        for combo in self._winning_combos:
            results = set(board[n][m].label for n, m in combo)
            if (len(results) == 1) and ("" not in results):
                if "O" in results: # AI wins
                    return 1
                elif "X" in results: # Human wins
                    return -1

        if all(move.label != "" for row in board for move in row):
            return 0  # Tie

        if is_maximizing:
            best_score = -float('inf')
            for row in range(self.board_size):
                for col in range(self.board_size):
                    if board[row][col].label == "":
                        board[row][col] = Move(row, col, "O")
                        score = self._minimax(board, depth + 1, False)
                        board[row][col] = Move(row, col) # Undo move
                        best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for row in range(self.board_size):
                for col in range(self.board_size):
                    if board[row][col].label == "":
                        board[row][col] = Move(row, col, "X")
                        score = self._minimax(board, depth + 1, True)
                        board[row][col] = Move(row, col) # Undo move
                        best_score = min(score, best_score)
            return best_score

    def get_ai_move(self):
        if self.difficulty == "easy":
            # Simple random move
            available_moves = [(m.row, m.col) for row in self._current_moves for m in row if m.label == ""]
            return random.choice(available_moves) if available_moves else None
        
        elif self.difficulty == "medium":
            # Rule-based logic from your original code
            for combo in self._winning_combos:
                move = self._find_winning_move(combo, "O")
                if move: return move
            for combo in self._winning_combos:
                move = self._find_winning_move(combo, "X")
                if move: return move
            if self._current_moves[1][1].label == "": return (1, 1)
            corners = [(0, 0), (0, 2), (2, 0), (2, 2)]
            available_corners = [c for c in corners if self._current_moves[c[0]][c[1]].label == ""]
            if available_corners: return random.choice(available_corners)
            available_moves = [(m.row, m.col) for row in self._current_moves for m in row if m.label == ""]
            return random.choice(available_moves) if available_moves else None
        
        elif self.difficulty == "hard":
            # Minimax algorithm for perfect play
            best_score = -float('inf')
            best_move = None
            for row in range(self.board_size):
                for col in range(self.board_size):
                    if self._current_moves[row][col].label == "":
                        self._current_moves[row][col] = Move(row, col, "O")
                        score = self._minimax(self._current_moves, 0, False)
                        self._current_moves[row][col] = Move(row, col)
                        if score > best_score:
                            best_score = score
                            best_move = (row, col)
            return best_move

    def _find_winning_move(self, combo, player_label):
        moves = [(self._current_moves[n][m].label, (n, m)) for n, m in combo]
        if [label for label, _ in moves].count(player_label) == 2:
            for label, pos in moves:
                if label == "":
                    return pos
        return None

class MainApplication(tk.Tk):
    def __init__(self, *args, **kwargs):
        tk.Tk.__init__(self, *args, **kwargs)
        self.title("Tic-Tac-Toe")
        self.geometry("400x500")
        
        self.stats = shelve.open('tictactoe_stats.db')
        if 'wins' not in self.stats: self.stats['wins'] = 0
        if 'losses' not in self.stats: self.stats['losses'] = 0
        if 'ties' not in self.stats: self.stats['ties'] = 0

        # Container for all frames/scenes
        container = tk.Frame(self)
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}
        self.game = None
        self.current_difficulty = "medium"
        self.series_length = 3
        self.human_score = 0
        self.ai_score = 0
        self.human_name = "Human"
        self.current_theme = LIGHT_THEME
        self.current_frame = None

        # Initialize all the scenes
        for F in (WelcomeScreen, StartPage, SeriesPage, GamePage, RoundEndScreen, SeriesEndScreen, StatsPage, SettingsPage, InstructionsPage):
            frame = F(container, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(WelcomeScreen)

    def show_frame(self, cont, direction="none"):
        frame = self.frames[cont]
        
        # Remove any existing placement
        frame.place_forget()
        frame.grid(row=0, column=0, sticky="nsew")
        frame.tkraise()
        
        # Update the theme when a page is shown
        if cont in [WelcomeScreen, StartPage, RoundEndScreen, SeriesEndScreen, StatsPage, SettingsPage, InstructionsPage]:
            if cont == RoundEndScreen or cont == SeriesEndScreen:
                frame.display_result(None, None, None, self.current_theme)
            elif cont == StatsPage:
                frame.display_stats(None, self.current_theme)
            elif cont == SettingsPage:
                frame.setup_ui()
            else:
                frame.setup_ui()
        
        self.current_frame = cont

    def show_start_page(self):
        self.show_frame(StartPage)

    def show_series_page(self, difficulty, human_name, theme):
        self.current_difficulty = difficulty
        self.human_name = human_name if human_name else "Human"
        self.current_theme = DARK_THEME if theme == 'dark' else LIGHT_THEME
        self.show_frame(SeriesPage)

    def start_new_series(self, series_length):
        self.human_score = 0
        self.ai_score = 0
        self.series_length = series_length
        self.start_new_game()

    def start_new_game(self):
        self.game = TicTacToeGame(difficulty=self.current_difficulty)
        self.frames[GamePage].setup_game(self.game, self.human_name, self.current_theme)
        self.show_frame(GamePage)

    def show_round_end_screen(self, message, color):
        self.frames[RoundEndScreen].display_result(message, color, False, self.current_theme)
        self.show_frame(RoundEndScreen)

    def show_series_end_screen(self, message, color):
        # Update persistent stats
        if self.human_score > self.ai_score:
            self.stats['wins'] += 1
        elif self.ai_score > self.human_score:
            self.stats['losses'] += 1
        else:
            self.stats['ties'] += 1
        self.stats.sync()

        message = f"{message}\n\nFinal Score: {self.human_name} {self.human_score} - {self.ai_score} AI"
        self.frames[SeriesEndScreen].display_result(message, color, True, self.current_theme)
        self.show_frame(SeriesEndScreen)

    def show_stats_page(self):
        stats_message = f"Wins: {self.stats['wins']}\nLosses: {self.stats['losses']}\nTies: {self.stats['ties']}"
        self.frames[StatsPage].display_stats(stats_message, self.current_theme)
        self.show_frame(StatsPage)

    def show_settings_page(self):
        self.show_frame(SettingsPage)

    def show_instructions_page(self):
        self.show_frame(InstructionsPage)

    def close(self):
        self.stats.close()
        self.destroy()

class WelcomeScreen(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        # Clear existing widgets to re-render for theme changes
        for widget in self.winfo_children():
            widget.destroy()

        theme = self.controller.current_theme
        self.config(bg=theme.bg_color)

        title_label = tk.Label(
            self,
            text="",
            font=font.Font(size=40, weight="bold", family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        title_label.pack(pady=40)
        
        # Typewriter effect for title
        AnimationManager.typewriter_effect(title_label, "Welcome to\nTic-Tac-Toe!", 80)

        start_button = tk.Button(
            self,
            text="Start Game",
            font=font.Font(size=18, weight="bold"),
            bg=theme.button_active_bg,
            fg=theme.fg_color,
            relief="raised",
            command=self.controller.show_start_page
        )
        start_button.pack(pady=20)
        
        # Add hover animation
        def on_enter(e):
            AnimationManager.pulse_animation(e.widget, theme.button_active_bg, theme.highlight_color)
        def on_leave(e):
            e.widget.config(bg=theme.button_active_bg)
        
        start_button.bind("<Enter>", on_enter)
        start_button.bind("<Leave>", on_leave)

        instructions_button = tk.Button(
            self,
            text="How to Play",
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            relief="raised",
            command=self.controller.show_instructions_page
        )
        instructions_button.pack(pady=10)

        stats_button = tk.Button(
            self,
            text="View Stats",
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            relief="raised",
            command=self.controller.show_stats_page
        )
        stats_button.pack(pady=10)

        settings_button = tk.Button(
            self,
            text="Settings",
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            relief="raised",
            command=self.controller.show_settings_page
        )
        settings_button.pack(pady=10)

class StartPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        
        self.name_var = tk.StringVar(value="")
        self.difficulty_var = tk.StringVar(value="medium")
        self.theme_var = tk.StringVar(value="light")

        self.setup_ui()

    def setup_ui(self):
        # Clear existing widgets to re-render for theme changes
        for widget in self.winfo_children():
            widget.destroy()

        theme = self.controller.current_theme
        self.config(bg=theme.bg_color)

        title_label = tk.Label(
            self,
            text="Game Setup",
            font=font.Font(size=30, weight="bold", family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        title_label.pack(pady=20)
        
        name_label = tk.Label(
            self,
            text="Your Name:",
            font=font.Font(size=14, family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        name_label.pack(pady=5)
        name_entry = tk.Entry(
            self,
            textvariable=self.name_var,
            font=font.Font(size=14),
            relief="groove",
            justify="center",
            width=20
        )
        name_entry.pack(pady=5)

        difficulty_label = tk.Label(
            self,
            text="Choose Difficulty:",
            font=font.Font(size=18, family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        difficulty_label.pack(pady=10)

        difficulties = ["easy", "medium", "hard"]
        for d in difficulties:
            button = tk.Radiobutton(
                self,
                text=d.capitalize(),
                variable=self.difficulty_var,
                value=d,
                font=font.Font(size=14),
                bg=theme.button_bg,
                fg=theme.button_fg,
                selectcolor=theme.button_active_bg,
                indicatoron=0,  # Make the button look like a checkbox
                relief="raised",
                width=10
            )
            button.pack(pady=5)
            
        theme_label = tk.Label(
            self,
            text="Choose Theme:",
            font=font.Font(size=14, family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        theme_label.pack(pady=10)
        
        theme_options = ["light", "dark"]
        for t in theme_options:
            button = tk.Radiobutton(
                self,
                text=t.capitalize(),
                variable=self.theme_var,
                value=t,
                font=font.Font(size=14),
                bg=theme.button_bg,
                fg=theme.button_fg,
                selectcolor=theme.button_active_bg,
                indicatoron=0, # Make the button look like a checkbox
                relief="raised",
                width=10
            )
            button.pack(pady=5)

        next_button = tk.Button(
            self,
            text="Next",
            font=font.Font(size=18, weight="bold"),
            bg=theme.button_active_bg,
            fg=theme.fg_color,
            relief="raised",
            command=self.go_to_series_page
        )
        next_button.pack(pady=20)
        
        back_button = tk.Button(
            self,
            text="Back to Welcome",
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            relief="raised",
            command=lambda: self.controller.show_frame(WelcomeScreen)
        )
        back_button.pack(pady=10)

    def go_to_series_page(self):
        self.controller.show_series_page(self.difficulty_var.get(), self.name_var.get(), self.theme_var.get())

class SeriesPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        self.series_length = tk.IntVar(value=3)
        self.setup_ui()

    def setup_ui(self):
        for widget in self.winfo_children():
            widget.destroy()

        theme = self.controller.current_theme
        self.config(bg=theme.bg_color)
        
        series_label = tk.Label(
            self,
            text="Choose Series Length:",
            font=font.Font(size=18, family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        series_label.pack(pady=40)

        series_options = [3, 5]

        for s in series_options:
            button = tk.Radiobutton(
                self,
                text=f"Best of {s}",
                variable=self.series_length,
                value=s,
                font=font.Font(size=14),
                bg=theme.button_bg,
                fg=theme.button_fg,
                selectcolor=theme.button_active_bg,
                indicatoron=0,
                relief="raised",
                width=10
            )
            button.pack(pady=5)

        start_button = tk.Button(
            self,
            text="Start Game",
            font=font.Font(size=18, weight="bold"),
            bg=theme.button_active_bg,
            fg=theme.fg_color,
            relief="raised",
            command=self.start_game
        )
        start_button.pack(pady=30)

        back_button = tk.Button(
            self,
            text="Back",
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            relief="raised",
            command=lambda: self.controller.show_frame(StartPage)
        )
        back_button.pack(pady=10)

    def start_game(self):
        self.controller.start_new_series(self.series_length.get())

class GamePage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self._cells = {}
        self._game = None

        display_frame = tk.Frame(master=self)
        display_frame.pack(fill=tk.X)
        self.display = tk.Label(
            master=display_frame,
            text="Ready?",
            font=font.Font(size=28, weight="bold", family="Helvetica")
        )
        self.display.pack(pady=10)

        score_frame = tk.Frame(master=self)
        score_frame.pack(fill=tk.X)
        self.human_score_label = tk.Label(
            master=score_frame,
            font=font.Font(size=16)
        )
        self.human_score_label.pack(side=tk.LEFT, padx=20)
        self.ai_score_label = tk.Label(
            master=score_frame,
            text="AI (O): 0",
            font=font.Font(size=16)
        )
        self.ai_score_label.pack(side=tk.RIGHT, padx=20)

        self.grid_frame = tk.Frame(master=self)
        self.grid_frame.pack(pady=20)

        # Add a pause button
        pause_button = tk.Button(
            self,
            text="Pause",
            font=font.Font(size=12),
            command=self.pause_game
        )
        pause_button.pack(pady=10)

    def setup_game(self, game, human_name, theme):
        self._game = game
        self.human_name = human_name
        self.theme = theme

        self.config(bg=theme.bg_color)
        self.display.config(bg=theme.bg_color, fg=theme.fg_color)
        self.human_score_label.config(bg=theme.bg_color, fg=theme.fg_color)
        self.ai_score_label.config(bg=theme.bg_color, fg=theme.fg_color)
        self.grid_frame.config(bg=theme.bg_color)
        
        self.human_score_label.config(text=f"{self.human_name} (X): 0")
        
        self._create_board_grid()
        self.reset_board()
        self.update_scores()

    def _create_board_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()
        
        self._cells = {}
        for row in range(self._game.board_size):
            self.grid_frame.rowconfigure(row, weight=1, minsize=50)
            self.grid_frame.columnconfigure(row, weight=1, minsize=75)
            for col in range(self._game.board_size):
                button = tk.Button(
                    master=self.grid_frame,
                    text="",
                    font=font.Font(size=36, weight="bold", family="Helvetica"),
                    bg=self.theme.button_bg,
                    fg=self.theme.button_fg,
                    width=3,
                    height=2,
                    highlightbackground=self.theme.highlight_color,
                    activebackground=self.theme.button_active_bg
                )
                self._cells[button] = (row, col)
                button.bind("<ButtonPress-1>", self.play)
                button.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")

    def play(self, event):
        clicked_btn = event.widget
        row, col = self._cells[clicked_btn]
        move = Move(row, col, self._game.current_player.label)
        if self._game.is_valid_move(move):
            # Use simple animation instead of font scaling
            self._simple_animate_move(clicked_btn)
            self._game.process_move(move)

            if self._game.is_tied():
                self._update_display(msg="Tied game!", color="red")
                winsound.PlaySound(SOUND_TIE, winsound.SND_FILENAME | winsound.SND_ASYNC)
                self.after(1000, lambda: self.controller.show_round_end_screen("Tied game!", "red"))
            elif self._game.has_winner():
                self._animate_win_line()
                msg = f'Player "{self._game.current_player.label}" won!'
                color = self._game.current_player.color
                self._update_display(msg, color)
                if self._game.current_player.label == "X":
                    self.controller.human_score += 1
                    winsound.PlaySound(SOUND_WIN, winsound.SND_FILENAME | winsound.SND_ASYNC)
                else:
                    self.controller.ai_score += 1
                    winsound.PlaySound(SOUND_LOSE, winsound.SND_FILENAME | winsound.SND_ASYNC)
                self.animate_score_update()
                
                # Check if series is over
                if self.controller.human_score >= (self.controller.series_length // 2) + 1 or self.controller.ai_score >= (self.controller.series_length // 2) + 1:
                    self.after(1500, lambda: self.controller.show_series_end_screen(msg, color))
                else:
                    self.after(1500, lambda: self.controller.show_round_end_screen(msg, color))
            else:
                self._game.toggle_player()
                if self._game.current_player.label == "O":
                    self.after(800, self._handle_ai_move)

    def _simple_animate_move(self, button):
        """Simple animation without font scaling"""
        original_bg = button.cget('bg')
        original_text = button.cget('text')
        
        # Set the move immediately
        button.config(text=self._game.current_player.label, fg=self._game.current_player.color)
        
        # Add a quick color flash effect
        def flash_step(step):
            if step < 3:
                if step % 2 == 0:
                    button.config(bg=self.theme.highlight_color)
                else:
                    button.config(bg=original_bg)
                button.after(100, lambda: flash_step(step + 1))
            else:
                button.config(bg=original_bg)
        
        flash_step(0)

    def _animate_win_line(self):
        """Animate the winning line with pulsing effect"""
        for row, col in self._game.winner_combo:
            btn = [button for button, pos in self._cells.items() if pos == (row, col)][0]
            AnimationManager.pulse_animation(btn, self.theme.highlight_color, self.theme.button_active_bg, 15, 2000)

    def animate_score_update(self):
        """Animate score updates with simple flash"""
        def flash_labels():
            original_human_bg = self.human_score_label.cget('bg')
            original_ai_bg = self.ai_score_label.cget('bg')
            
            self.human_score_label.config(bg=self.theme.highlight_color)
            self.ai_score_label.config(bg=self.theme.highlight_color)
            
            self.after(300, lambda: [
                self.human_score_label.config(bg=original_human_bg),
                self.ai_score_label.config(bg=original_ai_bg)
            ])
        
        flash_labels()

    def _handle_ai_move(self):
        ai_move = self._game.get_ai_move()
        if ai_move:
            row, col = ai_move
            move = Move(row, col, self._game.current_player.label)
            button = [btn for btn, pos in self._cells.items() if pos == (row, col)][0]
            self._simple_animate_move(button)
            self._game.process_move(move)

            if self._game.is_tied():
                self._update_display(msg="Tied game!", color="red")
                winsound.PlaySound(SOUND_TIE, winsound.SND_FILENAME | winsound.SND_ASYNC)
                self.after(1000, lambda: self.controller.show_round_end_screen("Tied game!", "red"))
            elif self._game.has_winner():
                self._animate_win_line()
                msg = f'Player "{self._game.current_player.label}" won!'
                color = self._game.current_player.color
                self._update_display(msg, color)
                if self._game.current_player.label == "X":
                    self.controller.human_score += 1
                    winsound.PlaySound(SOUND_WIN, winsound.SND_FILENAME | winsound.SND_ASYNC)
                else:
                    self.controller.ai_score += 1
                    winsound.PlaySound(SOUND_LOSE, winsound.SND_FILENAME | winsound.SND_ASYNC)
                self.animate_score_update()
                
                # Check if series is over
                if self.controller.human_score >= (self.controller.series_length // 2) + 1 or self.controller.ai_score >= (self.controller.series_length // 2) + 1:
                    self.after(1500, lambda: self.controller.show_series_end_screen(msg, color))
                else:
                    self.after(1500, lambda: self.controller.show_round_end_screen(msg, color))
            else:
                self._game.toggle_player()

    def _update_display(self, msg, color):
        AnimationManager.typewriter_effect(self.display, msg, 30)
        self.display.config(fg=color)

    def _highlight_cells(self):
        for row, col in self._game.winner_combo:
            btn = [button for button, pos in self._cells.items() if pos == (row, col)][0]
            btn.config(bg=self.theme.highlight_color)

    def reset_board(self):
        self._game.reset_game()
        self.display.config(text="Ready?", fg=self.theme.fg_color)
        for button in self._cells.keys():
            button.config(text="", bg=self.theme.button_bg)
        
        if self._game.current_player.label == "O":
            self.after(800, self._handle_ai_move)

    def update_scores(self):
        self.human_score_label.config(text=f"{self.human_name} (X): {self.controller.human_score}")
        self.ai_score_label.config(text=f"AI (O): {self.controller.ai_score}")

    def pause_game(self):
        # This could be expanded to show a pause menu
        self.controller.show_frame(WelcomeScreen)

class RoundEndScreen(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        self.result_label = tk.Label(
            self,
            text="",
            font=font.Font(size=28, weight="bold", family="Helvetica")
        )
        self.result_label.pack(pady=40)

        self.next_round_button = tk.Button(
            self,
            text="Next Round",
            font=font.Font(size=18, weight="bold"),
            relief="raised"
        )
        self.next_round_button.pack(pady=10)

        self.back_button = tk.Button(
            self,
            text="Back to Main Menu",
            font=font.Font(size=14),
            relief="raised"
        )
        self.back_button.pack(pady=10)
    
    def display_result(self, message, color, is_series_over, theme):
        self.config(bg=theme.bg_color)
        self.result_label.config(text="", fg=color, bg=theme.bg_color)
        
        # Typewriter effect for result message
        if message:
            AnimationManager.typewriter_effect(self.result_label, message, 40)
        
        self.next_round_button.config(bg=theme.button_active_bg, fg=theme.fg_color)
        self.back_button.config(bg=theme.button_bg, fg=theme.button_fg)

        self.next_round_button.config(text="Next Round", command=self.next_round)
        self.back_button.config(command=self.back_to_menu)
    
    def next_round(self):
        AnimationManager.simple_scale_animation(self.next_round_button, 1.0, 0.8, 5, 100)
        self.after(150, self.controller.start_new_game)

    def back_to_menu(self):
        AnimationManager.simple_scale_animation(self.back_button, 1.0, 0.8, 5, 100)
        self.after(150, lambda: self.controller.show_frame(WelcomeScreen))

class SeriesEndScreen(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        self.result_label = tk.Label(
            self,
            text="",
            font=font.Font(size=28, weight="bold", family="Helvetica")
        )
        self.result_label.pack(pady=40)

        self.new_series_button = tk.Button(
            self,
            text="Play New Series",
            font=font.Font(size=18, weight="bold"),
            relief="raised"
        )
        self.new_series_button.pack(pady=10)

        self.back_button = tk.Button(
            self,
            text="Back to Main Menu",
            font=font.Font(size=14),
            relief="raised"
        )
        self.back_button.pack(pady=10)
    
    def display_result(self, message, color, is_series_over, theme):
        self.config(bg=theme.bg_color)
        self.result_label.config(text="", fg=color, bg=theme.bg_color)
        
        # Typewriter effect for series end message
        if message:
            AnimationManager.typewriter_effect(self.result_label, message, 40)
        
        self.new_series_button.config(bg=theme.button_active_bg, fg=theme.fg_color)
        self.back_button.config(bg=theme.button_bg, fg=theme.button_fg)

        self.new_series_button.config(command=self.back_to_menu)
        self.back_button.config(command=self.back_to_menu)
    
    def back_to_menu(self):
        AnimationManager.simple_scale_animation(self.new_series_button, 1.0, 0.8, 5, 100)
        self.after(150, lambda: self.controller.show_frame(WelcomeScreen))

class StatsPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        self.stats_label = tk.Label(
            self,
            text="Game Statistics",
            font=font.Font(size=24, weight="bold", family="Helvetica")
        )
        self.stats_label.pack(pady=20)
        
        self.message_label = tk.Label(
            self,
            text="",
            font=font.Font(size=16)
        )
        self.message_label.pack(pady=10)
        
        self.back_button = tk.Button(
            self,
            text="Back to Main Menu",
            font=font.Font(size=14),
            relief="raised",
            command=lambda: self.controller.show_frame(WelcomeScreen)
        )
        self.back_button.pack(pady=20)

    def display_stats(self, message, theme):
        self.config(bg=theme.bg_color)
        self.stats_label.config(bg=theme.bg_color, fg=theme.fg_color)
        self.message_label.config(text=message, bg=theme.bg_color, fg=theme.fg_color)
        self.back_button.config(bg=theme.button_bg, fg=theme.button_fg)

class SettingsPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        
        self.theme_var = tk.StringVar(value="light")
        self.sound_var = tk.BooleanVar(value=True)

        self.setup_ui()

    def setup_ui(self):
        # Clear existing widgets to re-render for theme changes
        for widget in self.winfo_children():
            widget.destroy()

        theme = self.controller.current_theme
        self.config(bg=theme.bg_color)

        title_label = tk.Label(
            self,
            text="Settings",
            font=font.Font(size=30, weight="bold", family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        title_label.pack(pady=20)
        
        theme_label = tk.Label(
            self,
            text="Theme:",
            font=font.Font(size=16, family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        theme_label.pack(pady=10)
        
        theme_options = ["light", "dark"]
        for t in theme_options:
            button = tk.Radiobutton(
                self,
                text=t.capitalize(),
                variable=self.theme_var,
                value=t,
                font=font.Font(size=14),
                bg=theme.button_bg,
                fg=theme.button_fg,
                selectcolor=theme.button_active_bg,
                indicatoron=0,
                relief="raised",
                width=10,
                command=self.change_theme
            )
            button.pack(pady=5)
            
        # Set the current theme
        self.theme_var.set("dark" if theme == DARK_THEME else "light")
        
        sound_label = tk.Label(
            self,
            text="Sound Effects:",
            font=font.Font(size=16, family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        sound_label.pack(pady=10)
        
        sound_check = tk.Checkbutton(
            self,
            text="Enable",
            variable=self.sound_var,
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            selectcolor=theme.button_active_bg
        )
        sound_check.pack(pady=5)

        back_button = tk.Button(
            self,
            text="Back to Main Menu",
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            relief="raised",
            command=lambda: self.controller.show_frame(WelcomeScreen)
        )
        back_button.pack(pady=20)

    def change_theme(self):
        theme = DARK_THEME if self.theme_var.get() == 'dark' else LIGHT_THEME
        self.controller.current_theme = theme
        self.setup_ui()  # Refresh the UI with the new theme

class InstructionsPage(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller
        self.setup_ui()

    def setup_ui(self):
        # Clear existing widgets to re-render for theme changes
        for widget in self.winfo_children():
            widget.destroy()

        theme = self.controller.current_theme
        self.config(bg=theme.bg_color)

        title_label = tk.Label(
            self,
            text="How to Play",
            font=font.Font(size=30, weight="bold", family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color
        )
        title_label.pack(pady=20)

        instructions_text = """
Tic-Tac-Toe is a classic game played on a 3x3 grid.

Rules:
1. Players take turns placing their mark (X or O) in empty cells
2. The first player to get 3 of their marks in a row wins
3. The row can be horizontal, vertical, or diagonal
4. If all cells are filled with no winner, the game is a tie

Game Modes:
- Play a single game or a series (best of 3 or 5)
- Choose from 3 difficulty levels
- Track your statistics over time

Controls:
- Click on an empty cell to place your mark
- The AI will automatically make its move after yours
        """

        instructions_label = tk.Label(
            self,
            text=instructions_text,
            font=font.Font(size=12, family="Helvetica"),
            bg=theme.bg_color,
            fg=theme.fg_color,
            justify=tk.LEFT
        )
        instructions_label.pack(pady=10, padx=20)

        back_button = tk.Button(
            self,
            text="Back to Main Menu",
            font=font.Font(size=14),
            bg=theme.button_bg,
            fg=theme.button_fg,
            relief="raised",
            command=lambda: self.controller.show_frame(WelcomeScreen)
        )
        back_button.pack(pady=20)


if __name__ == "__main__":
    app = MainApplication()
    app.protocol("WM_DELETE_WINDOW", app.close)
    app.mainloop()