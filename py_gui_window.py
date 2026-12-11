"""Provide playback controls for the graphical simulation."""

from __future__ import annotations

import tkinter as tk

from py_gui_map import SimulationMapCanvas
from py_model import (
    ConnectionList, HubList,
    Drone,
    TurnTracker
)


class TkinterGUI:
    """Display and control a turn-by-turn map simulation."""

    def __init__(
        self,
        drone_list: list[Drone],
        hub_list: HubList,
        conn_list: ConnectionList,
    ) -> None:
        """Build the window, map canvas, and turn controls."""
        self._drone_list = drone_list
        self._hub_list = hub_list
        self._turn_positions = TurnTracker(
            self._drone_list, self._hub_list.start_hub
        )
        self._current_turn = 0
        self._play_job: str | None = None
        self._playback_delay = 700
        self._speed_coef = 1.

        self._root = tk.Tk()
        self._root.title("Fly-In Drone Simulation")
        self._root.geometry("1000x720")

        self._turn_text = tk.StringVar()
        self._speed_text = tk.StringVar(value=f"x{1 / self._speed_coef}")
        tk.Label(
            self._root,
            textvariable=self._turn_text,
            font=("TkDefaultFont", 15, "bold"),
            pady=8,
        ).pack()

        self._canvas = SimulationMapCanvas(
            self._root, drone_list, hub_list, conn_list
        )
        self._canvas.pack(fill=tk.BOTH, expand=True, padx=12, pady=8)

        controls = tk.Frame(self._root, pady=10)
        controls.pack()
        self._previous_button = tk.Button(
            controls, text="Previous", command=self.previous_turn
        )
        self._previous_button.pack(side=tk.LEFT, padx=4)
        self._play_button = tk.Button(
            controls, text="Play", command=self.toggle_play
        )
        self._play_button.pack(side=tk.LEFT, padx=4)
        self._next_button = tk.Button(
            controls, text="Next", command=self.next_turn
        )
        self._next_button.pack(side=tk.LEFT, padx=4)
        tk.Button(
            controls, text="Reset", command=self.reset
        ).pack(side=tk.LEFT, padx=4)
        self._speed_up_button = tk.Button(
            controls, text="Speed up", command=self.speed_up
        )
        self._speed_up_button.pack(side=tk.LEFT, padx=(32, 4))
        self._speed_label = tk.Label(controls, textvariable=self._speed_text)
        self._speed_label.pack(side=tk.LEFT, padx=4)
        self._speed_down_button = tk.Button(
            controls, text="Speed down", command=self.speed_down
        )
        self._speed_down_button.pack(side=tk.LEFT, padx=4)

        self._refresh()

    def run(self) -> None:
        """Start the Tkinter event loop."""
        self._root.mainloop()

    def speed_up(self) -> None:
        """Increase the automatic playback speed."""
        self._speed_coef /= 2
        self._speed_text.set(f"x{1 / self._speed_coef}")

    def speed_down(self) -> None:
        """Decrease the automatic playback speed."""
        self._speed_coef *= 2
        self._speed_text.set(f"x{1 / self._speed_coef}")

    def previous_turn(self) -> None:
        """Move the display to the previous turn."""
        self._set_turn(max(0, self._current_turn - 1))

    def next_turn(self) -> None:
        """Move the display to the next turn."""
        self._set_turn(
            min(self._turn_positions.max_turn, self._current_turn + 1)
        )

    def reset(self) -> None:
        """Stop playback and restore the initial turn and speed."""
        self._stop_playback()
        self._set_turn(0)
        self._speed_coef = 1
        self._speed_text.set(f"x{1 / self._speed_coef}")

    def toggle_play(self) -> None:
        """Start or pause automatic turn playback."""
        if self._play_job is not None:
            self._stop_playback()
            return
        if self._current_turn >= self._turn_positions.max_turn:
            self._set_turn(0)
        self._play_button.configure(text="Pause")
        self._play_job = self._root.after(
            round(self._playback_delay * self._speed_coef),
            self._advance_playback
        )

    def _advance_playback(self) -> None:
        """Advance playback by one turn and schedule the next update."""
        self._play_job = None
        if self._current_turn >= self._turn_positions.max_turn:
            self._stop_playback()
            return
        self._set_turn(self._current_turn + 1)
        if self._current_turn < self._turn_positions.max_turn:
            self._play_job = self._root.after(
                round(self._playback_delay * self._speed_coef),
                self._advance_playback
            )
        else:
            self._stop_playback()

    def _stop_playback(self) -> None:
        """Cancel scheduled playback and restore the Play label."""
        if self._play_job is not None:
            self._root.after_cancel(self._play_job)
            self._play_job = None
        self._play_button.configure(text="Play")

    def _set_turn(self, turn: int) -> None:
        """Set the current turn and refresh the view when it changes."""
        if turn != self._current_turn:
            self._current_turn = turn
            self._refresh()

    def _refresh(self) -> None:
        """Update control states, turn text, and drone positions."""
        turn_count = self._turn_positions.max_turn
        self._turn_text.set(f"Turn {self._current_turn} / {turn_count}")
        self._previous_button.configure(
            state=tk.NORMAL if self._current_turn > 0 else tk.DISABLED
        )
        self._next_button.configure(
            state=(
                tk.NORMAL
                if self._current_turn < turn_count
                else tk.DISABLED
            )
        )
        self._play_button.configure(
            state=tk.NORMAL if turn_count > 0 else tk.DISABLED
        )
        self._canvas.show_turn(
            self._turn_positions.get_position(self._current_turn)
        )
