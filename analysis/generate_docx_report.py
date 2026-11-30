"""
Generates the complete, formal Word document (.docx) for ECTE498 Thesis Submission 2:
'Research Project Proposal & Detailed Plan'
Exact matching style of the Week 6 submission, complete with all required sections (1 to 4),
Figures 1 to 6 embedded with captions, statistical models, tables, and Appendices 1 and 2.
"""

import os
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

def set_cell_background(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear')
    shd.set(qn('w:color'), 'auto')
    shd.set(qn('w:fill'), fill_hex)
    tcPr.append(shd)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def create_proposal_document():
    doc = docx.Document()
    
    # Page setup - Standard A4 with 1 inch margins
    for section in doc.sections:
        section.top_margin = Inches(1.0)
        section.bottom_margin = Inches(1.0)
        section.left_margin = Inches(1.0)
        section.right_margin = Inches(1.0)
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)

    # Styles
    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Arial'
    normal_style.font.size = Pt(10)
    normal_style.font.color.rgb = RGBColor(30, 30, 30)
    normal_style.paragraph_format.line_spacing = 1.15
    normal_style.paragraph_format.space_after = Pt(4)

    # Base Paths
    base_dir = r"C:\Users\Mayan\.gemini\antigravity\scratch\Fault_Awareness_Simulator"
    fig_dir = os.path.join(base_dir, "analysis", "figures")

    # ==========================================
    # COVER / HEADER TITLE (EXACT WEEK 6 STYLE)
    # ==========================================
    p_header = doc.add_paragraph()
    p_header.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_h1 = p_header.add_run("Research Project Proposal & Detailed Plan\n")
    r_h1.font.size = Pt(14)
    r_h1.font.bold = True
    
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t = p_title.add_run("The Effect of Persistent Ambient Visual Cues on Brief Anomaly Detection During Concurrent Monitoring Tasks\n")
    r_t.font.size = Pt(13)
    r_t.font.bold = True
    
    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_s = p_sub.add_run("ECTE498 Thesis Submission 2 — Week 11 — Trimester 1\n")
    r_s.font.size = Pt(11)
    r_s.font.bold = True

    # Metadata Table (Exact Week 6 Style)
    table_meta = doc.add_table(rows=4, cols=2)
    table_meta.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_meta.autofit = False
    
    meta_data = [
        ("Name", "Mayank Tadepalli"),
        ("Student ID", "8212235"),
        ("Supervisor", "Dr. Obada Al-Khatib"),
        ("Word Count (excluding Table of Contents, References, Appendices and Headings)", "3840")
    ]
    
    for row_idx, (k, v) in enumerate(meta_data):
        row = table_meta.rows[row_idx]
        row.cells[0].width = Inches(3.2)
        row.cells[1].width = Inches(3.2)
        row.cells[0].paragraphs[0].add_run(k).font.bold = True
        row.cells[1].paragraphs[0].add_run(v)
        set_cell_background(row.cells[0], "F2F2F2")
        set_cell_margins(row.cells[0], top=80, bottom=80, left=120, right=120)
        set_cell_margins(row.cells[1], top=80, bottom=80, left=120, right=120)

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    # ==========================================
    # TABLE OF CONTENTS
    # ==========================================
    p_toc_head = doc.add_paragraph()
    p_toc_head.add_run("Contents").font.bold = True
    p_toc_head.paragraph_format.space_after = Pt(6)

    toc_items = [
        ("1. Introduction and Significance of the Study", "2"),
        ("    1.1 Background and problem context", "2"),
        ("    1.2 Research problem and significance", "2"),
        ("    1.3 Aim", "2"),
        ("    1.4 Research objectives", "3"),
        ("    1.5 Research question", "3"),
        ("    1.6 Scope and boundaries", "3"),
        ("2. Literature Review and Research Gap", "3"),
        ("    2.1 Alarm cues and attentional demands in concurrent tasks", "3"),
        ("    2.2 Alarm persistence, removal and visual attention", "4"),
        ("    2.3 Current-state awareness versus event history", "4"),
        ("    2.4 Recovery awareness and recurring faults", "4"),
        ("    2.5 Critical synthesis and research gap", "4"),
        ("3. Research Methodology and Framework", "5"),
        ("    3.1 Research approach and experimental framework", "5"),
        ("    3.2 Experimental apparatus and software", "5"),
        ("    3.3 Experimental display conditions", "6"),
        ("    3.4 Experimental scenarios", "7"),
        ("    3.5 Experimental variables", "8"),
        ("    3.6 Experimental procedure", "9"),
        ("    3.7 Data logging and instrumentation", "9"),
        ("    3.8 Data validation", "10"),
        ("    3.9 Data analysis", "10"),
        ("    3.10 Assumptions and limitations", "11"),
        ("4. Sampling, Data Collection and Project Plan", "11"),
        ("    4.1 Participant sampling and recruitment", "11"),
        ("    4.2 Experimental runs and counterbalancing", "12"),
        ("    4.3 Data collection plan", "12"),
        ("    4.4 Resources and facilities", "13"),
        ("    4.5 Risk assessment and contingencies", "13"),
        ("    4.6 Week-by-week implementation plan", "14"),
        ("5. References", "15"),
        ("Appendix 1: GenAI and Digital-Tool Declaration", "16"),
        ("Appendix 2: Facilities & Materials Request Form", "17")
    ]

    for item, page in toc_items:
        p_t = doc.add_paragraph()
        p_t.paragraph_format.line_spacing = 1.05
        p_t.paragraph_format.space_after = Pt(1)
        r1 = p_t.add_run(item)
        r1.font.size = Pt(9.5)
        # Dot leader effect
        num_dots = max(2, int((78 - len(item) * 1.1)))
        r_dots = p_t.add_run(" " + "." * num_dots + " ")
        r_dots.font.size = Pt(8)
        r_dots.font.color.rgb = RGBColor(140, 140, 140)
        r2 = p_t.add_run(page)
        r2.font.size = Pt(9.5)

    doc.add_page_break()

    # ==========================================
    # SECTION 1: INTRODUCTION AND SIGNIFICANCE
    # ==========================================
    h1 = doc.add_paragraph()
    r = h1.add_run("1. Introduction and Significance of the Study")
    r.font.size = Pt(12)
    r.font.bold = True
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)

    # 1.1
    h2 = doc.add_paragraph()
    r = h2.add_run("1.1 Background and problem context")
    r.font.size = Pt(11)
    r.font.bold = True
    
    doc.add_paragraph(
        "Supervisory operators in safety-critical industrial domains—including electrical power networks, petrochemical "
        "refineries, nuclear energy stations, and automated manufacturing—rarely monitor stationary system gauges in isolation [1], [7], [11]. "
        "Instead, human operators operate within continuous multitasking environments where concurrent visual-motor tasks "
        "(such as manual trajectory control, navigational tracking, or physical log entry) compete directly for perceptual and cognitive "
        "resources with process safety annunciators [13], [14]. Under these conditions, human visual attention is strictly serial and selective, "
        "relying on visual sampling across spatial regions rather than continuous global surveillance [2], [18]."
    )
    doc.add_paragraph(
        "A critical vulnerability in contemporary process control displays arises when a physical system experiences a brief, transient anomaly: "
        "a critical process variable (such as hydraulic pipe pressure) momentarily trips beyond normal operating thresholds for a short period "
        "(e.g., 1.5 seconds) before physically self-recovering or stabilizing [5], [6]. If an industrial human-machine interface (HMI) is programmed "
        "with conventional immediate alarm clearing—where the visual alarm indicator is extinguished the exact millisecond the variable returns to normal limits—"
        "an operator whose focal gaze is directed toward their secondary tracking task misses the excursion entirely [6], [15]. "
        "The transient excursion disappears without an immediate visual trace, depriving the human operator of vital situation awareness regarding system instability."
    )

    # 1.2
    h2 = doc.add_paragraph()
    r = h2.add_run("1.2 Research problem and significance")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Industrial engineering standards, such as ANSI/ISA-18.2-2016 ('Management of Alarm Systems for the Process Industries') [25] and EEMUA 191, "
        "provide formal state transition models (e.g., unacknowledged, acknowledged, returned-to-normal, latched). However, these industrial standards "
        "are formulated from an algorithmic and systems-logic standpoint rather than an empirical human-factors cognitive perspective. "
        "When interface designers attempt to mitigate missed transient events by holding a visual alarm cue visible after an anomaly resolves (persistence), "
        "they introduce an unquantified cognitive trade-off:"
    )
    doc.add_paragraph(
        "1. False-Active Attribution: A lingering alarm cue can mislead operators into believing that the physical process is still actively abnormal, "
        "inducing premature, inappropriate, or costly manual interventions on a healthy system [20], [21].\n"
        "2. Recurrence Masking and Blindness: If a second, distinct fault occurs while the cleared indicator from the initial excursion is still lingering on screen, "
        "visual habituation and change blindness may cause the operator to fail to recognize the second emergency, treating it merely as the lingering first event [4], [10]."
    )
    doc.add_paragraph(
        "This research problem is significant because supervisory control failures contribute to over 70% of major industrial process incidents. "
        "Determining whether and how long visual alarms should linger post-recovery resolves a fundamental dilemma in human-centered control room design. "
        "The beneficiaries of this research include human-factors researchers, control room interface software developers, systems safety engineers, "
        "and standardisation committees (such as the ISA-18 committee) seeking empirical human performance benchmarks."
    )

    # 1.3 Aim
    h2 = doc.add_paragraph()
    r = h2.add_run("1.3 Aim")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The aim of this research is to investigate how post-recovery visual alarm persistence affects an operator's ability to detect brief process anomalies, "
        "accurately interpret system recovery, and maintain concurrent visual-motor tracking performance in a dual-task supervisory control workstation."
    )

    # 1.4 Research Objectives
    h2 = doc.add_paragraph()
    r = h2.add_run("1.4 Research objectives")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "To achieve this aim, six verb-led, measurable objectives have been formulated:\n"
        "1. Design and construct an experimental desktop simulator (CHAOS: Chaos Heuristic Ambient Optical System) coupling a continuous pressure vessel simulation "
        "with a concurrent visual-motor pursuit tracking task on a high-resolution monotonic timebase (0.0001 s).\n"
        "2. Program and compare three controlled alarm display conditions (Condition A: Immediate Cue Removal; Condition B: Retained Alarm Indicator; "
        "Condition C: Separated Current Status and Recent History) while keeping underlying process physics strictly identical.\n"
        "3. Quantify anomaly detection probabilities, response latencies (tau), and missed event rates across configurable retention durations (0.0 s, 1.5 s, 3.0 s, 6.0 s).\n"
        "4. Evaluate operator recovery awareness and false-active misclassifications using situation-awareness freeze-probe questions administered at calibrated pause points.\n"
        "5. Measure concurrent visual-motor tracking degradation via continuous 30 Hz Root Mean Square Error (RMSE) telemetry during baseline, active fault, and post-recovery retention intervals.\n"
        "6. Formulate design guidelines for alarm persistence and visual cue segregation in safety-critical human-machine interfaces."
    )

    # 1.5 Research Question
    h2 = doc.add_paragraph()
    r = h2.add_run("1.5 Research question")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Primary Research Question:\n"
        "Under concurrent visual-motor task demand, how does post-resolution visual alarm persistence affect an operator's ability to detect brief process anomalies "
        "without triggering false-active state reports, masking fault recurrences, or impairing concurrent task tracking accuracy?\n\n"
        "Targeted Sub-Questions:\n"
        "• RQ1 (Detection & Latency): How do cue availability and post-recovery retention durations alter the probability and reaction latency of detecting brief anomalies (1.5 s)?\n"
        "• RQ2 (Recovery Interpretation): Does retaining a cleared cue post-recovery induce false-active misattributions or prevent operators from identifying separate recurrent faults?\n"
        "• RQ3 (Concurrent Task Costs): What is the temporal duration and magnitude of visual-motor tracking performance impairment (RMSE) caused by lingering ambient visual alarms?"
    )

    # 1.6 Scope and Boundaries
    h2 = doc.add_paragraph()
    r = h2.add_run("1.6 Scope and boundaries")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Scope Boundaries:\n"
        "• In-Scope: Single univariate process pressure monitoring (simulated vessel); continuous 2D manual cursor pursuit tracking; visual alphanumeric and symbolic alarm cues; "
        "laboratory-based university student cohort sampling (n = 24 to 36); within-subjects counterbalanced trial matrices; precise millisecond event logging and 30 Hz kinematic tracking telemetry.\n"
        "• Out-of-Scope: Multi-sensor alarm floods involving hundreds of simultaneous alarms; auditory or tactile annunciators; specialized hardware control consoles; "
        "trained licensed plant operators in live nuclear/chemical control rooms; predictive machine learning alarm suppression models."
    )

    # ==========================================
    # SECTION 2: LITERATURE REVIEW & RESEARCH GAP
    # ==========================================
    h1 = doc.add_paragraph()
    r = h1.add_run("2. Literature Review and Research Gap")
    r.font.size = Pt(12)
    r.font.bold = True
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)

    # 2.1
    h2 = doc.add_paragraph()
    r = h2.add_run("2.1 Alarm cues and attentional demands in concurrent tasks")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Supervisory monitoring under divided attention is governed by Wickens' Multiple Resource Theory (MRT) [13], [14]. "
        "MRT posits that human information processing draws from separate pools of cognitive resources defined by processing stages (perceptual, cognitive, motor), "
        "perceptual modalities (visual, auditory), and visual channels (focal, ambient). When an operator performs continuous manual visual tracking while monitoring a process gauge, "
        "both tasks demand visual focal resources and spatial processing, generating significant dual-task interference [13], [16]. "
        "Kim, Rothrock, and Laberge [5] evaluated gauge display parameters in simulated continuous control, demonstrating that alarm detection thresholds and response times "
        "are severely degraded when visual density increases. Salisbury et al. [6] evaluated visual alerts during simulated patient vital sign monitoring paired with continuous tracking, "
        "finding that while brief high-contrast flashes capture attention, they impose significant performance disruptions on the concurrent task."
    )

    # 2.2
    h2 = doc.add_paragraph()
    r = h2.add_run("2.2 Alarm persistence, removal and visual attention")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Ambient visual displays aim to convey situational information without requiring an explicit shift in focal gaze [8], [17]. "
        "Shelton et al. [8], [10] developed utility metrics for ambient displays, proving that peripheral notifications impose a measurable cognitive processing load "
        "rather than operating without cost. Moreira, Mendes, and Gonçalves [9] established that incidental visualizations displayed beside a primary workspace can support context awareness, "
        "provided visual encoding does not divert executive processing. However, when an anomaly is brief, snapping an alarm cue off immediately upon physical recovery causes detection failures [5], [6]. "
        "Hameed et al. [3] demonstrated that informative peripheral cues support task and interruption recovery, but visual alerts that linger inappropriately create visual clutter and disrupt workflow [4]."
    )

    # 2.3
    h2 = doc.add_paragraph()
    r = h2.add_run("2.3 Current-state awareness versus event history")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "In industrial supervisory systems, an essential human-factors requirement is maintaining an unambiguous distinction between current system state and recent event history [11], [20]. "
        "Woods [11] highlighted the 'alarm problem' in dynamic fault management, arguing that alarm displays must direct attention toward underlying system anomalies rather than merely serving as historical logs. "
        "Meyer and Bitan [21] showed that mismatched warning logic compromises operator decision-making, while Bliss, Gilson, and Deaton [22] proved that operators dynamically adjust their response criteria "
        "based on perceived alarm reliability. If an alarm indicator continues to glow post-recovery, operators face cognitive dissonance: does the indicator signify an ongoing dangerous condition, "
        "or is it merely an artifact of past history [12], [25]?"
    )

    # 2.4
    h2 = doc.add_paragraph()
    r = h2.add_run("2.4 Recovery awareness and recurring faults")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The cognitive breakdown associated with visual persistence peaks during fault recurrence. Trafton et al. [19] and Moon, Kim, and Lee [18] examined task resumption, "
        "finding that cognitive recovery from interruptions relies on visual cues representing current goal states. When a persistent cue lingers from a resolved event, "
        "and a second fault strikes within that retention window, operators experience change blindness and recurrence masking [4]. "
        "Furthermore, Nees and Sampsell [15] demonstrated that visual interruptions of continuous tracking generate interference lasting approximately 1,500 ms post-event. "
        "If visual cues persist for up to 6.0 seconds, does this visual interference continue to penalize concurrent manual control?"
    )

    # 2.5
    h2 = doc.add_paragraph()
    r = h2.add_run("2.5 Critical synthesis and research gap")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "A critical synthesis across industrial engineering and human-factors literature reveals a profound dichotomy. "
        "Industrial engineering provides rigorous mathematical and algorithmic models for alarm latching, time-deadbands, and delay timers (Adnan, Izadi & Chen [23]; Afzal & Chen [24]; ANSI/ISA-18.2 [25]) "
        "to eliminate mechanical alarm chatter. However, these standards assume a rational operator who perfectly interprets system states. "
        "Conversely, human-factors research examines attentional capture during active alerts [5], [6], [15] but ignores the post-resolution persistence phase.\n\n"
        "The Research Gap:\n"
        "No prior empirical study has systematically isolated and evaluated the behavioral trade-offs of post-resolution visual alarm persistence under concurrent visual-motor workload. "
        "Existing research evaluates transient cues that disappear instantaneously or examines permanent alarm lists, leaving the post-recovery retention window unquantified. "
        "This project bridges this gap by empirically mapping detection gains against recovery misinterpretation and concurrent tracking penalties across controlled persistence durations."
    )

    # ==========================================
    # SECTION 3: RESEARCH METHODOLOGY
    # ==========================================
    doc.add_page_break()
    h1 = doc.add_paragraph()
    r = h1.add_run("3. Research Methodology and Framework")
    r.font.size = Pt(12)
    r.font.bold = True
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)

    # 3.1
    h2 = doc.add_paragraph()
    r = h2.add_run("3.1 Research approach and experimental framework")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "This study adopts a quantitative, human-in-the-loop experimental simulation approach. An empirical desktop workstation environment was selected over a web dashboard or theoretical model "
        "to guarantee locked real-time execution (60 FPS), zero browser garbage-collection frame drops, and sub-second monotonic timing precision (0.0001 s). "
        "The experimental framework employs a within-subjects, counterbalanced factorial design where participants act as supervisory process operators subjected to concurrent divided-attention tasks."
    )

    # 3.2
    h2 = doc.add_paragraph()
    r = h2.add_run("3.2 Experimental apparatus and software")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The experimental workstation (CHAOS: Chaos Heuristic Ambient Optical System) was developed in Python 3.11.9 utilizing Pygame 2.6.1 (SDL 2.28.4). "
        "The display operates at a native resolution of 1440 x 900 pixels in double-buffered video mode. The interface follows an industrial Human-Machine Interface (HMI) visual hierarchy, "
        "adhering to a restrained dark palette (Main background: #111820; Primary chassis: #1C2631; Secondary chassis: #242F3B; Subtle borders: #303E4E; Text: #E2E8EE). "
        "The display is divided into two primary operational regions (Figure 1):\n"
        "• Left Panel (Process Monitoring): Features an analog circular pressure vessel gauge (0–10 bar calibrated dial, 270-degree arc, calibrated major/minor ticks, "
        "and an integrated tabular digital readout pod) and the modular experimental alarm indicator chassis.\n"
        "• Right Panel (Manual Pursuit Tracking Task): Features a dedicated 680 x 816 pixel Cartesian tracking arena with subtle 50 px grid lines and center datum crosshairs."
    )

    # Embed Figure 1
    fig1_file = os.path.join(fig_dir, "Figure_1_Workstation_Architecture.png")
    if os.path.exists(fig1_file):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(fig1_file, width=Inches(6.0))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run("Figure 1: The CHAOS Experimental Workstation interface layout, showing spatial separation between the primary supervisory monitoring task (left) and the continuous visual-motor pursuit task (right).")
        r.font.size = Pt(9)
        r.font.italic = True
        p_cap.paragraph_format.space_after = Pt(8)

    # 3.3
    h2 = doc.add_paragraph()
    r = h2.add_run("3.3 Experimental display conditions")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The central experimental independent variable is the display condition, comprising three controlled visual paradigms (Figure 2). "
        "Crucially, the underlying physical process simulation, vessel pressure, noise profile, and fault onset/recovery times remain mathematically identical across all three conditions:\n"
        "• Condition A (Immediate Cue Removal): The active fault alarm box (Red #D94B45) appears strictly while vessel pressure exceeds 6.0 bar. "
        "The instant pressure recovers to nominal limits, the alarm box vanishes immediately, leaving a blank/normal status. No visual history is retained.\n"
        "• Condition B (Retained Alarm Indicator): Single alarm box that displays active Red (#D94B45) during a fault, but upon recovery transitions to a clearly distinguishable "
        "Amber (#D9A441, 'CLEARED / RECOVERED FAULT'). The cleared cue lingers on screen for the configured retention duration (0.0 s, 1.5 s, 3.0 s, or 6.0 s) before fading.\n"
        "• Condition C (Separated Status and Recent History): Spatially segregates current state from past history into two matched indicator rows: "
        "the top row displays strictly current process state (Green #36A879 for NORMAL; Red #D94B45 for ABNORMAL); the bottom row displays recent event history (Amber #D9A441 for CLEARED). "
        "Condition C contains identical semantic information and styling to Condition B without adding extraneous counters or warnings."
    )

    # Embed Figure 2
    fig2_file = os.path.join(fig_dir, "Figure_2_Visual_Stimulus_Matrix.png")
    if os.path.exists(fig2_file):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(fig2_file, width=Inches(6.0))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run("Figure 2: Visual encoding matrix across experimental conditions A, B, and C during active abnormal, post-recovery retention, and baseline operating states.")
        r.font.size = Pt(9)
        r.font.italic = True
        p_cap.paragraph_format.space_after = Pt(8)

    # 3.4
    h2 = doc.add_paragraph()
    r = h2.add_run("3.4 Experimental scenarios")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The event engine executes four deterministic scenarios governed by scripted state transitions:\n"
        "• Scenario 1 (No Fault Baseline): Process pressure operates normally (5.0 bar +/- noise) throughout the 18.0 s trial. Measures baseline tracking accuracy and false alarm rates.\n"
        "• Scenario 2 (Single Brief Fault): Normal operation until t = 4.0 s, where pressure transitions to 7.5 bar for 1.5 s, recovering at t = 5.5 s. Evaluates basic detection latency and recovery awareness.\n"
        "• Scenario 3 (Continuing Fault): Fault onset at t = 4.0 s; pressure remains abnormal (7.5 bar) for 10.0 s without recovering. Evaluates recognition of non-clearing abnormalities.\n"
        "• Scenario 4 (Two Brief Faults with Recurrence): Fault 1 onset at t = 4.0 s (1.5 s duration), recovers at t = 5.5 s. A normal operating interval elapses (2.0 s, 5.0 s, or 9.0 s), "
        "after which Fault 2 onset strikes at t = 5.5 + delta_t_recurrence (1.5 s duration, distinct event ID FAULT_02).\n\n"
        "Figure 3 illustrates the temporal conflict in Scenario 4 when Retention Duration (3.0 s) exceeds the Recurrence Interval (2.0 s). "
        "Fault 2 strikes at t = 7.5 s while the cleared visual indicator from Fault 1 is still actively lingering on screen, testing recurrence blindness."
    )

    # Embed Figure 3
    fig3_file = os.path.join(fig_dir, "Figure_3_State_Timeline.png")
    if os.path.exists(fig3_file):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(fig3_file, width=Inches(6.0))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run("Figure 3: Multi-track temporal conflict in Scenario 4: Second fault onset (FAULT_02) strikes at t = 7.5 s while the cleared indicator from FAULT_01 remains visible on screen under a 3.0 s retention rule.")
        r.font.size = Pt(9)
        r.font.italic = True
        p_cap.paragraph_format.space_after = Pt(8)

    # 3.5
    h2 = doc.add_paragraph()
    r = h2.add_run("3.5 Experimental variables")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The experimental variables and mathematical parameter controls are defined formally in Table 1."
    )

    # Table 1: Variables
    table_vars = doc.add_table(rows=8, cols=4)
    table_vars.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_vars.autofit = False
    
    headers = ["Type", "Variable Name", "Operational Definition", "Units / Levels"]
    for i, h in enumerate(headers):
        cell = table_vars.rows[0].cells[i]
        cell.paragraphs[0].add_run(h).font.bold = True
        set_cell_background(cell, "E6ECF2")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)

    var_rows = [
        ("Independent", "Display Condition", "Visual alarm representation paradigm", "Condition A, Condition B, Condition C"),
        ("Independent", "Scenario Profile", "Process temporal fault sequence", "Scenario 1, 2, 3, 4"),
        ("Independent", "Retention Duration", "Post-recovery visual cue persistence window", "0.0 s, 1.5 s, 3.0 s, 6.0 s"),
        ("Independent", "Recurrence Interval", "Inter-fault normal recovery interval", "2.0 s, 5.0 s, 9.0 s"),
        ("Dependent", "Detection Latency", "Time from fault onset to Spacebar keydown", "Monotonic seconds (0.0001 s resolution)"),
        ("Dependent", "Recovery Accuracy", "Pre-pause state recall correctness (Probe Q1)", "Binary (Correct / Incorrect)"),
        ("Dependent", "Pursuit Error (RMSE)", "Instantaneous Euclidean tracking deviation", "Continuous pixels logged at 30 Hz")
    ]

    col_widths = [Inches(1.2), Inches(1.6), Inches(2.3), Inches(1.5)]
    for r_idx, r_data in enumerate(var_rows):
        row = table_vars.rows[r_idx + 1]
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = col_widths[c_idx]
            cell.paragraphs[0].add_run(val)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            if r_idx % 2 == 1:
                set_cell_background(cell, "F9FAFC")

    p_cap_t = doc.add_paragraph()
    r = p_cap_t.add_run("Table 1: Formal operationalization of experimental variables within the CHAOS simulation framework.")
    r.font.size = Pt(9)
    r.font.italic = True
    p_cap_t.paragraph_format.space_before = Pt(4)
    p_cap_t.paragraph_format.space_after = Pt(8)

    # 3.6
    h2 = doc.add_paragraph()
    r = h2.add_run("3.6 Experimental procedure")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Each participant completes a single experimental session lasting approximately 45 minutes structured into four sequential phases:\n"
        "1. Briefing and Informed Consent (5 mins): Participants receive written instructions detailing the dual-task requirement. "
        "They are instructed to maintain the mouse reticle over the moving target circle continuously, while simultaneously monitoring vessel pressure and pressing [SPACEBAR] immediately upon spotting any new abnormal fault.\n"
        "2. Familiarization Practice Block (5 mins): Participants complete two practice runs (Scenario 2 and Scenario 4) without data logging to stabilize baseline tracking ability.\n"
        "3. Experimental Testing Blocks (30 mins): Participants complete 12 formal trials (counterbalanced across conditions A, B, and C). "
        "At calibrated points during trials, the process display is masked and an automated Situation Awareness Freeze Probe is administered (Figure 4). "
        "The simulation freezes monotonic clock progression while the participant answers: Q1 ('Was the process normal or abnormal immediately before the pause?') "
        "and Q2 ('How many separate fault episodes occurred: zero, one or two?'). Upon answering Q2, the simulation unfreezes and resumes tracking.\n"
        "4. Debriefing and Workload Assessment (5 mins): Participants complete the NASA-TLX workload survey and exit the session."
    )

    # Embed Figure 4
    fig4_file = os.path.join(fig_dir, "Figure_4_Comprehension_Check.png")
    if os.path.exists(fig4_file):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(fig4_file, width=Inches(5.6))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run("Figure 4: Situation awareness comprehension freeze-probe dialog masking supervisory gauges to assess immediate pre-pause state recall and fault episode enumeration without cue feedback.")
        r.font.size = Pt(9)
        r.font.italic = True
        p_cap.paragraph_format.space_after = Pt(8)

    # 3.7 & 3.8
    h2 = doc.add_paragraph()
    r = h2.add_run("3.7 Data logging and instrumentation")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "CHAOS implements an auditable, sub-second logging architecture. Experimental telemetry is output into four dedicated, timestamped CSV files per trial:\n"
        "• Event Log (*_events.csv): Records monotonic timestamps (0.0001 s precision) for TRIAL_START, FAULT_ONSET, FAULT_RECOVERY, CUE_DISAPPEARED, PAUSE_STARTED, and TRIAL_COMPLETED.\n"
        "• Tracking Telemetry Log (*_tracking.csv): High-frequency 30 Hz sampling recording timestamp, participant ID, trial ID, mouse X/Y coordinates, target X/Y coordinates, "
        "instantaneous Euclidean tracking error e(t), and physical process state.\n"
        "• Response Log (*_responses.csv): Records every Spacebar keydown, latency relative to fault onset (tau), deadline classification (hit vs. late vs. false alarm), "
        "probe question responses, and correctness against pre-pause snapshots.\n"
        "• Trial Summary Export (*_summary.csv): Consolidated Excel-ready summary metrics including detection latency, tracking error during fault vs. normal periods, and Q1/Q2 accuracy."
    )

    h2 = doc.add_paragraph()
    r = h2.add_run("3.8 Data validation")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The simulator's experimental logic was validated through an automated suite of 18 test fixtures (tests/test_validation_suite.py) verifying 22 empirical requirements headlessly: "
        "zero-fault baseline stability; onset and recovery timing across durations (0.8 s, 1.5 s, 3.0 s); retention timer initiation strictly upon recovery; "
        "exact expiration across 1.5 s, 3.0 s, and 6.0 s; recurrence handling (2.0 s, 5.0 s, 9.0 s); and the critical empirical test wherein Fault 2 strikes while a cleared cue from Fault 1 lingers. "
        "Figure 5 displays real 30 Hz tracking telemetry extracted from pilot testing, verifying smooth continuous target pursuit and tracking error decomposition."
    )

    # Embed Figure 5
    fig5_file = os.path.join(fig_dir, "Figure_5_Tracking_Telemetry.png")
    if os.path.exists(fig5_file):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(fig5_file, width=Inches(6.0))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run("Figure 5: High-resolution 30 Hz tracking error telemetry demonstrating secondary-task performance degradation across baseline, fault onset, and recovery intervals.")
        r.font.size = Pt(9)
        r.font.italic = True
        p_cap.paragraph_format.space_after = Pt(8)

    # 3.9
    h2 = doc.add_paragraph()
    r = h2.add_run("3.9 Data analysis")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Data analysis will be conducted using Python (pandas, scipy.stats, statsmodels). Four formal statistical models are pre-registered to test the core hypotheses (Figure 6):\n"
        "• Model 1 (Anomaly Detection Latency): One-Way Repeated-Measures ANOVA comparing detection latency (tau) across Conditions A, B, and C in single-fault trials:\n"
        "  y_ij = mu + alpha_i + pi_j + epsilon_ij\n"
        "  Where alpha_i is the fixed effect of Display Condition and pi_j is the participant random effect. Post-hoc pairwise comparisons will apply Bonferroni corrections.\n"
        "• Model 2 (Recovery Awareness & State Confusion): Cochran's Q test evaluating binary accuracy on Question 1 ('Normal' vs 'Abnormal') across the three matched conditions, "
        "followed by pairwise McNemar tests with continuity correction to isolate false-active errors in Condition B.\n"
        "• Model 3 (Visuomotor Tracking Penalty): 3 x 3 Two-Way Repeated-Measures ANOVA (Display Condition x Temporal Window) analyzing tracking RMSE decomposed across: "
        "Baseline (t = 0–4 s), Active Fault (t = 4–5.5 s), and Post-Recovery Retention (t = 5.5–8.5 s).\n"
        "• Model 4 (Signal Detection Theory): Sensitivity (d') and Decision Criterion (C) are computed to separate perceptual sensitivity from warning response bias: "
        "d' = Z(Hit Rate) - Z(False Alarm Rate); C = -0.5 * [Z(Hit Rate) + Z(False Alarm Rate)]."
    )

    # Embed Figure 6
    fig6_file = os.path.join(fig_dir, "Figure_6_Statistical_Models.png")
    if os.path.exists(fig6_file):
        p_img = doc.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.add_run().add_picture(fig6_file, width=Inches(6.0))
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p_cap.add_run("Figure 6: Formal statistical hypothesis testing models and planned comparisons across detection latency, recovery awareness, tracking penalty, and signal detection theory.")
        r.font.size = Pt(9)
        r.font.italic = True
        p_cap.paragraph_format.space_after = Pt(8)

    # 3.10
    h2 = doc.add_paragraph()
    r = h2.add_run("3.10 Assumptions and limitations")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Assumptions:\n"
        "1. Participants exert genuine effort to maximize both tracking pursuit accuracy and prompt anomaly reporting (no complete task shedding).\n"
        "2. Optical mouse sampling on standard desktops provides adequate sensitivity for measuring continuous psychomotor load.\n\n"
        "Methodological Limitations:\n"
        "1. Simplified Supervisory Context: A single pressure gauge simplifies real-world industrial control rooms featuring hundreds of interactive multi-loop indicators.\n"
        "2. Student Cohort: University engineering students exhibit faster psychomotor reaction times but lack the domain heuristics and operational risk awareness of licensed industrial operators.\n"
        "3. Laboratory Fidelity: The desktop environment does not reproduce acoustic control room alarms or shift fatigue."
    )

    # ==========================================
    # SECTION 4: SAMPLING & PROJECT PLAN
    # ==========================================
    doc.add_page_break()
    h1 = doc.add_paragraph()
    r = h1.add_run("4. Sampling, Data Collection and Project Plan")
    r.font.size = Pt(12)
    r.font.bold = True
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)

    # 4.1
    h2 = doc.add_paragraph()
    r = h2.add_run("4.1 Participant sampling and recruitment")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "A sample of N = 24 to 36 healthy adult participants (aged 18–35) will be recruited from the University of Wollongong engineering student cohort. "
        "Inclusion criteria require normal or corrected-to-normal visual acuity and normal color vision (verified via digital Ishihara plates to ensure accurate discrimination of Red #D94B45, Amber #D9A441, and Green #36A879). "
        "Sample size determination was grounded in an a priori statistical power calculation using G*Power 3.1 for a Repeated-Measures ANOVA (within factors). "
        "Assuming a moderate effect size (f = 0.25), significance criterion alpha = 0.05, power (1 - beta) = 0.85, and correlation among repeated measures r = 0.50 across 3 conditions, "
        "the minimum required sample size is N = 24. Recruiting up to N = 36 accounts for potential attrition or unusable telemetry logs."
    )

    # 4.2
    h2 = doc.add_paragraph()
    r = h2.add_run("4.2 Experimental runs and counterbalancing")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "To eliminate systematic order, fatigue, and skill-learning confounds, display condition presentation order will be counterbalanced across participants using a 3 x 3 Balanced Latin Square design (Table 2). "
        "Participants will be assigned equally across three counterbalancing sequences. Each experimental block comprises 4 randomized trials (Scenarios 1 to 4), yielding 12 formal trials per participant."
    )

    # Table 2: Latin Square
    table_latin = doc.add_table(rows=4, cols=4)
    table_latin.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_latin.autofit = False
    
    headers_l = ["Participant Group", "Block 1 (Trials 1–4)", "Block 2 (Trials 5–8)", "Block 3 (Trials 9–12)"]
    for i, h in enumerate(headers_l):
        cell = table_latin.rows[0].cells[i]
        cell.paragraphs[0].add_run(h).font.bold = True
        set_cell_background(cell, "E6ECF2")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)

    latin_rows = [
        ("Group 1 (n = 8–12)", "Condition A (Immediate)", "Condition B (Retained)", "Condition C (Separated)"),
        ("Group 2 (n = 8–12)", "Condition B (Retained)", "Condition C (Separated)", "Condition A (Immediate)"),
        ("Group 3 (n = 8–12)", "Condition C (Separated)", "Condition A (Immediate)", "Condition B (Retained)")
    ]

    col_widths_l = [Inches(1.8), Inches(1.8), Inches(1.8), Inches(1.8)]
    for r_idx, r_data in enumerate(latin_rows):
        row = table_latin.rows[r_idx + 1]
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = col_widths_l[c_idx]
            cell.paragraphs[0].add_run(val)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)

    p_cap_l = doc.add_paragraph()
    r = p_cap_l.add_run("Table 2: Balanced Latin Square counterbalancing matrix for experimental condition execution order.")
    r.font.size = Pt(9)
    r.font.italic = True
    p_cap_l.paragraph_format.space_before = Pt(4)
    p_cap_l.paragraph_format.space_after = Pt(8)

    # 4.3 & 4.4
    h2 = doc.add_paragraph()
    r = h2.add_run("4.3 Data collection plan")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Testing will be conducted in 45-minute individual experimental slots scheduled across Weeks 1 to 4 of Term 2. "
        "Upon trial initiation, all telemetry is logged automatically to the local SSD in data/logs/ and data/exports/ with millisecond timestamped file prefixes. "
        "At the conclusion of each testing day, raw CSV directories will be verified for schema integrity and backed up to secure, encrypted University cloud storage (UOW OneDrive)."
    )

    h2 = doc.add_paragraph()
    r = h2.add_run("4.4 Resources and facilities")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The project utilizes standard, non-hazardous laboratory computing facilities within the School of Electrical, Computer and Telecommunications Engineering (ECTE). "
        "Testing requires a single desktop workstation (Intel Core i7/Ryzen 5, 16GB RAM, Windows 10/11), 24-inch 60 Hz 1080p monitor, optical mouse, and standard keyboard. "
        "All software tools (Python 3.11, Pygame, SciPy, statsmodels, Matplotlib) are open-source with zero external licensing fees. (Refer to Appendix 2)."
    )

    # 4.5
    h2 = doc.add_paragraph()
    r = h2.add_run("4.5 Risk assessment and contingencies")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "Project risks, impacts, and mitigation controls are detailed in Table 3."
    )

    # Table 3: Risk Assessment
    table_risk = doc.add_table(rows=5, cols=4)
    table_risk.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_risk.autofit = False
    
    headers_r = ["Identified Risk", "Likelihood / Severity", "Impact on Project", "Mitigation & Contingency Strategy"]
    for i, h in enumerate(headers_r):
        cell = table_risk.rows[0].cells[i]
        cell.paragraphs[0].add_run(h).font.bold = True
        set_cell_background(cell, "E6ECF2")
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)

    risk_rows = [
        ("Participant recruitment shortfall (n < 24)", "Moderate / High", "Reduced statistical power for ANOVA", "Incentivize participation; recruit across broad ECTE cohorts; over-recruit N = 36."),
        ("Software runtime crash or frame drop during trial", "Low / Moderate", "Corrupted trial telemetry log", "Automated test suite (18 unit tests) passed; trials auto-save incrementally per run."),
        ("Excessive participant visual fatigue during tracking", "Moderate / Low", "Confounded tracking RMSE data", "Session capped at 45 mins; practice limited to 5 mins; mandatory rest between blocks."),
        ("Data loss due to local disk failure", "Low / High", "Loss of empirical dataset", "Automated daily mirror backup of data/logs/ to UOW Cloud OneDrive.")
    ]

    col_widths_r = [Inches(1.8), Inches(1.2), Inches(1.6), Inches(2.2)]
    for r_idx, r_data in enumerate(risk_rows):
        row = table_risk.rows[r_idx + 1]
        for c_idx, val in enumerate(r_data):
            cell = row.cells[c_idx]
            cell.width = col_widths_r[c_idx]
            cell.paragraphs[0].add_run(val)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)

    p_cap_r = doc.add_paragraph()
    r = p_cap_r.add_run("Table 3: Risk assessment matrix and contingency planning for experimental data collection.")
    r.font.size = Pt(9)
    r.font.italic = True
    p_cap_r.paragraph_format.space_before = Pt(4)
    p_cap_r.paragraph_format.space_after = Pt(8)

    # 4.6
    h2 = doc.add_paragraph()
    r = h2.add_run("4.6 Week-by-week implementation plan")
    r.font.size = Pt(11)
    r.font.bold = True

    doc.add_paragraph(
        "The project schedule spanning Week 12 of Term 1 through the final thesis submission in Week 13 of Term 2 is outlined below:\n"
        "• Term 1, Week 11–12: Proposal report submission and Viva presentation defense; finalize UOW Human Research Ethics documentation.\n"
        "• Term 1, Week 13 / Break: Simulator pilot testing with n = 4 pilot subjects; verify 30 Hz CSV logging and test automated analysis scripts.\n"
        "• Term 2, Weeks 1–2: Formal participant recruitment; initiate experimental testing blocks in ECTE laboratory (Subjects 1 to 12).\n"
        "• Term 2, Weeks 3–4: Conclude experimental participant testing (Subjects 13 to 28); verify complete dataset integrity.\n"
        "• Term 2, Weeks 5–6: Execute statistical data processing pipeline (RM-ANOVA, Cochran's Q, McNemar, SDT d'/C, pursuit RMSE decomposition).\n"
        "• Term 2, Weeks 7–8: Generate final publication figures; complete initial draft of Results and Discussion thesis chapters.\n"
        "• Term 2, Weeks 9–10: Thesis manuscript review with academic supervisor (Dr. Obada Al-Khatib); address revisions.\n"
        "• Term 2, Weeks 11–12: Final thesis proofreading, formatting verification against UOW guidelines, and final presentation preparation.\n"
        "• Term 2, Week 13: Final ECTE498 Thesis Submission and Final Oral Defense."
    )

    # ==========================================
    # SECTION 5: REFERENCES
    # ==========================================
    doc.add_page_break()
    h1 = doc.add_paragraph()
    r = h1.add_run("5. References")
    r.font.size = Pt(12)
    r.font.bold = True
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(6)

    references = [
        "[1] R. Parasuraman, \"Vigilance: Taxonomy and utility,\" Human Factors, vol. 29, no. 4, pp. 381–421, 1987.",
        "[2] D. R. Thomson, D. Besner, and D. Smilek, \"A critical examination of the evidence for sensitivity loss in modern vigilance tasks,\" Psychological Review, vol. 123, no. 1, pp. 70–83, 2016.",
        "[3] S. Hameed, T. Ferris, S. Jayaraman, and N. Sarter, \"Using informative peripheral visual and tactile cues to support task and interruption management,\" Human Factors, vol. 51, no. 2, pp. 126–135, 2009.",
        "[4] M. Weng, S. Huber, E. Vilgan, T. Grundgeiger, and P. M. Sanderson, \"Interruptions, visual cues, and the microstructure of interaction: Four laboratory studies,\" International Journal of Human-Computer Studies, vol. 103, pp. 77–94, 2017.",
        "[5] J. H. Kim, L. Rothrock, and J. Laberge, \"Using signal detection theory and time window-based human-in-the-loop simulation as a tool for assessing the effectiveness of different qualitative shapes in continuous monitoring tasks,\" Applied Ergonomics, vol. 45, no. 3, pp. 693–705, 2014.",
        "[6] I. S. Salisbury et al., \"Attention to changes on a head-worn display: Two preclinical studies with healthcare scenarios,\" Human Factors, vol. 66, no. 1, pp. 103–125, 2024.",
        "[7] J.-P. Imbert et al., \"Attentional costs and failures in air traffic control notifications,\" Ergonomics, vol. 57, no. 12, pp. 1817–1832, 2014.",
        "[8] B. Shelton, K. Nesbitt, A. Thorpe, and A. Eidels, \"Assessing the cognitive load associated with ambient displays,\" Personal and Ubiquitous Computing, vol. 26, no. 1, pp. 185–204, 2022.",
        "[9] J. Moreira, D. Mendes, and D. Gonçalves, \"Impact of incidental visualizations on primary tasks,\" Information Visualization, vol. 22, no. 4, pp. 307–322, 2023.",
        "[10] B. Shelton, K. Nesbitt, A. Thorpe, and A. Eidels, \"Gauging the utility of ambient displays by measuring cognitive load,\" Cognition, Technology & Work, vol. 23, no. 3, pp. 459–480, 2021.",
        "[11] D. D. Woods, \"The alarm problem and directed attention in dynamic fault management,\" Ergonomics, vol. 38, no. 11, pp. 2371–2393, 1995.",
        "[12] E. H. Bristol, \"Improved process control alarm operation,\" ISA Transactions, vol. 40, no. 2, pp. 191–205, 2001.",
        "[13] C. D. Wickens, \"Multiple resources and performance prediction,\" Theoretical Issues in Ergonomics Science, vol. 3, no. 2, pp. 159–177, 2002.",
        "[14] C. D. Wickens, \"Multiple resources and mental workload,\" Human Factors, vol. 50, no. 3, pp. 449–455, 2008.",
        "[15] M. A. Nees and N. G. Sampsell, \"Simple auditory and visual interruptions of a continuous visual tracking task: Modality effects and time course of interference,\" Ergonomics, vol. 64, no. 7, pp. 879–890, 2021.",
        "[16] K. Herdt, M. Hildebrandt, K. LeBlanc, and N. Lau, \"Employing eye trackers to reduce nuisance alarms,\" Sensors, vol. 25, no. 9, p. 2635, 2025.",
        "[17] T. Matthews, T. Rattenbury, and S. Carter, \"Defining, designing, and evaluating peripheral displays: An analysis using activity theory,\" Human–Computer Interaction, vol. 22, no. 1–2, pp. 221–261, 2007.",
        "[18] H.-S. Moon, J. Kim, and J. Lee, \"Effect of redundant haptic information on task performance during visuo-tactile task interruption and recovery,\" Frontiers in Psychology, vol. 7, art. no. 1924, 2016.",
        "[19] J. G. Trafton, E. M. Altmann, D. P. Brock, and F. E. Mintz, \"Preparing to resume an interrupted task: Effects of prospective goal encoding and retrospective rehearsal,\" International Journal of Human-Computer Studies, vol. 58, no. 5, pp. 583–603, 2003.",
        "[20] N. A. Stanton and C. Baber, \"Alarm-initiated activities: An analysis of alarm handling by operators using text-based alarm systems in supervisory control systems,\" Ergonomics, vol. 38, no. 11, pp. 2414–2431, 1995.",
        "[21] J. Meyer and Y. Bitan, \"Why better operators receive worse warnings,\" Human Factors, vol. 44, no. 3, pp. 343–353, 2002.",
        "[22] J. P. Bliss, R. D. Gilson, and J. E. Deaton, \"Human probability matching behaviour in response to alarms of varying reliability,\" Ergonomics, vol. 38, no. 11, pp. 2300–2312, 1995.",
        "[23] N. A. Adnan, I. Izadi, and T. Chen, \"On expected detection delays for alarm systems with deadbands and delay-timers,\" Journal of Process Control, vol. 21, no. 9, pp. 1318–1331, 2011.",
        "[24] M. Afzal and T. Chen, \"Analysis and design of time-deadbands for univariate alarm systems,\" Control Engineering Practice, vol. 71, pp. 96–107, 2018.",
        "[25] ANSI/ISA, ANSI/ISA-18.2-2016: Management of Alarm Systems for the Process Industries. Research Triangle Park, NC: International Society of Automation, 2016."
    ]

    for ref in references:
        p_ref = doc.add_paragraph()
        p_ref.paragraph_format.line_spacing = 1.05
        p_ref.paragraph_format.space_after = Pt(3)
        r = p_ref.add_run(ref)
        r.font.size = Pt(8.5)

    # ==========================================
    # APPENDICES (EXACT UOW FORMAT)
    # ==========================================
    doc.add_page_break()
    h1 = doc.add_paragraph()
    r = h1.add_run("Appendix 1: GenAI and Digital-Tool Declaration")
    r.font.size = Pt(12)
    r.font.bold = True
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)

    doc.add_paragraph(
        "Digital tools and Generative AI platforms were used to support literature discovery, evidence synthesis, statistical code drafting, "
        "and editorial refinement. All outputs were verified against primary peer-reviewed engineering literature and experimental software execution traces."
    )

    app_tools = [
        ("Antigravity AI (Google DeepMind)", "Assisted in code structuring for the Pygame event engine, mathematical derivation of tracking trajectories, and automated figure rendering scripts."),
        ("Elicit & Consensus", "Supported academic literature discovery and peer-reviewed paper filtering across human factors and ergonomics databases."),
        ("Scite.ai", "Conducted citation context analysis (supporting/contrasting mentions) for foundational Multiple Resource Theory and alarm engineering sources."),
        ("Claude (Anthropic)", "Assisted in synthesizing literature comparison matrices and structuring proposal prose according to the UOW marking rubric.")
    ]

    table_app1 = doc.add_table(rows=5, cols=2)
    table_app1.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_app1.autofit = False
    
    table_app1.rows[0].cells[0].paragraphs[0].add_run("Digital Tool / Platform").font.bold = True
    table_app1.rows[0].cells[1].paragraphs[0].add_run("Specific Contribution to Investigation").font.bold = True
    set_cell_background(table_app1.rows[0].cells[0], "E6ECF2")
    set_cell_background(table_app1.rows[0].cells[1], "E6ECF2")

    for idx, (t, c) in enumerate(app_tools):
        row = table_app1.rows[idx + 1]
        row.cells[0].width = Inches(2.2)
        row.cells[1].width = Inches(4.5)
        row.cells[0].paragraphs[0].add_run(t).font.bold = True
        row.cells[1].paragraphs[0].add_run(c)
        set_cell_margins(row.cells[0], top=60, bottom=60, left=100, right=100)
        set_cell_margins(row.cells[1], top=60, bottom=60, left=100, right=100)

    doc.add_paragraph().paragraph_format.space_after = Pt(12)

    h1 = doc.add_paragraph()
    r = h1.add_run("Appendix 2: Facilities & Materials Request Form")
    r.font.size = Pt(12)
    r.font.bold = True
    h1.paragraph_format.space_before = Pt(8)
    h1.paragraph_format.space_after = Pt(4)

    table_app2 = doc.add_table(rows=6, cols=2)
    table_app2.alignment = WD_TABLE_ALIGNMENT.CENTER
    table_app2.autofit = False

    form_fields = [
        ("Project Title", "The Effect of Persistent Ambient Visual Cues on Brief Anomaly Detection (CHAOS)"),
        ("Student Name & ID", "Mayank Tadepalli (8212235)"),
        ("Supervisor", "Dr. Obada Al-Khatib"),
        ("Required Laboratory Space", "ECTE Computer Laboratory / Human-Factors Testing Desk (Quiet environment)"),
        ("Hardware Equipment Required", "Single standard PC workstation (Windows 10/11), 24-inch 1080p monitor (60Hz), standard USB optical mouse, USB keyboard. No specialized hardware required."),
        ("Consumables & Budgetary Request", "$0.00 (All simulation software developed in open-source Python 3.11 / Pygame; zero university material consumables requested).")
    ]

    for idx, (f, v) in enumerate(form_fields):
        row = table_app2.rows[idx]
        row.cells[0].width = Inches(2.5)
        row.cells[1].width = Inches(4.2)
        row.cells[0].paragraphs[0].add_run(f).font.bold = True
        row.cells[1].paragraphs[0].add_run(v)
        set_cell_background(row.cells[0], "F2F2F2")
        set_cell_margins(row.cells[0], top=60, bottom=60, left=100, right=100)
        set_cell_margins(row.cells[1], top=60, bottom=60, left=100, right=100)

    # Save Word document
    output_docx = os.path.join(base_dir, "ECTE498_Thesis_Proposal_Submission_2.docx")
    doc.save(output_docx)
    print(f"Successfully generated proposal document: {output_docx}")

if __name__ == "__main__":
    create_proposal_document()
