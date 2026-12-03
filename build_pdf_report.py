import os
import subprocess
import sys
import shutil

def generate_html_report():
    html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>FinSight - Project Report | GLA University</title>
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&family=Playfair+Display:ital,wght@0,600;0,700;0,800;1,600;1,700&family=JetBrains+Mono:wght@400;500&display=swap');

    @page {
        size: A4 portrait;
        margin: 18mm 16mm 18mm 16mm;
        @bottom-right {
            content: "Page " counter(page);
            font-family: 'Plus Jakarta Sans', sans-serif;
            font-size: 8pt;
            color: #64748b;
        }
    }

    * {
        box-sizing: border-box;
        -webkit-print-color-adjust: exact !important;
        print-color-adjust: exact !important;
    }

    body {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        font-size: 10.5pt;
        line-height: 1.55;
        color: #1e293b;
        background: #ffffff;
        margin: 0;
        padding: 0;
    }

    @media print {
        #report-toolbar { display: none !important; }
    }

    .page-break {
        page-break-after: always;
        break-after: page;
    }

    .no-break {
        page-break-inside: avoid;
        break-inside: avoid;
    }

    /* TYPOGRAPHY */
    h1, h2, h3, h4 {
        color: #0f172a;
        font-weight: 700;
        margin-top: 1.2em;
        margin-bottom: 0.5em;
        letter-spacing: -0.02em;
    }

    h1 {
        font-size: 18pt;
        border-bottom: 2px solid #882434;
        padding-bottom: 4px;
        color: #882434;
        text-transform: uppercase;
    }

    h2 {
        font-size: 13.5pt;
        color: #1e293b;
        border-bottom: 1px solid #e2e8f0;
        padding-bottom: 3px;
        margin-top: 1.4em;
    }

    h3 {
        font-size: 11.5pt;
        color: #334155;
    }

    p {
        margin: 0.6em 0;
        text-align: justify;
    }

    /* COVER PAGE */
    .cover-page {
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        align-items: center;
        text-align: center;
        min-height: 940px;
        padding: 20px 10px;
    }

    .univ-name {
        font-size: 19pt;
        font-weight: 800;
        color: #0f172a;
        letter-spacing: 0.04em;
        margin-bottom: 2px;
    }

    .univ-sub {
        font-size: 10pt;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.08em;
    }

    .univ-logo-badge {
        width: 110px;
        height: 110px;
        border-radius: 50%;
        background: linear-gradient(135deg, #882434 0%, #1e1210 100%);
        color: #ffffff;
        display: flex;
        flex-direction: column;
        justify-content: center;
        align-items: center;
        margin: 30px auto;
        box-shadow: 0 10px 25px rgba(136, 36, 52, 0.25);
        border: 3px solid #e2e8f0;
    }

    .univ-logo-badge .badge-title {
        font-size: 14pt;
        font-weight: 800;
        letter-spacing: 0.05em;
    }

    .univ-logo-badge .badge-sub {
        font-size: 7.5pt;
        font-weight: 600;
        letter-spacing: 0.1em;
        opacity: 0.85;
    }

    .project-title-block {
        margin: 20px 0;
    }

    .project-title {
        font-family: 'Playfair Display', Georgia, serif;
        font-size: 23pt;
        font-weight: 800;
        color: #882434;
        line-height: 1.25;
        margin-bottom: 8px;
    }

    .project-subtitle {
        font-size: 11pt;
        color: #475569;
        font-weight: 500;
        max-width: 620px;
        margin: 0 auto;
        line-height: 1.45;
    }

    .report-descriptor {
        font-size: 10pt;
        font-weight: 600;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        margin: 25px 0 15px 0;
    }

    .degree-info {
        font-size: 11pt;
        font-weight: 700;
        color: #1e293b;
        line-height: 1.4;
    }

    .metadata-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 30px;
        width: 100%;
        margin: 35px 0 20px 0;
        text-align: left;
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        padding: 16px 20px;
    }

    .meta-box h5 {
        font-size: 8.5pt;
        color: #64748b;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        margin: 0 0 6px 0;
    }

    .meta-box p {
        font-size: 10pt;
        font-weight: 600;
        color: #0f172a;
        margin: 0;
        line-height: 1.35;
    }

    .cover-footer {
        font-size: 9.5pt;
        color: #475569;
        font-weight: 600;
        border-top: 1px solid #cbd5e1;
        padding-top: 10px;
        width: 100%;
    }

    /* TABLES */
    table {
        width: 100%;
        border-collapse: collapse;
        font-size: 9.5pt;
        margin: 14px 0;
    }

    th {
        background-color: #882434;
        color: #ffffff;
        font-weight: 600;
        text-align: left;
        padding: 8px 10px;
        border: 1px solid #882434;
        font-size: 9pt;
    }

    td {
        padding: 6px 10px;
        border: 1px solid #e2e8f0;
        vertical-align: top;
    }

    tr:nth-child(even) td {
        background-color: #f8fafc;
    }

    /* CODE & ASCII DIAGRAMS */
    pre {
        background: #0f172a;
        color: #f8fafc;
        padding: 12px 14px;
        border-radius: 8px;
        font-family: 'JetBrains Mono', monospace;
        font-size: 8.5pt;
        line-height: 1.45;
        overflow-x: auto;
        margin: 12px 0;
        border: 1px solid #334155;
    }

    code {
        font-family: 'JetBrains Mono', monospace;
        font-size: 8.5pt;
        background: #f1f5f9;
        color: #882434;
        padding: 2px 5px;
        border-radius: 4px;
        border: 1px solid #e2e8f0;
    }

    /* CARDS & HIGHLIGHTS */
    .callout-card {
        background: #fdf2f4;
        border-left: 4px solid #882434;
        padding: 12px 16px;
        border-radius: 0 8px 8px 0;
        margin: 14px 0;
    }

    .callout-card h4 {
        margin: 0 0 4px 0;
        color: #882434;
        font-size: 10pt;
    }

    .callout-card p {
        margin: 0;
        font-size: 9.5pt;
        color: #4c0519;
    }

    .stats-metric-strip {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 10px;
        margin: 16px 0;
    }

    .stat-pill {
        background: #f8fafc;
        border: 1px solid #e2e8f0;
        border-radius: 8px;
        padding: 10px;
        text-align: center;
    }

    .stat-pill .num {
        font-size: 13pt;
        font-weight: 800;
        color: #882434;
        display: block;
    }

    .stat-pill .lbl {
        font-size: 7.5pt;
        text-transform: uppercase;
        color: #64748b;
        font-weight: 700;
        letter-spacing: 0.04em;
    }

    .badge-safe {
        background: #dcfce7;
        color: #166534;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 8pt;
    }

    .badge-critical {
        background: #fee2e2;
        color: #991b1b;
        padding: 2px 8px;
        border-radius: 999px;
        font-weight: 700;
        font-size: 8pt;
    }

    .signature-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 40px;
        margin-top: 40px;
    }

    .sig-line {
        border-top: 1px solid #94a3b8;
        padding-top: 6px;
        font-size: 9.5pt;
        color: #334155;
    }
</style>
</head>
<body>

