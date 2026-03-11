"""Charts and visualizations for Personal Reality Dashboard."""

from typing import List, Dict, Any
import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime

# Chart style to match dashboard: #F8F9FB feel, purple/blue and green accents
_CHART_STYLE = {
    "figure.facecolor": "#F8F9FB",
    "axes.facecolor": "#fff",
    "axes.edgecolor": "0.9",
    "axes.labelcolor": "#4a4f5c",
    "xtick.color": "#5a5f6b",
    "ytick.color": "#5a5f6b",
    "grid.alpha": 0.3,
    "font.size": 10,
}
# Purple gradient (mood, scatter, energy)
_PURPLE = "#7c5cbf"
_GREEN = "#4a7c59"


def _parse_date(date_str: str):
    """Parse date string to datetime for plotting."""
    try:
        return datetime.strptime(date_str, "%Y-%m-%d")
    except (ValueError, TypeError):
        return None


def mood_vs_sleep_scatter(entries: List[Dict[str, Any]]) -> None:
    """Mood vs Sleep scatter plot."""
    if not entries:
        st.info("No entries yet. Add daily entries to see Mood vs Sleep.")
        return

    moods = [e["mood"] for e in entries]
    sleeps = [e["sleep_hours"] for e in entries]
    valid = [(m, s) for m, s in zip(moods, sleeps) if m is not None and s is not None]
    if not valid:
        st.info("No valid data for Mood vs Sleep.")
        return
    moods_clean, sleeps_clean = zip(*valid)

    with plt.rc_context(rc=_CHART_STYLE):
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.scatter(
            sleeps_clean,
            moods_clean,
            alpha=0.8,
            c=_PURPLE,
            edgecolors=(1, 1, 1, 0.9),
            s=80,
            linewidths=1.2,
        )
        ax.set_xlabel("Sleep (hours)")
        ax.set_ylabel("Mood (1-10)")
        ax.set_title("Mood vs Sleep Correlation")
        ax.grid(True, linestyle="--")
        plt.tight_layout()
        st.pyplot(fig)
    plt.close()


def productivity_over_time(entries: List[Dict[str, Any]], productivity_values: List[float]) -> None:
    """Productivity over time (study_hours - screen_time*0.5)."""
    if not entries or not productivity_values or len(entries) != len(productivity_values):
        st.info("No entries yet. Add daily entries to see Productivity over time.")
        return

    dates = [_parse_date(e["date"]) for e in entries]
    valid = [(d, p) for d, p in zip(dates, productivity_values) if d is not None]
    if not valid:
        st.info("No valid dates for Productivity chart.")
        return

    dates_clean, prod_clean = zip(*valid)
    with plt.rc_context(rc=_CHART_STYLE):
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar(range(len(dates_clean)), prod_clean, color=_GREEN, alpha=0.85, edgecolor="none")
        ax.set_xticks(range(len(dates_clean)))
        ax.set_xticklabels([d.strftime("%Y-%m-%d") for d in dates_clean], rotation=45, ha="right")
        ax.set_xlabel("Date")
        ax.set_ylabel("Productivity")
        ax.set_title("Productivity Over Time")
        ax.grid(True, linestyle="--")
        plt.tight_layout()
        st.pyplot(fig)
    plt.close()


def energy_trend(entries: List[Dict[str, Any]], energy_scores: List[float]) -> None:
    """Energy trend over time."""
    if not entries or not energy_scores or len(entries) != len(energy_scores):
        st.info("No entries yet. Add daily entries to see Energy trend.")
        return

    dates = [_parse_date(e["date"]) for e in entries]
    valid = [(d, e) for d, e in zip(dates, energy_scores) if d is not None]
    if not valid:
        st.info("No valid dates for Energy trend.")
        return

    dates_clean, energy_clean = zip(*valid)
    with plt.rc_context(rc=_CHART_STYLE):
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.plot(dates_clean, energy_clean, marker="o", linestyle="-", color=_PURPLE, alpha=0.9, markersize=6, linewidth=2)
        ax.set_xlabel("Date")
        ax.set_ylabel("Energy Score")
        ax.set_title("Weekly Energy Trend")
        ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
        plt.xticks(rotation=45)
        ax.grid(True, linestyle="--")
        plt.tight_layout()
        st.pyplot(fig)
    plt.close()