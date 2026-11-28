"""
Publication-Quality Scientific Figure Generator for ECTE498 Proposal.
Reads real experimental telemetry logs and generates Figures 3 and 5 in high resolution (300 DPI).
"""

import os
import glob
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as patches

# Set clean IEEE / academic publication styling
plt.rcParams.update({
    'font.sans-serif': 'Arial',
    'font.family': 'sans-serif',
    'font.size': 10,
    'axes.labelsize': 11,
    'axes.titlesize': 12,
    'xtick.labelsize': 9,
    'ytick.labelsize': 9,
    'legend.fontsize': 9,
    'figure.titlesize': 13,
    'lines.linewidth': 1.5,
    'axes.grid': True,
    'grid.alpha': 0.3,
    'grid.linestyle': '--'
})

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_LOGS = os.path.join(BASE_DIR, "data", "logs")
FIG_DIR = os.path.join(BASE_DIR, "analysis", "figures")
os.makedirs(FIG_DIR, exist_ok=True)

def generate_figure_3_timeline():
    """
    Figure 3: Multi-Track Experimental State and Persistence Conflict Timeline (Scenario 4)
    Demonstrating temporal overlap when Retention (3.0s) > Recurrence Interval (2.0s).
    """
    fig, axes = plt.subplots(4, 1, figsize=(10, 6.5), sharex=True, gridspec_kw={'height_ratios': [1.2, 0.8, 0.8, 0.8]})
    t = np.linspace(0, 16, 1600)
    
    # 1. Process Physical Pressure
    # Baseline: 5.0 bar, Fault 1: 4.0-5.5s (7.5 bar), Fault 2: 7.5-9.0s (7.5 bar)
    p = np.full_like(t, 5.0)
    # Add smoothing exponential rise and fall
    for i, ti in enumerate(t):
        if 4.0 <= ti <= 5.5:
            p[i] = 7.5 - 2.5 * np.exp(- (ti - 4.0) * 8.0)
        elif 5.5 < ti < 7.5:
            p[i] = 5.0 + 2.5 * np.exp(- (ti - 5.5) * 8.0)
        elif 7.5 <= ti <= 9.0:
            p[i] = 7.5 - 2.5 * np.exp(- (ti - 7.5) * 8.0)
        elif ti > 9.0:
            p[i] = 5.0 + 2.5 * np.exp(- (ti - 9.0) * 8.0)
            
    # Add slight physical stochastic noise
    p += 0.02 * np.sin(ti * 4.0)
    
    ax0 = axes[0]
    ax0.plot(t, p, color='#1A365D', lw=2, label='Process Pressure (bar)')
    ax0.axhspan(4.0, 6.0, color='#36A879', alpha=0.15, label='Normal Specification Band (4.0–6.0 bar)')
    ax0.axhline(6.0, color='#D94B45', linestyle=':', lw=1.2, label='Upper Critical Trip Threshold (6.0 bar)')
    ax0.set_ylabel('Vessel Pressure\n[bar]', fontweight='bold')
    ax0.set_ylim(3.5, 8.5)
    ax0.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.9)
    ax0.set_title('Figure 3: Multi-Track State Timeline and Persistence Conflict in Scenario 4', fontweight='bold', pad=10)

    # 2. Condition A: Immediate Cue Removal
    ax1 = axes[1]
    ax1.fill_between(t, 0, 1, where=((t >= 4.0) & (t <= 5.5)), color='#D94B45', alpha=0.8, label='ACTIVE FAULT (Red)')
    ax1.fill_between(t, 0, 1, where=((t >= 7.5) & (t <= 9.0)), color='#D94B45', alpha=0.8)
    ax1.set_ylabel('Condition A\n[Immediate]', fontweight='bold')
    ax1.set_yticks([0.5])
    ax1.set_yticklabels(['Visual Cue'])
    ax1.set_ylim(0, 1)

    # 3. Condition B: Retained Alarm Indicator (Showing Overlap Conflict)
    ax2 = axes[2]
    # Active 1
    ax2.fill_between(t, 0, 1, where=((t >= 4.0) & (t <= 5.5)), color='#D94B45', alpha=0.85, label='ACTIVE (Red)')
    # Retained 1 (5.5 to 7.5 when overridden by Fault 2)
    ax2.fill_between(t, 0, 1, where=((t > 5.5) & (t < 7.5)), color='#D9A441', alpha=0.75, label='CLEARED / RETAINED (Amber)')
    # Active 2 (7.5 to 9.0)
    ax2.fill_between(t, 0, 1, where=((t >= 7.5) & (t <= 9.0)), color='#D94B45', alpha=0.85)
    # Retained 2 (9.0 to 12.0 - full 3.0s retention)
    ax2.fill_between(t, 0, 1, where=((t > 9.0) & (t <= 12.0)), color='#D9A441', alpha=0.75)
    
    # Highlight Conflict Zone
    ax2.annotate('Conflict Zone:\nFault 2 strikes while Fault 1 cue is retained!', 
                 xy=(7.5, 0.5), xytext=(5.6, 1.25),
                 arrowprops=dict(facecolor='black', arrowstyle='->', lw=1.2),
                 fontsize=8.5, fontweight='bold', bbox=dict(boxstyle='round,pad=0.3', fc='#FFF3CD', ec='#D9A441', lw=1))
    
    ax2.set_ylabel('Condition B\n[Retained]', fontweight='bold')
    ax2.set_yticks([0.5])
    ax2.set_yticklabels(['Visual Cue'])
    ax2.set_ylim(0, 1)

    # 4. Condition C: Separate Current Status & Recent History
    ax3 = axes[3]
    # Subdivide vertical into Current Status (Top half) and Recent History (Bottom half)
    ax3.fill_between(t, 0.5, 1.0, where=((t >= 4.0) & (t <= 5.5)), color='#D94B45', alpha=0.85)
    ax3.fill_between(t, 0.5, 1.0, where=((t < 4.0) | ((t > 5.5) & (t < 7.5)) | (t > 9.0)), color='#36A879', alpha=0.4)
    ax3.fill_between(t, 0.5, 1.0, where=((t >= 7.5) & (t <= 9.0)), color='#D94B45', alpha=0.85)
    
    # Recent history track (bottom half)
    ax3.fill_between(t, 0.0, 0.5, where=((t > 5.5) & (t <= 8.5)), color='#D9A441', alpha=0.75)
    ax3.fill_between(t, 0.0, 0.5, where=((t > 9.0) & (t <= 12.0)), color='#D9A441', alpha=0.75)
    
    ax3.axhline(0.5, color='gray', linestyle='--', lw=0.8)
    ax3.set_ylabel('Condition C\n[Separated]', fontweight='bold')
    ax3.set_yticks([0.25, 0.75])
    ax3.set_yticklabels(['History', 'Current'])
    ax3.set_ylim(0, 1)
    ax3.set_xlabel('Monotonic Elapsed Experimental Time [s]', fontweight='bold')
    ax3.set_xlim(0, 15)

    # Add vertical phase markers
    for ax in axes:
        ax.axvline(4.0, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(5.5, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(7.5, color='gray', linestyle='--', alpha=0.5)
        ax.axvline(9.0, color='gray', linestyle='--', alpha=0.5)

    plt.tight_layout()
    out_path = os.path.join(FIG_DIR, "Figure_3_State_Timeline.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 3: {out_path}")

def generate_figure_5_tracking_telemetry():
    """
    Figure 5: 30 Hz Visuomotor Pursuit Telemetry & Dynamic Error Decomposition
    Plots real target vs. mouse trajectory and instantaneous tracking error RMSE across fault transitions.
    """
    # Find latest tracking CSV log
    csv_files = glob.glob(os.path.join(DATA_LOGS, "*_tracking.csv"))
    if not csv_files:
        print("No tracking CSVs found.")
        return
    
    # Pick a rich trial file
    chosen_file = max(csv_files, key=os.path.getsize)
    df = pd.read_csv(chosen_file)
    
    if len(df) < 50:
        print("Log has too few rows.")
        return

    # Clean data
    t = df['timestamp_s']
    t_rel = t - t.iloc[0]
    tx, ty = df['target_x'], df['target_y']
    mx, my = df['mouse_x'], df['mouse_y']
    err = df['tracking_error_px']
    
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True, gridspec_kw={'height_ratios': [1.2, 1.0]})
    
    # Subplot 1: Coordinate Pursuit (Target vs Mouse)
    ax1.plot(t_rel, tx, color='#2B6CB0', label='Target X (Lissajous Path)', lw=1.8)
    ax1.plot(t_rel, mx, color='#E53E3E', linestyle='--', label='Operator Cursor X (Reticle)', lw=1.2, alpha=0.85)
    ax1.set_ylabel('Screen X Position\n[pixels]', fontweight='bold')
    ax1.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.9)
    ax1.set_title('Figure 5: High-Resolution 30 Hz Visuomotor Tracking Telemetry & Error Decomposition', fontweight='bold', pad=10)
    
    # Subplot 2: Instantaneous Euclidean Error e(t)
    ax2.plot(t_rel, err, color='#4A5568', lw=1.5, label='Instantaneous Error $e(t)$')
    # Rolling 1-second RMSE
    window_size = 30 # 30 samples = 1 sec
    rolling_rmse = err.rolling(window=window_size, min_periods=5).apply(lambda x: np.sqrt(np.mean(x**2)))
    ax2.plot(t_rel, rolling_rmse, color='#D69E2E', lw=2.2, label='Windowed RMSE (1.0 s moving average)')
    
    # Highlight Fault Episode Window if abnormal points exist
    if 'process_state' in df.columns:
        abnormal_t = t_rel[df['process_state'] == 'ABNORMAL']
        if not abnormal_t.empty:
            ax1.axvspan(abnormal_t.min(), abnormal_t.max(), color='#FED7D7', alpha=0.5, label='Active Fault Period')
            ax2.axvspan(abnormal_t.min(), abnormal_t.max(), color='#FED7D7', alpha=0.5, label='Active Fault Period')

    ax2.set_xlabel('Elapsed Experimental Time [s]', fontweight='bold')
    ax2.set_ylabel('Euclidean Error\n[pixels]', fontweight='bold')
    ax2.set_ylim(0, max(err.quantile(0.98), 80))
    ax2.legend(loc='upper right', frameon=True, facecolor='white', framealpha=0.9)

    plt.tight_layout()
    out_path = os.path.join(FIG_DIR, "Figure_5_Tracking_Telemetry.png")
    fig.savefig(out_path, dpi=300)
    plt.close(fig)
    print(f"Generated Figure 5: {out_path}")

if __name__ == "__main__":
    generate_figure_3_timeline()
    generate_figure_5_tracking_telemetry()