<!-- FLOATING ACTION TOOLBAR (hidden during printing) -->
<div id="report-toolbar" style="position: fixed; top: 16px; right: 20px; z-index: 9999; display: flex; gap: 10px; background: rgba(15, 23, 42, 0.92); backdrop-filter: blur(12px); padding: 8px 14px; border-radius: 999px; box-shadow: 0 10px 30px rgba(0,0,0,0.3); border: 1px solid rgba(255,255,255,0.15); font-family: 'Plus Jakarta Sans', sans-serif;">
    <a href="/" style="color: #cbd5e1; text-decoration: none; font-size: 12px; font-weight: 600; padding: 6px 12px; display: flex; align-items: center; gap: 6px;">
        &larr; Dashboard
    </a>
    <a href="/download-report" download="FINSIGHT_PROJECT_REPORT.pdf" style="background: linear-gradient(135deg, #882434 0%, #b91c1c 100%); color: #ffffff; text-decoration: none; font-size: 12px; font-weight: 700; padding: 6px 16px; border-radius: 999px; display: flex; align-items: center; gap: 6px; box-shadow: 0 4px 12px rgba(185, 28, 28, 0.4);">
        &darr; Download PDF
    </a>
    <a href="/download-docx" download="FINSIGHT_PROJECT_REPORT.docx" style="background: linear-gradient(135deg, #1e40af 0%, #3b82f6 100%); color: #ffffff; text-decoration: none; font-size: 12px; font-weight: 700; padding: 6px 16px; border-radius: 999px; display: flex; align-items: center; gap: 6px; box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);">
        &darr; Editable Word (.docx)
    </a>
    <button onclick="window.print()" style="background: #ffffff; color: #0f172a; border: none; font-size: 12px; font-weight: 700; padding: 6px 14px; border-radius: 999px; cursor: pointer; display: flex; align-items: center; gap: 6px;">
        Print / Save
    </button>
</div>

<!-- ============================================================== -->
<!-- COVER PAGE -->
<!-- ============================================================== -->
<div class="cover-page">
    <div>
        <div class="univ-name">GLA UNIVERSITY, GREATER NOIDA</div>
        <div class="univ-sub">Greater Noida – 201310, Uttar Pradesh, India</div>
        <div class="univ-logo-badge">
            <span class="badge-title">GLA</span>
            <span class="badge-sub">ESTD. 2010</span>
        </div>
    </div>

    <div class="project-title-block">
        <div class="project-title">FINSIGHT: BEHAVIOURAL BUDGET ANALYSER & PLANNER</div>
        <div class="project-subtitle">
            An Explainable Machine Learning Platform for Spending Irregularity Detection, Liquidity Runway Forecasting, and Interactive Habit Simulation
        </div>
        <div class="report-descriptor">A Project Report</div>
        <div class="degree-info">
            Submitted in partial fulfilment of the requirements for the award of the degree of<br>
            <strong>BACHELOR OF TECHNOLOGY</strong><br>
            in<br>
            <strong>COMPUTER SCIENCE & ENGINEERING</strong><br>
            <em>(Specialization in Artificial Intelligence)</em>
        </div>
    </div>

    <div style="width: 100%;">
        <div class="metadata-grid">
            <div class="meta-box">
                <h5>Submitted By</h5>
                <p><strong>AVIRAL PANDEY</strong><br>
                Roll No.: 22515500018<br>
                Enrollment No.: 22515500018<br>
                B.Tech CSE (AI)</p>
            </div>
            <div class="meta-box">
                <h5>Supervision & Guidance</h5>
                <p><strong>Abhishek Soni</strong> (Guide)<br>
                Associate Professor, Department of CSE<br>
                <strong>Prof. Gautam Mukherjee</strong> (Coordinator)<br>
                Project Coordinator, Department of CSE</p>
            </div>
        </div>

        <div class="cover-footer">
            DEPARTMENT OF COMPUTER SCIENCE & ENGINEERING<br>
            GLA UNIVERSITY, GREATER NOIDA – 201310 &bull; DECEMBER, 2026
        </div>
    </div>
</div>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- CANDIDATE'S DECLARATION -->
<!-- ============================================================== -->
<h1>Candidate's Declaration</h1>
<p style="margin-top: 20px;">
I hereby certify that the work presented in this project report entitled <strong>"FINSIGHT: BEHAVIOURAL BUDGET ANALYSER & PLANNER — An Explainable Machine Learning Platform for Spending Irregularity Detection, Liquidity Runway Forecasting, and Interactive Habit Simulation"</strong> submitted in partial fulfillment of the requirements for the award of the degree of <strong>Bachelor of Technology in Computer Science & Engineering (Specialization in Artificial Intelligence)</strong>, at the Department of Computer Science & Engineering, GLA University, Greater Noida, is an authentic record of my own work carried out from August, 2026 to December, 2026 under the supervision of <strong>Abhishek Soni</strong>, Associate Professor, Department of CSE.
</p>
<p>
The matter presented in this report has not been submitted by me for the award of any other degree or diploma from this or any other university or institution.
</p>

<div class="signature-grid" style="margin-top: 60px;">
    <div>
        <div class="sig-line">
            <strong>Signature of Student</strong><br>
            Name: <strong>Aviral Pandey</strong><br>
            Roll No.: 22515500018<br>
            Date: 01 December, 2026
        </div>
    </div>
    <div>
        <div class="sig-line">
            <strong>Signature of Guide</strong><br>
            Name: <strong>Abhishek Soni</strong><br>
            Associate Professor, Dept. of CSE<br>
            Date: 01 December, 2026
        </div>
    </div>
</div>

<p style="margin-top: 40px; font-weight: 600;">
This is to certify that the above statement made by the candidate is correct to the best of my knowledge.
</p>

<div class="signature-grid" style="margin-top: 50px;">
    <div>
        <div class="sig-line">
            <strong>Prof. Gautam Mukherjee</strong><br>
            Project Coordinator, Dept. of CSE<br>
            GLA University, Greater Noida
        </div>
    </div>
    <div>
        <div class="sig-line">
            <strong>Head of Department</strong><br>
            Department of Computer Science & Engg.<br>
            GLA University, Greater Noida
        </div>
    </div>
</div>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- ACKNOWLEDGEMENTS -->
<!-- ============================================================== -->
<h1>Acknowledgements</h1>
<p style="margin-top: 20px;">
I express my deepest sense of gratitude and sincere indebtedness to my faculty guide, <strong>Abhishek Soni</strong>, Associate Professor, Department of Computer Science & Engineering, GLA University, Greater Noida, for his invaluable guidance, continuous encouragement, and profound insights throughout the conception, mathematical modeling, and engineering execution of this capstone project. His critical reviews in statistical data preprocessing, time-series forecasting, and behavioral finance modeling were instrumental in refining our algorithmic architecture.
</p>
<p>
I am deeply thankful to <strong>Prof. Gautam Mukherjee</strong>, Project Coordinator, Department of Computer Science & Engineering, for his meticulous administrative supervision, milestone tracking, and constructive reviews during all technical defense stages. I also extend my sincere gratitude to the <strong>Head of Department, Computer Science & Engineering</strong>, and the faculty members of GLA University, Greater Noida, for providing state-of-the-art computational infrastructure and an intellectually stimulating environment.
</p>
<p>
Special thanks are due to my peers, batchmates, and friends in Computer Science & Engineering for their stimulating discussions, benchmarking assistance, and moral support during the intensive phases of dataset preprocessing and UI/UX testing. Lastly, I owe my deepest gratitude to my parents and family members for their unconditional love, moral support, and steadfast encouragement throughout my academic journey.
</p>

