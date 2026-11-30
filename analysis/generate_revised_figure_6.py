"""
Re-generates Figure 6 as a purely conceptual statistical framework diagram.
Removes all simulated bar heights, mock error bars, and p-value asterisks,
replacing them with formal analytical models, data flow pipelines, and decision trees.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIG_DIR = os.path.join(BASE_DIR, "analysis", "figures")

def generate_conceptual_figure_6():
    plt.rcParams.update({
        'font.sans-serif': 'Arial',
        'font.family': 'sans-serif'
    })
    
    fig, axes = plt.subplots(2, 2, figsize=(11, 8.5), facecolor='#FAFAFA')
    fig.suptitle("Figure 6: Planned Statistical Analysis Pipeline and Empirical Hypothesis Testing Framework", 
                 fontsize=13, fontweight='bold', y=0.98, color='#1A202C')

    # Color tokens
    C_CARD = '#FFFFFF'
    C_BORDER = '#CBD5E0'
    C_HEADER = '#EDF2F7'
    C_TEXT = '#2D3748'
    C_MUTED = '#4A5568'
    C_BLUE = '#2B6CB0'
    C_AMBER = '#C05621'
    C_GREEN = '#276749'
    C_RED = '#9B2C2C'

    def setup_card(ax, title, model_eq):
        ax.set_facecolor(C_CARD)
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_color(C_BORDER)
            spine.set_linewidth(1.2)
            
        # Header banner
        header_rect = patches.Rectangle((0, 8.2), 10, 1.8, fc=C_HEADER, ec=C_BORDER, lw=1)
        ax.add_patch(header_rect)
        ax.text(0.4, 9.2, title, fontsize=10.5, fontweight='bold', color=C_TEXT)
        ax.text(0.4, 8.5, f"Analytical Model: {model_eq}", fontsize=8.5, fontstyle='italic', color=C_BLUE)

    # -------------------------------------------------------------------------
    # PANEL A: RQ1 - DETECTION LATENCY & RIGHT-CENSORING (RM-ANOVA / LMM)
    # -------------------------------------------------------------------------
    ax1 = axes[0, 0]
    setup_card(ax1, "(A) RQ1: Fault Detection Latency & Survival Analysis", "tau_ij = mu + alpha_i + pi_j + epsilon_ij")
    
    ax1.text(0.5, 7.4, "Dependent Variable: Response Latency tau = t_press - t_onset (s)", fontsize=8.5, fontweight='bold', color=C_TEXT)
    
    # Flow boxes
    box_valid = patches.FancyBboxPatch((0.5, 4.4), 4.2, 2.4, boxstyle="round,pad=0.2", fc='#EBF8FF', ec='#3182CE', lw=1.2)
    ax1.add_patch(box_valid)
    ax1.text(2.6, 6.2, "Detected Events (Hits)", ha='center', fontweight='bold', fontsize=8.5, color='#2B6CB0')
    ax1.text(2.6, 5.2, "Linear Mixed Model (LMM)\n(Handles unbalanced cells)\n+ One-Way RM-ANOVA\nalpha_i: Display Condition", ha='center', fontsize=7.5, color=C_MUTED)

    box_miss = patches.FancyBboxPatch((5.3, 4.4), 4.2, 2.4, boxstyle="round,pad=0.2", fc='#FFF5F5', ec='#E53E3E', lw=1.2)
    ax1.add_patch(box_miss)
    ax1.text(7.4, 6.2, "Missed Events (Censored)", ha='center', fontweight='bold', fontsize=8.5, color=C_RED)
    ax1.text(7.4, 5.2, "Right-Censored at Deadline\n(tau >= 5.0 s)\nNon-parametric Cox PH\nSurvival Regression", ha='center', fontsize=7.5, color=C_MUTED)

    # Pairwise comparison callout
    box_post = patches.Rectangle((0.5, 1.0), 9.0, 2.6, fc='#F7FAFC', ec=C_BORDER, lw=1)
    ax1.add_patch(box_post)
    ax1.text(5.0, 3.0, "Pre-Registered Pairwise Contrasts (Bonferroni Adjusted)", ha='center', fontweight='bold', fontsize=8, color=C_TEXT)
    ax1.text(0.8, 2.0, "• Cond B vs Cond A: Isolates cue presence benefit (tau_B < tau_A predicted)", fontsize=7.5, color=C_MUTED)
    ax1.text(0.8, 1.3, "• Cond C vs Cond B: Isolates spatial layout effect on latency (tau_C ~ tau_B predicted)", fontsize=7.5, color=C_MUTED)

    # -------------------------------------------------------------------------
    # PANEL B: RQ2 - RECOVERY AWARENESS & ENUMERATION (COCHRAN'S Q & WILCOXON)
    # -------------------------------------------------------------------------
    ax2 = axes[0, 1]
    setup_card(ax2, "(B) RQ2: Situation Awareness Probes (Q1 & Q2)", "Q1: Cochran's Q | Q2: Wilcoxon Signed-Rank")
    
    # Q1 Probe box
    box_q1 = patches.FancyBboxPatch((0.5, 4.4), 4.2, 3.2, boxstyle="round,pad=0.2", fc='#FEFCBF', ec='#D69E2E', lw=1.2)
    ax2.add_patch(box_q1)
    ax2.text(2.6, 7.0, "Probe Q1: Process State", ha='center', fontweight='bold', fontsize=8.5, color='#744210')
    ax2.text(2.6, 6.4, "('Normal' vs 'Abnormal')", ha='center', fontsize=8, color='#744210')
    ax2.text(2.6, 5.2, "• Binary Outcome {0, 1}\n• Cochran's Q (across A, B, C)\n• Pairwise McNemar Tests:\nchi^2 = (|b - c| - 1)^2 / (b + c)\nTests False-Active Bias in B", ha='center', fontsize=7.5, color=C_MUTED)

    # Q2 Probe box
    box_q2 = patches.FancyBboxPatch((5.3, 4.4), 4.2, 3.2, boxstyle="round,pad=0.2", fc='#E6FFFA', ec='#319795', lw=1.2)
    ax2.add_patch(box_q2)
    ax2.text(7.4, 7.0, "Probe Q2: Fault Count", ha='center', fontweight='bold', fontsize=8.5, color='#234E52')
    ax2.text(7.4, 6.4, "('Zero', 'One', 'Two')", ha='center', fontsize=8, color='#234E52')
    ax2.text(7.4, 5.2, "• Discrete Ordinal Metric\n• Friedman's Test across\n  conditions A, B, and C\n• Wilcoxon Signed-Rank\n  for matched pairwise tests\nTests Recurrence Blindness", ha='center', fontsize=7.5, color=C_MUTED)

    # Planned evaluation box
    box_hyp2 = patches.Rectangle((0.5, 1.0), 9.0, 2.6, fc='#F7FAFC', ec=C_BORDER, lw=1)
    ax2.add_patch(box_hyp2)
    ax2.text(5.0, 3.0, "Hypothesis Testing Predictions", ha='center', fontweight='bold', fontsize=8, color=C_TEXT)
    ax2.text(0.8, 2.0, "• H2a (False-Actives): Cond B produces significantly higher error on Q1 than Cond A & C.", fontsize=7.5, color=C_MUTED)
    ax2.text(0.8, 1.3, "• H2b (Recurrence): Cond B produces higher under-counting (1 vs 2) in Scen 4 than Cond C.", fontsize=7.5, color=C_MUTED)

    # -------------------------------------------------------------------------
    # PANEL C: RQ3 - VISUOMOTOR TRACKING WORKLOAD (3x3 RM-ANOVA)
    # -------------------------------------------------------------------------
    ax3 = axes[1, 0]
    setup_card(ax3, "(C) RQ3: Pursuit Error Temporal Decomposition", "RMSE_ijk = mu + alpha_i + beta_j + (alpha*beta)_ij + pi_k")
    
    ax3.text(0.5, 7.4, "Factorial Design: 3 Display Conditions x 3 Temporal Windows", fontsize=8.5, fontweight='bold', color=C_TEXT)
    
    # 3 Window cards
    w_labels = [
        ("Window 1: Baseline", "t = 0.0 - 4.0 s\nPre-fault normal pursuit\nEstablishes motor baseline"),
        ("Window 2: Active Fault", "t = 4.0 - 5.5 s\nAlarm onset & response\nCaptures disruption spike"),
        ("Window 3: Post-Recovery", "t = 5.5 - 8.5 s\nRetention window active\nTests lingering interference")
    ]
    for idx, (head, desc) in enumerate(w_labels):
        bx = patches.FancyBboxPatch((0.5 + idx * 3.1, 3.6), 2.8, 3.2, boxstyle="round,pad=0.15", fc='#F7FAFC', ec=C_BORDER, lw=1.2)
        ax3.add_patch(bx)
        ax3.text(1.9 + idx * 3.1, 6.2, head, ha='center', fontweight='bold', fontsize=8, color=C_BLUE)
        ax3.text(1.9 + idx * 3.1, 4.6, desc, ha='center', fontsize=7.2, color=C_MUTED)

    box_hyp3 = patches.Rectangle((0.5, 0.8), 9.0, 2.2, fc='#F7FAFC', ec=C_BORDER, lw=1)
    ax3.add_patch(box_hyp3)
    ax3.text(5.0, 2.4, "Main & Interaction Effects Analyzed", ha='center', fontweight='bold', fontsize=8, color=C_TEXT)
    ax3.text(0.8, 1.6, "• Interaction (Cond x Window): Evaluates whether persistent cues in B prolong tracking", fontsize=7.5, color=C_MUTED)
    ax3.text(0.8, 1.0, "  error into Window 3 compared to immediate removal in A.", fontsize=7.5, color=C_MUTED)

    # -------------------------------------------------------------------------
    # PANEL D: SIGNAL DETECTION THEORY (d' SENSITIVITY & C BIAS)
    # -------------------------------------------------------------------------
    ax4 = axes[1, 1]
    setup_card(ax4, "(D) Signal Detection Theory (SDT) Framework", "d' = Z(Hit) - Z(False Alarm) | C = -0.5[Z(H) + Z(FA)]")
    
    ax4.text(0.5, 7.4, "Decomposing Perceptual Sensitivity from Warning Response Bias", fontsize=8.5, fontweight='bold', color=C_TEXT)

    # SDT Cards
    sdt_d = patches.FancyBboxPatch((0.5, 3.8), 4.2, 3.0, boxstyle="round,pad=0.2", fc='#F0FFF4', ec='#38A169', lw=1.2)
    ax4.add_patch(sdt_d)
    ax4.text(2.6, 6.2, "Sensitivity Index (d')", ha='center', fontweight='bold', fontsize=8.5, color=C_GREEN)
    ax4.text(2.6, 4.8, "• Reflects true sensory ability to\n  discriminate fault from noise.\n• Isolates visual salience.\n• Compares A, B, and C.", ha='center', fontsize=7.5, color=C_MUTED)

    sdt_c = patches.FancyBboxPatch((5.3, 3.8), 4.2, 3.0, boxstyle="round,pad=0.2", fc='#FFFAF0', ec='#DD6B20', lw=1.2)
    ax4.add_patch(sdt_c)
    ax4.text(7.4, 6.2, "Decision Criterion (C)", ha='center', fontweight='bold', fontsize=8.5, color=C_AMBER)
    ax4.text(7.4, 4.8, "• Reflects response conservatism:\n  C > 0: Conservative (hesitant)\n  C < 0: Liberal (eager)\n• Tests if B induces liberal bias.", ha='center', fontsize=7.5, color=C_MUTED)

    box_sdt_foot = patches.Rectangle((0.5, 0.8), 9.0, 2.4, fc='#F7FAFC', ec=C_BORDER, lw=1)
    ax4.add_patch(box_sdt_foot)
    ax4.text(5.0, 2.6, "Signal Detection Data Classification", ha='center', fontweight='bold', fontsize=8, color=C_TEXT)
    ax4.text(0.8, 1.8, "• Hit: Spacebar response within 5.0 s deadline of genuine fault (Scenarios 2, 3, 4).", fontsize=7.5, color=C_MUTED)
    ax4.text(0.8, 1.1, "• False Alarm: Spacebar response during baseline normal trial (Scenario 1).", fontsize=7.5, color=C_MUTED)

    plt.tight_layout()
    fig6_path = os.path.join(FIG_DIR, "Figure_6_Statistical_Models.png")
    fig.savefig(fig6_path, dpi=300)
    plt.close(fig)
    print(f"Generated revised conceptual Figure 6: {fig6_path}")

if __name__ == "__main__":
    generate_conceptual_figure_6()