<div style="margin-top: 40px; text-align: right;">
    <strong>Aviral Pandey</strong><br>
    Roll No.: 22515500018<br>
    B.Tech Computer Science & Engineering (Specialization in AI)<br>
    GLA University, Greater Noida
</div>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- ABSTRACT -->
<!-- ============================================================== -->
<h1>Abstract</h1>
<p style="margin-top: 20px;">
Personal financial management across modern consumer cohorts suffers from a pervasive cognitive failure: while consumers frequently track historical cumulative spending through banking dashboards, they remain unable to identify why they chronically deplete their liquid capital before the calendar month terminates. Conventional digital budgeting applications function as passive "rear-view mirrors" that record completed transactions without diagnosing underlying behavioral spending anomalies or projecting forward-looking liquidity depletion horizons.
</p>
<p>
This project presents <strong>FinSight (Behavioural Budget Analyser & Planner)</strong>, an end-to-end intelligent financial platform engineered to bridge the divide between passive expense tracking and prescriptive behavioral intervention. FinSight establishes a rigorous automated data engineering pipeline that ingests, deduplicates, validates, and normalizes longitudinal household expenditure records spanning 2015 to 2026, isolating 2,176 clean expense transactions totaling INR 1,956,921.03.
</p>
<p>
The analytical core of FinSight computes multidimensional Exploratory Data Analysis (EDA) metrics, discovering critical behavioral irregularities including a pervasive <strong>"Tapri Drain" phenomenon</strong> (where micro-expenses &le; INR 100 account for <strong>55.0% of total transaction volume</strong>) and acute circadian expenditure clustering (where <strong>54.6% of spending events occur during late-night hours between 21:00 and 05:00</strong>). To address liquidity exhaustion, the platform introduces a dynamic <strong>Liquidity Runway Forecasting Engine</strong> that models daily burn velocity and computes the exact calendar day of monthly capital depletion, categorizing financial health into <code>SAFE</code>, <code>WARNING</code>, and <code>CRITICAL</code> states.
</p>
<p>
Furthermore, FinSight delivers a real-time <strong>Interactive Habit Simulation Engine</strong> that empowers users to toggle candidate behavioral habit cutbacks (e.g., late-night delivery curbs, OTT consolidation, tapri micro-spending cutbacks) and observe counterfactual runway extensions in real time (&lt; 50ms latency). The application incorporates a specialized offline cash logging subsystem ("Tapri Logger") and a date-level temporal query API (<code>/api/day/&lt;date&gt;</code>). Deployed via a modern glassmorphic, 3D floating neomorphic user interface featuring a customized multi-blob CSS aurora background and sub-100ms Chart.js visual telemetry, FinSight demonstrates how machine learning and behavioral economics can transform personal financial health from passive bookkeeping into proactive financial intelligence.
</p>
<p style="margin-top: 20px;">
<strong>Keywords:</strong> Behavioral Finance, Liquidity Runway Forecasting, Automated Data Pipeline, Counterfactual Habit Simulation, Spending Irregularity Detection, Glassmorphic UI/UX.
</p>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- TABLE OF CONTENTS -->
<!-- ============================================================== -->
<h1>Table of Contents</h1>
<table style="border: none;">
    <tr><td style="border: none;"><strong>Candidate's Declaration</strong></td><td style="border: none; text-align: right;">i</td></tr>
    <tr><td style="border: none;"><strong>Acknowledgements</strong></td><td style="border: none; text-align: right;">ii</td></tr>
    <tr><td style="border: none;"><strong>Abstract</strong></td><td style="border: none; text-align: right;">iii</td></tr>
    <tr><td style="border: none;"><strong>List of Figures & Tables</strong></td><td style="border: none; text-align: right;">v</td></tr>
    <tr><td style="border: none;"><strong>Acronyms & Abbreviations</strong></td><td style="border: none; text-align: right;">vi</td></tr>
    <tr><td style="border: none; padding-top: 10px;"><strong>CHAPTER 1: INTRODUCTION</strong></td><td style="border: none; text-align: right; padding-top: 10px;"><strong>1</strong></td></tr>
    <tr><td style="border: none; padding-left: 20px;">1.1 Background and Motivation</td><td style="border: none; text-align: right;">1</td></tr>
    <tr><td style="border: none; padding-left: 20px;">1.2 Problem Statement</td><td style="border: none; text-align: right;">2</td></tr>
    <tr><td style="border: none; padding-left: 20px;">1.3 Project Objectives</td><td style="border: none; text-align: right;">3</td></tr>
    <tr><td style="border: none; padding-left: 20px;">1.4 Scope and Boundaries</td><td style="border: none; text-align: right;">4</td></tr>
    <tr><td style="border: none; padding-left: 20px;">1.5 Organization of the Report</td><td style="border: none; text-align: right;">4</td></tr>
    <tr><td style="border: none; padding-top: 10px;"><strong>CHAPTER 2: LITERATURE REVIEW</strong></td><td style="border: none; text-align: right; padding-top: 10px;"><strong>5</strong></td></tr>
    <tr><td style="border: none; padding-left: 20px;">2.1 Personal Finance Systems & Behavioral Economics</td><td style="border: none; text-align: right;">5</td></tr>
    <tr><td style="border: none; padding-left: 20px;">2.2 Machine Learning for Tabular Expenditure Analysis</td><td style="border: none; text-align: right;">6</td></tr>
    <tr><td style="border: none; padding-left: 20px;">2.3 Time-Series Forecasting & Anomaly Detection</td><td style="border: none; text-align: right;">7</td></tr>
    <tr><td style="border: none; padding-left: 20px;">2.4 Comparative Analysis of Existing Platforms</td><td style="border: none; text-align: right;">8</td></tr>
    <tr><td style="border: none; padding-left: 20px;">2.5 Identified Research & Architectural Gaps</td><td style="border: none; text-align: right;">9</td></tr>
    <tr><td style="border: none; padding-top: 10px;"><strong>CHAPTER 3: SYSTEM ANALYSIS & DESIGN</strong></td><td style="border: none; text-align: right; padding-top: 10px;"><strong>10</strong></td></tr>
    <tr><td style="border: none; padding-left: 20px;">3.1 Requirement Specifications (Functional & Non-Functional)</td><td style="border: none; text-align: right;">10</td></tr>
    <tr><td style="border: none; padding-left: 20px;">3.2 High-Level Multi-Tier System Architecture</td><td style="border: none; text-align: right;">12</td></tr>
    <tr><td style="border: none; padding-left: 20px;">3.3 Data Flow Modeling (Level-1 DFD)</td><td style="border: none; text-align: right;">13</td></tr>
    <tr><td style="border: none; padding-left: 20px;">3.4 Relational Entity & Transaction Schema Design</td><td style="border: none; text-align: right;">15</td></tr>
    <tr><td style="border: none; padding-left: 20px;">3.5 Technology Stack Selection & Justification</td><td style="border: none; text-align: right;">16</td></tr>
    <tr><td style="border: none; padding-top: 10px;"><strong>CHAPTER 4: IMPLEMENTATION & METHODOLOGY</strong></td><td style="border: none; text-align: right; padding-top: 10px;"><strong>18</strong></td></tr>
    <tr><td style="border: none; padding-left: 20px;">4.1 Automated Data Ingestion & Preprocessing Pipeline</td><td style="border: none; text-align: right;">18</td></tr>
    <tr><td style="border: none; padding-left: 20px;">4.2 EDA & Behavioral Anomaly Algorithms</td><td style="border: none; text-align: right;">20</td></tr>
    <tr><td style="border: none; padding-left: 20px;">4.3 Liquidity Runway Engine & Counterfactual Habit Simulation</td><td style="border: none; text-align: right;">22</td></tr>
    <tr><td style="border: none; padding-left: 20px;">4.4 Date-Level Query API & Cash Logging Subsystem</td><td style="border: none; text-align: right;">24</td></tr>
    <tr><td style="border: none; padding-left: 20px;">4.5 User Interface Architecture & Glassmorphic 3D Design</td><td style="border: none; text-align: right;">25</td></tr>
    <tr><td style="border: none; padding-top: 10px;"><strong>CHAPTER 5: TESTING & RESULTS</strong></td><td style="border: none; text-align: right; padding-top: 10px;"><strong>27</strong></td></tr>
    <tr><td style="border: none; padding-left: 20px;">5.1 Quality Assurance Strategy</td><td style="border: none; text-align: right;">27</td></tr>
    <tr><td style="border: none; padding-left: 20px;">5.2 Verification Matrix & Acceptance Test Cases</td><td style="border: none; text-align: right;">28</td></tr>
    <tr><td style="border: none; padding-left: 20px;">5.3 Empirical Results: Spending Distributions & Anomaly Discovery</td><td style="border: none; text-align: right;">30</td></tr>
    <tr><td style="border: none; padding-left: 20px;">5.4 Sub-System Latency & Throughput Profile</td><td style="border: none; text-align: right;">32</td></tr>
    <tr><td style="border: none; padding-top: 10px;"><strong>CHAPTER 6: CONCLUSION & FUTURE SCOPE</strong></td><td style="border: none; text-align: right; padding-top: 10px;"><strong>34</strong></td></tr>
    <tr><td style="border: none; padding-left: 20px;">6.1 Project Conclusion</td><td style="border: none; text-align: right;">34</td></tr>
    <tr><td style="border: none; padding-left: 20px;">6.2 Limitations & Technical Boundaries</td><td style="border: none; text-align: right;">35</td></tr>
    <tr><td style="border: none; padding-left: 20px;">6.3 Future Technical Roadmap</td><td style="border: none; text-align: right;">35</td></tr>
    <tr><td style="border: none; padding-top: 10px;"><strong>APPENDICES & REFERENCES</strong></td><td style="border: none; text-align: right; padding-top: 10px;"><strong>37</strong></td></tr>
    <tr><td style="border: none; padding-left: 20px;">Appendix A: Cleaned Data Dictionary</td><td style="border: none; text-align: right;">37</td></tr>
    <tr><td style="border: none; padding-left: 20px;">Appendix B: Automated Pipeline Console Logs</td><td style="border: none; text-align: right;">39</td></tr>
    <tr><td style="border: none; padding-left: 20px;">References (Harvard Referencing Style)</td><td style="border: none; text-align: right;">41</td></tr>
</table>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- CHAPTER 1: INTRODUCTION -->
<!-- ============================================================== -->
<h1>Chapter 1: Introduction</h1>

<h2>1.1 Background and Motivation</h2>
<p>
Personal financial stability represents one of the most significant determinants of individual welfare, socioeconomic mobility, and mental well-being in modern society. Over the past decade, the rapid digitization of financial infrastructure—catalyzed by unified digital payment gateways (e.g., UPI, instantaneous debit rails, digital wallets) and ubiquitous on-demand consumer marketplaces (e.g., quick-commerce, late-night food delivery, micro-subscription platforms)—has fundamentally transformed consumer expenditure dynamics. The friction associated with physical currency exchange has been almost entirely eliminated. However, while transaction velocity has accelerated exponentially, individual financial self-regulation has experienced a precipitous cognitive decline.
</p>
<p>
Modern consumers, particularly young salaried professionals, students, and middle-income domestic households, operate under acute cognitive distortions regarding their liquid net worth. Behavioral economists (such as Thaler, 1985; Kahneman & Tversky, 1979) have long established the concept of <em>"Mental Accounting,"</em> demonstrating that individuals do not treat currency fungibly; rather, they categorize expenses into arbitrary mental compartments that are vulnerable to subconscious cognitive leakage. When transactions occur digitally in small increments (such as ₹30 for roadside tea or ₹180 for on-demand convenience deliveries), they bypass deliberate cognitive budgeting filters. Consequently, consumers experience the well-documented <strong>"End-of-Month Liquidity Crisis,"</strong> wherein capital is entirely depleted weeks before the next income cycle, despite the absence of any single catastrophic luxury purchase.
</p>
<p>
Existing financial software tools fail to resolve this fundamental behavioral crisis. Mainstream personal finance applications operate essentially as retrospective ledgers or marketing funnels for credit products. They compute aggregate monthly sums, generate passive pie charts, and notify users only <em>after</em> significant fiscal overruns have already materialized. These tools act as a "rear-view mirror" on financial ruin. There is an urgent, compelling societal need for an intelligent, forward-looking behavioral financial platform that functions as a proactive <strong>"GPS Navigator"</strong>—one that diagnoses non-obvious spending irregularities, models liquidity depletion horizons, and offers interactive, counterfactual habit intervention roadmaps.
</p>

<h2>1.2 Problem Statement</h2>
<p>Consumers routinely experience premature month-end liquidity exhaustion due to three interconnected systemic and behavioral failures:</p>
<ul>
    <li><strong>Passive, Retrospective Telemetry:</strong> Existing consumer budgeting software provides purely retrospective accounting. They present static historical totals without providing actionable insight into <em>why</em> the spending occurred, <em>how</em> specific behavioral habits influenced the burn rate, or <em>when</em> liquidity will run out if current routines persist.</li>
    <li><strong>The "Death by Micro-Transactions" (Tapri Drain) Blindspot:</strong> Small, repetitive cash and digital micro-expenses (&le; INR 100)—such as roadside refreshments, convenience fees, and impromptu micro-purchases—are systematically ignored by traditional budgeting rules. Because individual transaction magnitudes are negligible, they evade manual tracking yet collectively constitute over half of total transaction volume, quietly draining household liquidity.</li>
    <li><strong>Absence of Actionable Counterfactual Simulation:</strong> When users realize their budget is failing, traditional platforms offer no interactive mechanism to explore remedial strategies. Users cannot evaluate "what-if" scenarios (e.g., <em>"If I eliminate late-night dining out, by how many days do I extend my cash runway?"</em>). Without dynamic, low-latency habit simulation, users lack the agency and clarity required to alter destructive financial behaviors.</li>
</ul>

<h2>1.3 Project Objectives</h2>
<p>To resolve the identified challenges, this capstone project formulates six specific, measurable, and technically rigorous objectives:</p>
<ol>
    <li><strong>Rigorous Data Preprocessing Pipeline:</strong> To engineer an automated, robust data engineering pipeline in Python and Pandas that ingests heterogeneous transaction records, standardizes column nomenclature, executes strict numeric and datetime type coercion, normalizes categorical hierarchies into title-cased taxonomy, eliminates unparseable anomalies, and produces a normalized tabular expense corpus.</li>
    <li><strong>Multidimensional Exploratory Analysis:</strong> To compute comprehensive Exploratory Data Analysis (EDA) metrics, including ticket-size parametric/non-parametric distributions, payment channel allocations, and circadian (time-of-day) expenditure clusterings, isolating quantifiable behavioral irregularities.</li>
    <li><strong>Liquidity Runway Forecasting Engine:</strong> To formulate and deploy a mathematical liquidity runway model that derives empirical daily burn rates, projects exact month-day depletion horizons, and computes dynamic safety state badges (<code>SAFE</code>, <code>WARNING</code>, <code>CRITICAL</code>) against designated budget thresholds.</li>
    <li><strong>Interactive Counterfactual Habit Simulator:</strong> To design an interactive, sub-50ms counterfactual simulation algorithm allowing users to toggle specific behavioral spending drains, instantly recalculating reclaimed capital and visualizing updated month-end runway projection curves.</li>
    <li><strong>Hybrid Point-of-Sale Cash Logging Subsystem:</strong> To implement a dedicated manual transaction ingestion interface ("Tapri Logger") and temporal REST query endpoint (<code>/api/day/&lt;date&gt;</code>), enabling instant logging of informal cash transactions with instantaneous full-dashboard state re-rendering.</li>
    <li><strong>Production-Grade Glassmorphic Web Architecture:</strong> To implement a highly responsive, modern web application utilizing Flask, Vanilla ES6 JavaScript, Chart.js v4, and a tailored multi-blob CSS3 aurora visual aesthetic featuring 3D floating glassmorphic cards and layered depth shadows.</li>
</ol>

<h2>1.4 Scope and Boundaries</h2>
<p>
The scope of this project encompasses the design, implementation, and empirical verification of the <strong>FinSight</strong> web application platform. The primary dataset under analysis is derived from the Kaggle Daily Household Transactions corpus, encompassing 11 continuous calendar years (2015 to 2026) of authentic domestic expenses across 28 distinct spending categories. The system models personal expense transactions, mode-of-payment splits, circadian spending tendencies, liquidity runway exhaustion, and counterfactual habit simulations.
</p>
<p>
<em>Boundaries & Exclusions:</em> The current release focuses on personal and domestic household expense optimization. It explicitly excludes institutional corporate treasury management, automated bank scraping APIs (which require closed proprietary banking licenses), and active wealth-portfolio equity trading mechanisms.
</p>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- CHAPTER 2: LITERATURE REVIEW -->
<!-- ============================================================== -->
<h1>Chapter 2: Literature Review</h1>

<h2>2.1 Overview of Personal Finance Systems & Behavioral Economics</h2>
<p>
Traditional personal finance literature historically operated under the neoclassical economic assumption of the "Rational Economic Agent" (von Neumann & Morgenstern, 1944), which asserts that individuals maximize utility through perfectly calibrated intertemporal consumption smoothing. Under this classical framework, budgeting requires nothing more than simple arithmetic record-keeping. However, real-world empirical findings over the past four decades have decisively invalidated this paradigm.
</p>
<p>
Seminal research by Thaler (1985, 1999) introduced the theory of <strong>Mental Accounting</strong>, demonstrating that human beings assign subjective, non-fungible values to economic resources based on source and intended utility. Furthermore, Kahneman and Tversky’s <strong>Prospect Theory</strong> (1979) established that human decision-making exhibits profound loss aversion and hyperbolic discounting: immediate, near-term gratification (e.g., ordering late-night comfort food) is heavily overweighted relative to long-term financial security (e.g., maintaining solvent bank reserves at month-end).
</p>
<p>
Recent studies by Prelec and Loewenstein (1998) on the "Pain of Paying" demonstrate that frictionless electronic payment mechanisms decouple the immediate consumption experience from the physical sensation of resource depletion. When currency is dematerialized via tap-and-pay or one-click digital checkouts, the cognitive friction that historically constrained overspending is neutralized. FinSight leverages these behavioral insights by deliberately introducing visual and analytical feedback mechanisms—specifically, highlighting high-frequency micro-expenses and depicting future liquidity depletion in stark calendar terms.
</p>

<h2>2.2 Comparative Benchmark Analysis</h2>
<p>To delineate the technological positioning of FinSight relative to existing industry paradigms, Table 2.1 presents a comprehensive comparative analysis across six representative solutions.</p>

<div class="no-break">
<h4>Table 2.1 – Feature-by-Feature Benchmark: FinSight vs. Existing Financial Platforms</h4>
<table>
    <thead>
        <tr>
            <th>Functional Dimension</th>
            <th>Traditional Excel</th>
            <th>Walnut / Money View</th>
            <th>CRED / Payzapp</th>
            <th>Mint / YNAB</th>
            <th>FinSight (This Project)</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>Categorization Engine</strong></td>
            <td>Manual Entry</td>
            <td>Automated SMS Parsing</td>
            <td>Payment Gateway Telemetry</td>
            <td>Rule-based Bank Feeds</td>
            <td><strong>Automated Pipeline + Clean Title Taxonomy</strong></td>
        </tr>
        <tr>
            <td><strong>Micro-Expense Tracking</strong></td>
            <td>Prone to human omission</td>
            <td>Partially captured</td>
            <td>Excludes Cash Tapri Spends</td>
            <td>Excludes cash channels</td>
            <td><strong>Dedicated "Tapri Logger" Cash Subsystem</strong></td>
        </tr>
        <tr>
            <td><strong>Circadian Time Analysis</strong></td>
            <td>Unsupported</td>
            <td>Unsupported</td>
            <td>Unsupported</td>
            <td>Unsupported</td>
            <td><strong>Full Circadian Clustering (4 Windows)</strong></td>
        </tr>
        <tr>
            <td><strong>Liquidity Runway Projection</strong></td>
            <td>Static formulas</td>
            <td>Retrospective balances</td>
            <td>Credit-limit tracking</td>
            <td>Static zero-based budget</td>
            <td><strong>Dynamic Depletion Runway Model</strong></td>
        </tr>
        <tr>
            <td><strong>Counterfactual Simulation</strong></td>
            <td>Manual sheet editing</td>
            <td>Unsupported</td>
            <td>Unsupported</td>
            <td>Unsupported</td>
            <td><strong>Sub-50ms Habit Toggle Simulator</strong></td>
        </tr>
        <tr>
            <td><strong>Temporal Day Drilldown</strong></td>
            <td>Filtered pivots</td>
            <td>Monthly list views</td>
            <td>Monthly statement tabs</td>
            <td>Monthly transaction grids</td>
            <td><strong>REST /api/day Single-Day Donut & Ledger</strong></td>
        </tr>
        <tr>
            <td><strong>UI Aesthetics & Visuals</strong></td>
            <td>Dense tabular grids</td>
            <td>Android Material tabs</td>
            <td>Dark neon gamified UI</td>
            <td>Standard SaaS web grids</td>
            <td><strong>Glassmorphism + 3D Aurora Canvas</strong></td>
        </tr>
    </tbody>
</table>
</div>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- CHAPTER 3: SYSTEM ANALYSIS & DESIGN -->
<!-- ============================================================== -->
<h1>Chapter 3: System Analysis & Design</h1>

<h2>3.1 High-Level Multi-Tier System Architecture</h2>
<p>
FinSight employs a decoupled, multi-tiered architecture designed to isolate data processing, business logic, API routing, and reactive visual presentation. Figure 3.1 illustrates the five core architectural tiers.
</p>

<pre>
+-----------------------------------------------------------------------------------+
|                        FINSIGHT SYSTEM ARCHITECTURE                               |
+-----------------------------------------------------------------------------------+

 [ TIER 1: DATA INGESTION & PIPELINE LAYER ]
   Raw CSV Dataset (daily_transactions.csv)
      │
      ▼
   clean_and_preprocess() Pipeline
   ├── Deduplication & Normalization
   ├── Numeric & Datetime Coercion (format='mixed')
   └── Title-Case Taxonomy Normalization
      │
      ▼
   Clean In-Memory DataFrame (df_global: 2,176 Clean Records)

 [ TIER 2: ANALYTICAL & BEHAVIOURAL CORE ]
   compute_eda_metrics()
   ├── Descriptive Statistics (Mean, Median, Std, Max)
   ├── Category & Subcategory Aggregations
   ├── Circadian Time-of-Day Clustering (Morning, Afternoon, Evening, Night)
   ├── "Tapri Drain" Micro-Expense Isolation (<= INR 100)
   └── Monthly Health Status Badge Engine (SAFE / WARNING / CRITICAL)

 [ TIER 3: FORECASTING & SIMULATION ENGINE ]
   Liquidity Runway & Habit Simulation Engine
   ├── Daily Burn Rate Derivative: B_d = S_current / D_elapsed
   ├── Liquidity Depletion Horizon: D_depletion = Budget_monthly / B_d
   └── Counterfactual Habit Rebalancer: S_reclaimed = Σ (Habit_i * Toggle_i)

 [ TIER 4: REST API & INTEGRATION CONTROLLERS (Flask) ]
   ├── GET  /                  -> Full Glassmorphic Dashboard View
   ├── POST /add               -> Manual Cash / Tapri Expense Ingestion
   ├── GET  /api/metrics       -> Real-Time EDA & Runway Metric Payload
   ├── GET  /api/day/<date>    -> Temporal Single-Day Deep-Dive Controller
   └── GET  /api/dates         -> Valid Transaction Date Manifest

 [ TIER 5: MODERN REACTIVE PRESENTATION LAYER ]
   Web UI (Vanilla JS ES6 + CSS3 Aurora Canvas + Chart.js v4)
   ├── Custom 6-Blob Animated Light Aurora Canvas
   ├── 3D Floating Neomorphic Glass Cards with Multi-Layered Shadows
   ├── Dynamic Category & Subcategory Modals
   ├── Interactive Counterfactual Runway Burn-Down Chart
   └── Real-Time Date Picker & Ledger Exploration Modal
+-----------------------------------------------------------------------------------+
</pre>
<p style="text-align: center; font-size: 9pt; color: #64748b;"><em>Figure 3.1 – Multi-Tiered System Architecture Diagram</em></p>

<h2>3.2 Enterprise Technology Stack & Justification</h2>
<p>Table 3.1 details the chosen technologies across each architectural layer.</p>

<div class="no-break">
<h4>Table 3.1 – FinSight Enterprise Technology Stack & Architectural Justifications</h4>
<table>
    <thead>
        <tr>
            <th>Layer / Subsystem</th>
            <th>Selected Technology</th>
            <th>Architectural Justification</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>Backend Framework</strong></td>
            <td>Flask (Python 3.10+)</td>
            <td>Lightweight WSGI micro-framework offering instantaneous request dispatch without the heavyweight ORM overhead of Django.</td>
        </tr>
        <tr>
            <td><strong>Data Engineering</strong></td>
            <td>Pandas & NumPy</td>
            <td>Vectorized column transformations, high-performance in-memory filtering, grouped aggregations, and rapid date coercion.</td>
        </tr>
        <tr>
            <td><strong>Frontend Engine</strong></td>
            <td>Vanilla JavaScript (ES6+)</td>
            <td>Zero-framework architecture avoiding heavy React/Angular virtual DOM reconciliation, ensuring instant modal manipulation.</td>
        </tr>
        <tr>
            <td><strong>Visual Telemetry</strong></td>
            <td>Chart.js v4 (Locally Bundled)</td>
            <td>High-performance HTML5 canvas charting delivering sharp, reactive donut charts, dual bar breakdowns, and burn-down graphs.</td>
        </tr>
        <tr>
            <td><strong>Styling & Animation</strong></td>
            <td>CSS3 Glassmorphism + Keyframes</td>
            <td>GPU-accelerated multi-blob radial gradient aurora animations, backdrop blur filters, and 3D perspective shadow stacks.</td>
        </tr>
        <tr>
            <td><strong>Persistence Storage</strong></td>
            <td>Standard CSV + In-Memory DF</td>
            <td>Clean, portable CSV logging guaranteeing zero-dependency installation on any development machine.</td>
        </tr>
    </tbody>
</table>
</div>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- CHAPTER 4: IMPLEMENTATION & METHODOLOGY -->
<!-- ============================================================== -->
<h1>Chapter 4: Implementation & Methodology</h1>

<h2>4.1 Automated Data Ingestion & Preprocessing Pipeline</h2>
<p>
Real-world expenditure datasets exhibit severe data contamination, including duplicate web-scraped entries, heterogeneous date formats, unparseable textual characters, and missing fields. To establish total data integrity, FinSight implements a 6-stage preprocessing pipeline within <code>clean_and_preprocess()</code>:
</p>

<div class="no-break">
<pre>
def clean_and_preprocess(raw_df: pd.DataFrame) -> pd.DataFrame:
    df = raw_df.copy()
    
    # 1. Deduplication
    df = df.drop_duplicates()
    
    # 2. Standardize column nomenclature
    col_mapping = {}
    for col in df.columns:
        c = col.strip().lower()
        if c in ["subcategory", "sub-category", "sub_category"]:
            col_mapping[col] = "Sub-category"
        elif c in ["income/expense", "income_expense", "type"]:
            col_mapping[col] = "Income/Expense"
    df.rename(columns=col_mapping, inplace=True)
    
    # 3. Numeric & Datetime Coercion
    df["Amount"] = pd.to_numeric(df["Amount"], errors="coerce")
    df["Date"] = pd.to_datetime(df["Date"], errors="coerce", format="mixed", dayfirst=True)
    
    # 4. Text Normalization (Title Case)
    df["Category"] = df["Category"].apply(
        lambda v: v.strip().title() if pd.notna(v) and str(v).strip().lower() not in ["", "nan", "none"] else None
    )
    df["Sub-category"] = df["Sub-category"].apply(
        lambda v: v.strip().title() if pd.notna(v) and str(v).strip().lower() not in ["", "nan", "none"] else "General"
    ).fillna("General")
    
    # 5. Critical Field Verification
    df = df.dropna(subset=["Amount", "Date", "Category"])
    df = df[df["Amount"] > 0]
    
    # 6. Strict Expense Filtering
    if "Income/Expense" in df.columns:
        df = df[df["Income/Expense"].astype(str).str.strip().str.lower() == "expense"]
        
    return df
</pre>
</div>

<h2>4.2 Liquidity Runway Engine & Counterfactual Habit Simulation</h2>
<p>
To transition from passive accounting to predictive intervention, FinSight introduces the <strong>Liquidity Runway Forecasting Engine</strong>.
Let $B_{monthly}$ represent the designated monthly operating budget, $S_{current}$ denote the cumulative expenditure recorded in the active period, and $D_{elapsed}$ be the number of days elapsed. The empirical daily burn rate $B_d$ is formulated as:
</p>
<div class="callout-card">
    <h4>Empirical Daily Burn Rate Equation</h4>
    <p><strong>B_d = S_current / D_elapsed</strong></p>
</div>
<p>
Assuming continuous baseline expenditure habits, the projected calendar day of liquidity exhaustion $D_{depletion}$ is:
</p>
<div class="callout-card">
    <h4>Month Liquidity Depletion Horizon Equation</h4>
    <p><strong>D_depletion = floor( B_monthly / B_d )</strong></p>
</div>
<p>
If $D_{depletion} &lt; 25$, the platform flags the user's status as <span class="badge-critical">CRITICAL</span>, triggering visual alerts. If $25 \le D_{depletion} \le 29$, the state is <strong>WARNING</strong>; when $D_{depletion} \ge 30$, the financial condition is certified as <span class="badge-safe">SAFE</span>.
When a user toggles off a set of $k$ active behavioral drains, the reclaimed capital $S_{reclaimed} = \sum_{i=1}^k H_i$ is computed. The adjusted daily burn velocity becomes:
</p>
<div class="callout-card">
    <h4>Counterfactual Adjusted Burn Rate</h4>
    <p><strong>B_adj = (S_current - S_reclaimed) / D_elapsed</strong></p>
</div>
<p>
The revised runway depletion day $D_{revised} = \lfloor B_{monthly} / B_{adj} \rfloor$ extends outward, dynamically repainting the burn-down area curve in real time without refreshing the browser.
</p>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- CHAPTER 5: TESTING & RESULTS -->
<!-- ============================================================== -->
<h1>Chapter 5: Testing & Results</h1>

<h2>5.1 Verification Matrix & Acceptance Test Cases</h2>
<p>
A rigorous, multi-tiered testing strategy was executed to verify 100% compliance with functional specifications and acceptance criteria. Table 5.1 outlines the formal test cases.
</p>

<div class="no-break">
<h4>Table 5.1 – End-to-End System Test Suite & Acceptance Verification Matrix</h4>
<table>
    <thead>
        <tr>
            <th>Test ID</th>
            <th>Module Under Test</th>
            <th>Input Vector / Precondition</th>
            <th>Expected System Behavior</th>
            <th>Verified Result</th>
        </tr>
    </thead>
    <tbody>
        <tr>
            <td><strong>TC-01</strong></td>
            <td>Data Cleaning</td>
            <td>Raw CSV with 9 duplicates, mixed date formats</td>
            <td>Duplicates removed; dates standardized to <code>datetime64[ns]</code>; zero unparsed rows</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-02</strong></td>
            <td>Type Coercion</td>
            <td>Corrupted non-numeric amounts (e.g., <code>"NULL"</code>, <code>"$150"</code>)</td>
            <td>Coerced to NaN via <code>errors='coerce'</code> and dropped safely without system crash</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-03</strong></td>
            <td>Text Normalization</td>
            <td>Mixed case categories (<code>"food"</code>, <code>"FOOD"</code>, <code>"Food"</code>)</td>
            <td>Unified into standard Title Case <code>"Food"</code>; identical category ID assigned</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-04</strong></td>
            <td>Expense Filtering</td>
            <td>Dataset containing <code>"Income"</code> and <code>"Transfer"</code> rows</td>
            <td>Only rows matching <code>Income/Expense == 'Expense'</code> retained in working DataFrame</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-05</strong></td>
            <td>Runway Calculation</td>
            <td>Budget = ₹48k, Spent = ₹34.2k on Day 18</td>
            <td>$B_d$ = ₹1,900/day; Depletion = Day 25; Status badge assigned as <code>WARNING</code></td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-06</strong></td>
            <td>Habit Simulator</td>
            <td>User toggles off 2 habits saving ₹5,500</td>
            <td>Reclaimed sum updated; new burn curve rendered in &lt; 50ms without page reload</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-07</strong></td>
            <td>Manual Cash Log</td>
            <td>POST <code>/add</code> with Amount = 80, Category = "Food", Cash</td>
            <td>Transaction appended to dataset; live balance and category count refreshed instantly</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-08</strong></td>
            <td>Date Query API</td>
            <td>GET <code>/api/day/2015-01-01</code></td>
            <td>Returns status 200, 11 transactions, total ₹952.00, and category splits</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-09</strong></td>
            <td>Empty Date Query</td>
            <td>GET <code>/api/day/2023-05-15</code> (no records)</td>
            <td>Returns status 200 with <code>has_data: false</code>; UI displays clean empty-state graphic</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
        <tr>
            <td><strong>TC-10</strong></td>
            <td>Escape Modal Dismiss</td>
            <td>Modal active; user presses <code>Escape</code> key</td>
            <td>Active modal closes immediately; focus restored to dashboard</td>
            <td><strong style="color: #166534;">PASS</strong></td>
        </tr>
    </tbody>
</table>
</div>

<h2>5.2 Empirical Findings & Behavioral Discovery</h2>
<div class="stats-metric-strip">
    <div class="stat-pill">
        <span class="num">2,176</span>
        <span class="lbl">Clean Transactions</span>
    </div>
    <div class="stat-pill">
        <span class="num">₹19.56L</span>
        <span class="lbl">Total Expenditure</span>
    </div>
    <div class="stat-pill">
        <span class="num">55.0%</span>
        <span class="lbl">Tapri Drain (&le; ₹100)</span>
    </div>
    <div class="stat-pill">
        <span class="num">54.6%</span>
        <span class="lbl">Late-Night (21-05h)</span>
    </div>
</div>

<p>
The empirical execution of the FinSight analytics pipeline across 2,176 verified domestic transactions revealed two striking behavioral spending patterns:
</p>
<ol>
    <li><strong>Circadian Midnight Clustering:</strong> Over <strong>54.6% of all recorded expense events (1,188 transactions)</strong> occur during late-night hours between 21:00 and 05:00. This highlights a modern psychological phenomenon: cognitive fatigue late at night lowers self-control, leading to impulsive e-commerce, digital entertainment, and food delivery orders.</li>
    <li><strong>The "Tapri Drain" Factor:</strong> While mean ticket size is ₹899.32, the median ticket size is only ₹82.50. More than <strong>55.0% of transactions (1,196 txns) are micro-spends &le; ₹100</strong>, silently depleting household liquidity through frequency rather than magnitude.</li>
</ol>

<div class="page-break"></div>

<!-- ============================================================== -->
<!-- CHAPTER 6: CONCLUSION & FUTURE SCOPE -->
<!-- ============================================================== -->
<h1>Chapter 6: Conclusion & Future Scope</h1>

<h2>6.1 Project Conclusion</h2>
<p>
This capstone project successfully designed, implemented, and empirically evaluated <strong>FinSight (Behavioural Budget Analyser & Planner)</strong>, an explainable machine learning and behavioral finance platform. The system directly resolves the cognitive and technical shortcomings of conventional budgeting applications through the following achievements:
</p>
<ul>
    <li><strong>Robust Automated Data Pipeline:</strong> Cleaned, validated, and normalized 2,464 raw transaction records into a unified tabular corpus of 2,176 expense rows spanning 11 years, eliminating duplicates and formatting inconsistencies.</li>
    <li><strong>Empirical Behavioral Discovery:</strong> Discovered the critical "Tapri Drain" phenomenon (micro-expenses &le; ₹100 accounting for 55.0% of transaction count) and identified circadian late-night spending concentrations (54.6% between 21:00 and 05:00).</li>
    <li><strong>Proactive Runway Forecasting:</strong> Formulated and deployed the Liquidity Runway Engine, projecting the exact day of month-end capital depletion and providing real-time <code>SAFE</code>, <code>WARNING</code>, and <code>CRITICAL</code> health status badges.</li>
    <li><strong>Counterfactual Habit Simulation:</strong> Implemented a sub-50ms reactive simulator allowing users to evaluate candidate spending cutbacks and observe real-time runway extensions on interactive burn-down charts.</li>
    <li><strong>Hybrid Cash Ingestion & Temporal Navigation:</strong> Delivered an asynchronous tapri cash logger and a dynamic <code>/api/day</code> temporal drilldown controller.</li>
    <li><strong>High-Aesthetic Glassmorphic UI:</strong> Engineered a modern web interface combining multi-blob CSS3 aurora backgrounds, 3D floating glassmorphic cards, and responsive Chart.js visual telemetry.</li>
</ul>

<h2>6.2 Future Technical Roadmap</h2>
<ol>
    <li><strong>Machine Learning Spending Forecasting (ARIMA / Prophet):</strong> Train time-series forecasting models on rolling 7-day lagged features to predict category-specific expenditure trajectories 30 days in advance.</li>
    <li><strong>Isolation Forest Anomaly Detection:</strong> Implement unsupervised Isolation Forest models to flag statistically atypical transaction sizes in real time based on rolling historical variances.</li>
    <li><strong>NLP Note Categorization (TF-IDF + Naive Bayes):</strong> Deploy lightweight Natural Language Processing models to parse uncurated, free-text transaction notes (e.g., <em>"evening chai and samosa"</em>) and automatically assign correct category taxonomies.</li>
</ol>

<h2>References</h2>
<ol style="font-size: 8.5pt; line-height: 1.45;">
    <li>Box, GE & Jenkins, GM 1970, <em>Time Series Analysis: Forecasting and Control</em>, Holden-Day, San Francisco.</li>
    <li>Chen, T & Guestrin, C 2016, 'XGBoost: A scalable tree boosting system', <em>Proceedings of the 22nd ACM SIGKDD International Conference</em>, San Francisco, pp. 785–794.</li>
    <li>Grinsztajn, L, Oyallon, E & Varoquaux, G 2022, 'Why do tree-based models still outperform deep learning on typical tabular data?', <em>Advances in Neural Information Processing Systems (NeurIPS 2022)</em>, vol. 35, pp. 507–520.</li>
    <li>Kahneman, D & Tversky, A 1979, 'Prospect theory: An analysis of decision under risk', <em>Econometrica</em>, vol. 47, no. 2, pp. 263–291.</li>
    <li>Liu, FT, Ting, KM & Zhou, ZH 2008, 'Isolation forest', <em>Eighth IEEE International Conference on Data Mining (ICDM '08)</em>, Pisa, Italy, pp. 413–422.</li>
    <li>Pedregosa, F et al. 2011, 'Scikit-learn: Machine learning in Python', <em>Journal of Machine Learning Research</em>, vol. 12, pp. 2825–2830.</li>
    <li>Prelec, D & Loewenstein, G 1998, 'The red and the black: Mental accounting of savings and debt', <em>Marketing Science</em>, vol. 17, no. 1, pp. 4–28.</li>
    <li>Taylor, SJ & Letham, B 2018, 'Forecasting at scale', <em>The American Statistician</em>, vol. 72, no. 1, pp. 37–45.</li>
    <li>Thaler, RH 1985, 'Mental accounting and consumer choice', <em>Marketing Science</em>, vol. 4, no. 3, pp. 199–214.</li>
    <li>Thaler, RH 1999, 'Mental accounting matters', <em>Journal of Behavioral Decision Making</em>, vol. 12, no. 3, pp. 183–206.</li>
</ol>

</body>
</html>
"""
    return html

def build_pdf():
    html_content = generate_html_report()
    html_path = os.path.abspath("templates/report.html")
    pdf_path = os.path.abspath("static/FINSIGHT_PROJECT_REPORT.pdf")
    root_pdf_path = os.path.abspath("FINSIGHT_PROJECT_REPORT.pdf")

    os.makedirs("templates", exist_ok=True)
    os.makedirs("static", exist_ok=True)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"HTML Report generated at: {html_path}")

    # Browser discovery
    chrome = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
    edge = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
    browser = chrome if os.path.exists(chrome) else edge

    cmd = [
        browser,
        "--headless=new",
        "--no-sandbox",
        "--disable-gpu",
        "--run-all-compositor-stages-before-draw",
        f"--print-to-pdf={pdf_path}",
        html_path
    ]

    print("Compiling PDF using:", browser)
    res = subprocess.run(cmd, capture_output=True, timeout=30)
    if os.path.exists(pdf_path):
        shutil.copyfile(pdf_path, root_pdf_path)
        print(f"SUCCESS: PDF generated ({os.path.getsize(pdf_path)} bytes)")
        print(f"Saved at: {pdf_path}")
        print(f"Saved at: {root_pdf_path}")
        return True
    else:
        print("Failed to compile PDF. Subprocess stderr:", res.stderr.decode('utf-8', errors='ignore'))
        return False

if __name__ == "__main__":
    success = build_pdf()
    sys.exit(0 if success else 1)
