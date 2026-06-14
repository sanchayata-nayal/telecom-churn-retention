const {
  Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell,
  Header, Footer, AlignmentType, HeadingLevel, BorderStyle, WidthType,
  ShadingType, VerticalAlign, PageNumber, PageBreak, LevelFormat
} = require('/usr/local/lib/node_modules_global/lib/node_modules/docx');
const fs = require('fs');

// ─── Constants ───────────────────────────────────────────────────────────────
const CONTENT_W = 9360; // US Letter 8.5" - 2x1" margins in DXA
const COLS = { label: 2700, value: 6660, c1: 1200, c2: 3000, c3: 1800, c4: 1800, c5: 1560 };
const BORDER = { style: BorderStyle.SINGLE, size: 1, color: 'CCCCCC' };
const BORDERS = { top: BORDER, bottom: BORDER, left: BORDER, right: BORDER };
const THICK_B = { style: BorderStyle.SINGLE, size: 6, color: '2E4057' };
const NO_BORDER = { style: BorderStyle.NONE, size: 0, color: 'FFFFFF' };
const NO_BORDERS = { top: NO_BORDER, bottom: NO_BORDER, left: NO_BORDER, right: NO_BORDER };

// ─── Helpers ─────────────────────────────────────────────────────────────────
const p = (text, opts = {}) => new Paragraph({
  children: [new TextRun({ text, font: 'Arial', size: opts.size || 22,
    bold: opts.bold || false, italics: opts.italic || false, color: opts.color || '000000' })],
  spacing: { before: opts.before || 60, after: opts.after || 60 },
  alignment: opts.align || AlignmentType.LEFT,
  ...(opts.numbering ? { numbering: opts.numbering } : {})
});

const heading = (text, level, color = '2E4057') => new Paragraph({
  heading: level,
  children: [new TextRun({ text, font: 'Arial', color,
    size: level === HeadingLevel.HEADING_1 ? 32 : level === HeadingLevel.HEADING_2 ? 28 : 24,
    bold: true })],
  spacing: { before: 300, after: 160 },
  border: level === HeadingLevel.HEADING_1
    ? { bottom: { style: BorderStyle.SINGLE, size: 6, color: '2E4057', space: 1 } }
    : {}
});

const spacer = (n = 1) => Array.from({ length: n }, () =>
  new Paragraph({ children: [new TextRun('')], spacing: { before: 0, after: 0 } })
);

const cell = (text, width, opts = {}) => new TableCell({
  borders: BORDERS,
  width: { size: width, type: WidthType.DXA },
  shading: opts.fill ? { fill: opts.fill, type: ShadingType.CLEAR } : undefined,
  verticalAlign: VerticalAlign.CENTER,
  margins: { top: 80, bottom: 80, left: 120, right: 120 },
  children: [new Paragraph({
    children: [new TextRun({ text, font: 'Arial', size: opts.size || 20,
      bold: opts.bold || false, italics: opts.italic || false,
      color: opts.color || '000000' })],
    alignment: opts.align || AlignmentType.LEFT
  })]
});

const headerCell = (text, width) => cell(text, width, { fill: '2E4057', bold: true, color: 'FFFFFF', size: 20 });

const placeholder = (label) => new Table({
  width: { size: CONTENT_W, type: WidthType.DXA },
  columnWidths: [CONTENT_W],
  rows: [new TableRow({ children: [new TableCell({
    borders: { top: { style: BorderStyle.DASHED, size: 4, color: '5B8DB8' },
               bottom: { style: BorderStyle.DASHED, size: 4, color: '5B8DB8' },
               left:  { style: BorderStyle.DASHED, size: 4, color: '5B8DB8' },
               right: { style: BorderStyle.DASHED, size: 4, color: '5B8DB8' } },
    width: { size: CONTENT_W, type: WidthType.DXA },
    shading: { fill: 'EBF3FA', type: ShadingType.CLEAR },
    margins: { top: 400, bottom: 400, left: 200, right: 200 },
    children: [
      new Paragraph({ alignment: AlignmentType.CENTER, children: [
        new TextRun({ text: label, font: 'Arial', size: 22, italics: true, color: '5B8DB8', bold: true })
      ]}),
      new Paragraph({ alignment: AlignmentType.CENTER, children: [
        new TextRun({ text: 'Insert diagram here after creation', font: 'Arial', size: 18, italics: true, color: '888888' })
      ]})
    ]
  })]})
]
});

const bullet = (text) => new Paragraph({
  numbering: { reference: 'bullets', level: 0 },
  children: [new TextRun({ text, font: 'Arial', size: 22 })],
  spacing: { before: 40, after: 40 }
});

const subBullet = (text) => new Paragraph({
  numbering: { reference: 'sub-bullets', level: 0 },
  children: [new TextRun({ text, font: 'Arial', size: 20 })],
  spacing: { before: 30, after: 30 }
});

// ─── Document ─────────────────────────────────────────────────────────────────
const doc = new Document({
  numbering: {
    config: [
      { reference: 'bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '•',
          alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
      { reference: 'sub-bullets', levels: [{ level: 0, format: LevelFormat.BULLET, text: '◦',
          alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 1080, hanging: 360 } } } }] },
      { reference: 'numbers', levels: [{ level: 0, format: LevelFormat.DECIMAL, text: '%1.',
          alignment: AlignmentType.LEFT,
          style: { paragraph: { indent: { left: 720, hanging: 360 } } } }] },
    ]
  },
  styles: {
    default: { document: { run: { font: 'Arial', size: 22 } } },
    paragraphStyles: [
      { id: 'Heading1', name: 'Heading 1', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 32, bold: true, font: 'Arial', color: '2E4057' },
        paragraph: { spacing: { before: 300, after: 160 }, outlineLevel: 0 } },
      { id: 'Heading2', name: 'Heading 2', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 28, bold: true, font: 'Arial', color: '2E4057' },
        paragraph: { spacing: { before: 240, after: 120 }, outlineLevel: 1 } },
      { id: 'Heading3', name: 'Heading 3', basedOn: 'Normal', next: 'Normal', quickFormat: true,
        run: { size: 24, bold: true, font: 'Arial', color: '3A6186' },
        paragraph: { spacing: { before: 180, after: 100 }, outlineLevel: 2 } },
    ]
  },
  sections: [{
    properties: {
      page: {
        size: { width: 12240, height: 15840 },
        margin: { top: 1440, right: 1440, bottom: 1440, left: 1440 }
      }
    },
    headers: {
      default: new Header({ children: [new Paragraph({
        children: [
          new TextRun({ text: 'AIMLCZG546 – Software Engineering for Machine Learning | Assignment I | Group 99',
            font: 'Arial', size: 18, color: '666666' })
        ],
        border: { bottom: { style: BorderStyle.SINGLE, size: 4, color: 'CCCCCC', space: 1 } },
        alignment: AlignmentType.LEFT
      })] })
    },
    footers: {
      default: new Footer({ children: [new Paragraph({
        children: [
          new TextRun({ text: 'Group 99 | Telecom Customer Churn Prediction     Page ', font: 'Arial', size: 18, color: '888888' }),
          new TextRun({ children: [PageNumber.CURRENT], font: 'Arial', size: 18, color: '888888' })
        ],
        alignment: AlignmentType.RIGHT
      })] })
    },
    children: [

      // ═══════════════════════════════════════════════════════════════════════
      // TITLE
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 480, after: 120 },
        children: [new TextRun({ text: 'AIMLCZG546', font: 'Arial', size: 28, bold: true, color: '2E4057' })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 120 },
        children: [new TextRun({ text: 'Software Engineering for Machine Learning', font: 'Arial', size: 26, color: '2E4057' })] }),
      new Paragraph({ alignment: AlignmentType.CENTER, spacing: { before: 0, after: 240 },
        children: [new TextRun({ text: 'Assignment I – Telecom Customer Churn Prediction', font: 'Arial', size: 28, bold: true, color: '3A6186' })] }),

      // ─── Group Details Table ─────────────────────────────────────────────
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [1400, 1960, 2600, 2000, 1400],
        rows: [
          new TableRow({ children: [
            headerCell('Sl. No', 1400), headerCell('BITS ID', 1960),
            headerCell('Name', 2600), headerCell('Contribution (Qualitative)', 2000),
            headerCell('% Contribution', 1400)
          ]}),
          ...[1,2,3,4].map(i => new TableRow({ children: [
            cell(String(i), 1400), cell('', 1960), cell('', 2600),
            cell('', 2000), cell('', 1400)
          ]}))
        ]
      }),
      ...spacer(2),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2000, 7360],
        rows: [
          new TableRow({ children: [
            cell('Submission Date', 2000, { bold: true, fill: 'F0F4F8' }),
            cell('30th June 2026, 23:00', 7360)
          ]}),
          new TableRow({ children: [
            cell('Weightage', 2000, { bold: true, fill: 'F0F4F8' }),
            cell('10 Marks (Objective 1: 5 Marks | Objective 2: 5 Marks)', 7360)
          ]}),
          new TableRow({ children: [
            cell('Domain', 2000, { bold: true, fill: 'F0F4F8' }),
            cell('Telecommunications – Customer Churn Prediction', 7360)
          ]}),
          new TableRow({ children: [
            cell('Dataset', 2000, { bold: true, fill: 'F0F4F8' }),
            cell('Company A – 100,000 records, ~100 features (Client.csv + Record.csv)', 7360)
          ]})
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 1: PROBLEM STATEMENT
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('1. Problem Statement')] }),
      p('A telecommunications provider possesses large-scale historical data on customer usage behaviour and demographics but lacks an automated mechanism to identify at-risk customers before they churn.'),
      ...spacer(1),
      p('Objective: Given historical usage behaviour (Record.csv) and customer demographics (Client.csv) of Company A\'s subscribers, predict the probability of a customer churning within 31-60 days after the observation window — enabling the retention team to intervene proactively with targeted offers.', { italic: true }),
      ...spacer(1),

      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2200, 7160],
        rows: [
          new TableRow({ children: [headerCell('Attribute', 2200), headerCell('Detail', 7160)] }),
          new TableRow({ children: [cell('ML Task', 2200, { fill: 'F0F4F8', bold: true }), cell('Binary Classification (churn = 1: churned, 0: retained)', 7160)] }),
          new TableRow({ children: [cell('Target Variable', 2200, { fill: 'F0F4F8', bold: true }), cell('churn (present in Record.csv)', 7160)] }),
          new TableRow({ children: [cell('Input Data', 2200, { fill: 'F0F4F8', bold: true }), cell('Client.csv (50 cols, demographics) + Record.csv (51 cols, usage metrics), joined on Customer_ID', 7160)] }),
          new TableRow({ children: [cell('Dataset Size', 2200, { fill: 'F0F4F8', bold: true }), cell('100,000 records × ~100 features after merge', 7160)] }),
          new TableRow({ children: [cell('Class Balance', 2200, { fill: 'F0F4F8', bold: true }), cell('~49.6% churn rate — near-balanced; no oversampling required', 7160)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 2: GR4ML REQUIREMENT SPECIFICATIONS
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('2. GR4ML Requirement Specifications and Measurable Goals')] }),
      p('GR4ML is a conceptual modelling framework that aligns ML systems with business goals by connecting three layers: Business, Analytics, and Data. Requirements are structured across four sub-layers below.'),

      // 2.1 Business Goals
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('2.1 Business Goals (BG)')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [900, 3200, 3000, 2260],
        rows: [
          new TableRow({ children: [headerCell('ID', 900), headerCell('Goal', 3200), headerCell('Measure', 3000), headerCell('Target', 2260)] }),
          new TableRow({ children: [cell('BG-01', 900), cell('Reduce monthly customer churn rate', 3200), cell('% customers churned per month', 3000), cell('Reduce by 15% within 6 months', 2260)] }),
          new TableRow({ children: [cell('BG-02', 900), cell('Optimise retention budget allocation', 3200), cell('% spend directed at true churners', 3000), cell('≥70% of budget on genuine at-risk customers', 2260)] }),
          new TableRow({ children: [cell('BG-03', 900), cell('Increase average Customer Lifetime Value (CLV)', 3200), cell('Revenue per customer over 12 months', 3000), cell('5% increase in CLV for retained customers', 2260)] }),
        ]
      }),

      // 2.2 ML Goals
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('2.2 ML Goals with Measurable Targets (MLG)')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [900, 2200, 2100, 1600, 2560],
        rows: [
          new TableRow({ children: [headerCell('ID', 900), headerCell('Goal', 2200), headerCell('Metric', 2100), headerCell('Target', 1600), headerCell('Justification', 2560)] }),
          new TableRow({ children: [cell('MLG-01', 900), cell('Discriminative power', 2200), cell('AUC-ROC', 2100), cell('≥0.80', 1600), cell('Ranks churners above non-churners across all thresholds', 2560)] }),
          new TableRow({ children: [cell('MLG-02', 900), cell('Churn class detection', 2200), cell('Recall (Sensitivity)', 2100), cell('≥0.75', 1600), cell('Missing a churner (lost revenue) is costlier than false positives', 2560)] }),
          new TableRow({ children: [cell('MLG-03', 900), cell('Retention budget efficiency', 2200), cell('Precision', 2100), cell('≥0.65', 1600), cell('Limits wasted offers sent to non-churning customers', 2560)] }),
          new TableRow({ children: [cell('MLG-04', 900), cell('Overall balanced performance', 2200), cell('F1-Score (churn class)', 2100), cell('≥0.70', 1600), cell('Balances precision and recall for near-balanced classes', 2560)] }),
          new TableRow({ children: [cell('MLG-05', 900), cell('Probability calibration', 2200), cell('Brier Score', 2100), cell('≤0.15', 1600), cell('Ensures predicted probabilities are reliable for ranking', 2560)] }),
        ]
      }),

      // 2.3 Data Requirements
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('2.3 Data Requirements (DR)')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [900, 3800, 4660],
        rows: [
          new TableRow({ children: [headerCell('ID', 900), headerCell('Requirement', 3800), headerCell('Measurable Criterion', 4660)] }),
          new TableRow({ children: [cell('DR-01', 900), cell('Join coverage', 3800), cell('Inner join of Client + Record on Customer_ID retains ≥95% of 100K records', 4660)] }),
          new TableRow({ children: [cell('DR-02', 900), cell('Target variable availability', 3800), cell('churn column present in Record.csv with no nulls; binary (0/1)', 4660)] }),
          new TableRow({ children: [cell('DR-03', 900), cell('Feature coverage', 3800), cell('≥80 of ~100 columns usable after dropping high-null columns (threshold: >40% missing)', 4660)] }),
          new TableRow({ children: [cell('DR-04', 900), cell('Class imbalance documentation', 3800), cell('Churn rate reported; ~49.6% — near-balanced, class_weight documentation included', 4660)] }),
          new TableRow({ children: [cell('DR-05', 900), cell('Train/validation/test split', 3800), cell('70/15/15 stratified split preserving churn ratio across all splits', 4660)] }),
          new TableRow({ children: [cell('DR-06', 900), cell('No data leakage', 3800), cell('All preprocessing fitted only on training data; Pipeline ensures this by design', 4660)] }),
        ]
      }),

      // 2.4 Model & Operational Requirements
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('2.4 Model and Operational Requirements (MOR)')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [900, 3200, 5260],
        rows: [
          new TableRow({ children: [headerCell('ID', 900), headerCell('Requirement', 3200), headerCell('Measurable Criterion', 5260)] }),
          new TableRow({ children: [cell('MOR-01', 900), cell('Interpretability', 3200), cell('Model exposes per-feature importance or SHAP values for top 10 predictors', 5260)] }),
          new TableRow({ children: [cell('MOR-02', 900), cell('Training runtime', 3200), cell('Full pipeline (preprocess + train + evaluate) completes in <15 minutes on standard CPU', 5260)] }),
          new TableRow({ children: [cell('MOR-03', 900), cell('Batch scoring throughput', 3200), cell('Scoring 100K records completes in <5 minutes', 5260)] }),
          new TableRow({ children: [cell('MOR-04', 900), cell('Reproducibility', 3200), cell('Fixed random_state=42 across all stochastic components; results reproducible across runs', 5260)] }),
          new TableRow({ children: [cell('MOR-05', 900), cell('Retrainability', 3200), cell('Pipeline parameterised so new monthly data can be ingested and model retrained without code changes', 5260)] }),
        ]
      }),

      // 2.5 Traceability Matrix
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('2.5 Goal–Metric Traceability Matrix')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [3120, 3120, 3120],
        rows: [
          new TableRow({ children: [headerCell('Business Goal', 3120), headerCell('ML Goal', 3120), headerCell('Data Requirement', 3120)] }),
          new TableRow({ children: [cell('BG-01: Reduce churn rate', 3120), cell('MLG-02 (Recall ≥0.75)\nMLG-04 (F1 ≥0.70)', 3120), cell('DR-04 (class documentation)\nDR-05 (stratified split)', 3120)] }),
          new TableRow({ children: [cell('BG-02: Optimise budget', 3120), cell('MLG-03 (Precision ≥0.65)\nMLG-01 (AUC ≥0.80)', 3120), cell('DR-01 (join coverage)\nDR-03 (feature coverage)', 3120)] }),
          new TableRow({ children: [cell('BG-03: Increase CLV', 3120), cell('MLG-05 (Brier Score ≤0.15)', 3120), cell('DR-02 (clean target)\nDR-06 (no leakage)', 3120)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 3: GR4ML THREE VIEWS
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('3. GR4ML Three Views')] }),
      p('GR4ML structures ML system requirements across three complementary views. Each view uses a defined set of modelling elements and answers a specific question about the system.'),

      // 3.1 Business View
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('3.1 Business View – Why?')] }),
      p('The Business View identifies actors, strategic goals, decision goals, question goals, insights, and indicators. It answers: Who needs ML and why?'),
      ...spacer(1),
      placeholder('[GR4ML Business View Diagram]'),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Modelling Elements')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2000, 2400, 4960],
        rows: [
          new TableRow({ children: [headerCell('Element', 2000), headerCell('ID / Name', 2400), headerCell('Description', 4960)] }),
          new TableRow({ children: [cell('Actor', 2000, { fill: 'EBF3FA' }), cell('Customer Retention Manager', 2400), cell('Desires: reduce churn, deploy targeted retention offers', 4960)] }),
          new TableRow({ children: [cell('Actor', 2000, { fill: 'EBF3FA' }), cell('Revenue Management Team', 2400), cell('Desires: maximise CLV, minimise revenue loss from churn', 4960)] }),
          new TableRow({ children: [cell('Actor', 2000, { fill: 'EBF3FA' }), cell('Data Science Team', 2400), cell('Desires: build, validate, and maintain the churn model', 4960)] }),
          new TableRow({ children: [cell('StrategicGoal', 2000, { fill: 'FFF3CD' }), cell('SG-01', 2400), cell('Reduce monthly customer churn rate by 15% within 6 months of deployment', 4960)] }),
          new TableRow({ children: [cell('StrategicGoal', 2000, { fill: 'FFF3CD' }), cell('SG-02', 2400), cell('Optimise retention campaign ROI by directing spend toward genuine at-risk customers', 4960)] }),
          new TableRow({ children: [cell('DecisionGoal', 2000, { fill: 'F0E6FF' }), cell('DG-01', 2400), cell('Which customers should receive a proactive retention offer this month?', 4960)] }),
          new TableRow({ children: [cell('DecisionGoal', 2000, { fill: 'F0E6FF' }), cell('DG-02', 2400), cell('At what predicted churn probability should an intervention be triggered?', 4960)] }),
          new TableRow({ children: [cell('QuestionGoal', 2000, { fill: 'E6F4EA' }), cell('QG-01', 2400), cell('Which customers are most likely to churn in the next 31–60 days?', 4960)] }),
          new TableRow({ children: [cell('QuestionGoal', 2000, { fill: 'E6F4EA' }), cell('QG-02', 2400), cell('What behavioural signals most strongly predict churn?', 4960)] }),
          new TableRow({ children: [cell('QuestionGoal', 2000, { fill: 'E6F4EA' }), cell('QG-03', 2400), cell('What is the expected revenue loss if at-risk customers are not contacted?', 4960)] }),
          new TableRow({ children: [cell('Insight', 2000, { fill: 'FFF0F0' }), cell('I-01', 2400), cell('Customers with high call drop rates and declining MOU trend are strong churn signals (answers QG-02)', 4960)] }),
          new TableRow({ children: [cell('Insight', 2000, { fill: 'FFF0F0' }), cell('I-02', 2400), cell('Top 20% highest-risk customers likely account for the majority of potential revenue loss (answers QG-03)', 4960)] }),
          new TableRow({ children: [cell('Insight', 2000, { fill: 'FFF0F0' }), cell('I-03', 2400), cell('High customer care call frequency correlates with dissatisfaction and churn (answers QG-02)', 4960)] }),
          new TableRow({ children: [cell('Indicator', 2000, { fill: 'E8F0FE' }), cell('IN-01', 2400), cell('Monthly churn rate (%) — evaluates SG-01', 4960)] }),
          new TableRow({ children: [cell('Indicator', 2000, { fill: 'E8F0FE' }), cell('IN-02', 2400), cell('Retention campaign conversion rate — evaluates SG-02', 4960)] }),
          new TableRow({ children: [cell('Indicator', 2000, { fill: 'E8F0FE' }), cell('IN-03', 2400), cell('Monthly revenue saved through retention interventions — evaluates SG-01 and SG-02', 4960)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // 3.2 Analytics Design View
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('3.2 Analytics Design View – What?')] }),
      p('The Analytics Design View defines the type of analytics needed, selects algorithms, considers trade-offs, and specifies softgoals (quality attributes). It answers: What analytics is needed?'),
      ...spacer(1),
      placeholder('[GR4ML Analytics Design View Diagram]'),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Analytics Goals')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [900, 1900, 6560],
        rows: [
          new TableRow({ children: [headerCell('ID', 900), headerCell('Type', 1900), headerCell('Analytics Goal', 6560)] }),
          new TableRow({ children: [cell('AG-01', 900), cell('DescriptionGoal', 1900, { fill: 'E6F4EA' }), cell('Understand behavioural patterns that differentiate churners from non-churners (generates Insights I-01, I-03)', 6560)] }),
          new TableRow({ children: [cell('AG-02', 900), cell('PredictionGoal', 1900, { fill: 'FFF3CD' }), cell('Predict the probability of churn for each customer within 31–60 days (answers QG-01)', 6560)] }),
          new TableRow({ children: [cell('AG-03', 900), cell('PrescriptionGoal', 1900, { fill: 'F0E6FF' }), cell('Rank customers by churn risk score to prioritise retention outreach (answers DG-01)', 6560)] }),
        ]
      }),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Algorithms and Softgoals')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [1600, 2200, 5560],
        rows: [
          new TableRow({ children: [headerCell('Element', 1600), headerCell('Name', 2200), headerCell('Detail', 5560)] }),
          new TableRow({ children: [cell('Algorithm', 1600, { fill: 'EBF3FA' }), cell('Logistic Regression', 2200), cell('Baseline model; achieves AG-02; high interpretability; fast training', 5560)] }),
          new TableRow({ children: [cell('Algorithm', 1600, { fill: 'EBF3FA' }), cell('Random Forest', 2200), cell('Achieves AG-01 and AG-02; exposes feature importance; handles non-linearity', 5560)] }),
          new TableRow({ children: [cell('Algorithm', 1600, { fill: 'EBF3FA' }), cell('XGBoost', 2200), cell('Highest expected accuracy for AG-02; handles complex patterns; SHAP-compatible', 5560)] }),
          new TableRow({ children: [cell('SoftGoal', 1600, { fill: 'FFF3CD' }), cell('Predictive Accuracy', 2200), cell('AUC-ROC ≥0.80, F1 ≥0.70 — primary selection criterion', 5560)] }),
          new TableRow({ children: [cell('SoftGoal', 1600, { fill: 'FFF3CD' }), cell('Interpretability', 2200), cell('Top predictors explainable via feature importance; retention agents need actionable reasons', 5560)] }),
          new TableRow({ children: [cell('SoftGoal', 1600, { fill: 'FFF3CD' }), cell('Scalability', 2200), cell('Score 100K records in <5 minutes; pipeline retrainable monthly', 5560)] }),
          new TableRow({ children: [cell('SoftGoal', 1600, { fill: 'FFF3CD' }), cell('Reproducibility', 2200), cell('Fixed random_state=42; deterministic outputs across runs', 5560)] }),
          new TableRow({ children: [cell('Influence', 1600, { fill: 'F0E6FF' }), cell('Interpretability on XGBoost', 2200), cell('HURTS (−): XGBoost is a black box by default — mitigated by feature importance plots', 5560)] }),
          new TableRow({ children: [cell('Influence', 1600, { fill: 'F0E6FF' }), cell('Accuracy on Logistic Reg.', 2200), cell('HURTS (−): LR underfits complex non-linear patterns in usage data', 5560)] }),
          new TableRow({ children: [cell('Influence', 1600, { fill: 'F0E6FF' }), cell('Scalability on all models', 2200), cell('HELPS (+): All three models score 100K records well within threshold', 5560)] }),
        ]
      }),
      ...spacer(1),

      p('The Analytics Design View also specifies model attributes for AG-02 (PredictionGoal):'),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2800, 6560],
        rows: [
          new TableRow({ children: [headerCell('Attribute', 2800), headerCell('Value', 6560)] }),
          new TableRow({ children: [cell('+type', 2800, { fill: 'F0F4F8' }), cell('Predictive model (supervised binary classification)', 6560)] }),
          new TableRow({ children: [cell('+input', 2800, { fill: 'F0F4F8' }), cell('Customer usage profile (Record.csv) + demographic profile (Client.csv)', 6560)] }),
          new TableRow({ children: [cell('+output', 2800, { fill: 'F0F4F8' }), cell('Churn probability score (0–1) and binary prediction per customer', 6560)] }),
          new TableRow({ children: [cell('+usageFrequency', 2800, { fill: 'F0F4F8' }), cell('Monthly batch scoring (re-scored each month as new usage data arrives)', 6560)] }),
          new TableRow({ children: [cell('+updateFrequency', 2800, { fill: 'F0F4F8' }), cell('Monthly model retraining with updated data', 6560)] }),
          new TableRow({ children: [cell('+learningPeriod', 2800, { fill: 'F0F4F8' }), cell('Historical observation window (all available customer records)', 6560)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // 3.3 Data Preparation View
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('3.3 Data Preparation View – How?')] }),
      p('The Data Preparation View defines data sources, preparation tasks, operators, and data flows. It answers: How is data prepared for the analytics goal?'),
      ...spacer(1),
      placeholder('[GR4ML Data Preparation View Diagram]'),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Entities')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [900, 2200, 6260],
        rows: [
          new TableRow({ children: [headerCell('ID', 900), headerCell('Entity', 2200), headerCell('Description', 6260)] }),
          new TableRow({ children: [cell('E-01', 900), cell('Client.csv', 2200, { fill: 'EBF3FA' }), cell('100,000 × 50: demographic & account features. PK: Customer_ID. Attributes: income, lor, eqpdays, creditcd, marital, area, ethnic, household indicators', 6260)] }),
          new TableRow({ children: [cell('E-02', 900), cell('Record.csv', 2200, { fill: 'EBF3FA' }), cell('100,000 × 51: usage & behavioural features + churn label. PK: Customer_ID. Attributes: rev_Mean, mou_Mean, drop_vce_Mean, custcare_Mean, change_mou, months...', 6260)] }),
          new TableRow({ children: [cell('E-03', 900), cell('Merged Dataset', 2200, { fill: 'FFF3CD' }), cell('100,000 × ~100: inner join of E-01 and E-02 on Customer_ID. Intermediate entity.', 6260)] }),
          new TableRow({ children: [cell('E-04', 900), cell('Cleaned Feature Matrix', 2200, { fill: 'FFF3CD' }), cell('After removing Customer_ID and columns with >40% missing values. Intermediate entity.', 6260)] }),
          new TableRow({ children: [cell('E-05a', 900), cell('Train Set (70K)', 2200, { fill: 'E6F4EA' }), cell('70,000 rows, stratified. Used for fitting the scikit-learn Pipeline.', 6260)] }),
          new TableRow({ children: [cell('E-05b', 900), cell('Validation Set (15K)', 2200, { fill: 'E6F4EA' }), cell('15,000 rows, stratified. Used for threshold tuning.', 6260)] }),
          new TableRow({ children: [cell('E-05c', 900), cell('Test Set (15K)', 2200, { fill: 'E6F4EA' }), cell('15,000 rows, stratified. Used for final unbiased evaluation only.', 6260)] }),
        ]
      }),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Data Preparation Tasks and Operators')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [900, 2500, 1800, 4160],
        rows: [
          new TableRow({ children: [headerCell('Task', 900), headerCell('Description', 2500), headerCell('Operator Type', 1800), headerCell('Mechanism / Implementation', 4160)] }),
          new TableRow({ children: [cell('DPT-01', 900), cell('Join tables', 2500), cell('Algorithm', 1800), cell('pd.merge(Client, Record, on="Customer_ID", how="inner")', 4160)] }),
          new TableRow({ children: [cell('DPT-02', 900), cell('Drop high-null columns', 2500), cell('Data Reduction', 1800), cell('Drop columns with >40% missing (numbcars: 49.4% — only column exceeding threshold)', 4160)] }),
          new TableRow({ children: [cell('DPT-03', 900), cell('Impute missing values', 2500), cell('Data Cleaning', 1800), cell('SimpleImputer(strategy="median") for numeric; SimpleImputer(strategy="most_frequent") for categorical', 4160)] }),
          new TableRow({ children: [cell('DPT-04', 900), cell('Encode categorical features', 2500), cell('Algorithm', 1800), cell('OrdinalEncoder(handle_unknown="use_encoded_value") for all 21 categorical columns', 4160)] }),
          new TableRow({ children: [cell('DPT-05', 900), cell('Scale numeric features', 2500), cell('Algorithm', 1800), cell('StandardScaler applied to all continuous features inside the scikit-learn Pipeline', 4160)] }),
          new TableRow({ children: [cell('DPT-06', 900), cell('Document class balance', 2500), cell('Mechanism', 1800), cell('Churn rate ~49.6% — near-balanced; class_weight parameter documented in model configuration', 4160)] }),
          new TableRow({ children: [cell('DPT-07', 900), cell('Stratified split', 2500), cell('Mechanism', 1800), cell('train_test_split(stratify=y, test_size=0.30) then 50/50 val/test split; preserves churn ratio', 4160)] }),
        ]
      }),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Data Flow')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [CONTENT_W],
        rows: [new TableRow({ children: [new TableCell({
          borders: BORDERS,
          width: { size: CONTENT_W, type: WidthType.DXA },
          shading: { fill: 'F8F9FA', type: ShadingType.CLEAR },
          margins: { top: 120, bottom: 120, left: 200, right: 200 },
          children: [
            new Paragraph({ children: [new TextRun({ text: 'E-01 (Client.csv) + E-02 (Record.csv)', font: 'Courier New', size: 20, bold: true })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓ [DPT-01: Inner Join on Customer_ID]', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'E-03 (Merged Dataset: 100K × ~100)', font: 'Courier New', size: 20, bold: true })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓ [DPT-02: Drop columns >40% null]', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'E-04 (Cleaned Feature Matrix)', font: 'Courier New', size: 20, bold: true })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓ [DPT-07: Stratified 70/15/15 Split]', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'E-05a Train │ E-05b Val │ E-05c Test', font: 'Courier New', size: 20, bold: true })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓ [scikit-learn Pipeline: DPT-03 → DPT-04 → DPT-05 (fit on Train only)]', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'Model Training & Evaluation', font: 'Courier New', size: 20, bold: true })] }),
          ]
        })]})
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 4: QUALITY REQUIREMENTS
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('4. Top Three Quality Requirements')] }),

      // QR 1
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('QR-1: Predictive Accuracy')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2400, 6960],
        rows: [
          new TableRow({ children: [cell('Metric', 2400, { fill: '2E4057', bold: true, color: 'FFFFFF' }), cell('AUC-ROC ≥0.80; F1-Score ≥0.70; Recall ≥0.75; Precision ≥0.65', 6960)] }),
          new TableRow({ children: [cell('Justification', 2400, { fill: 'F0F4F8', bold: true }), cell('Predictive accuracy is the primary quality gate because the system\'s entire business value rests on correctly identifying at-risk customers. A low AUC-ROC means the model cannot reliably separate churners from non-churners, making retention offers random rather than targeted. Recall is weighted above Precision because the business cost of a false negative (a churner who is not contacted and leaves) is significantly higher than a false positive (a retained customer who receives an unnecessary offer). The AUC-ROC threshold of 0.80 is a recognised industry standard for production-grade churn models.', 6960)] }),
          new TableRow({ children: [cell('Linked to', 2400, { fill: 'F0F4F8', bold: true }), cell('BG-01 (reduce churn rate), BG-02 (optimise budget), MLG-01, MLG-02, MLG-03, MLG-04', 6960)] }),
        ]
      }),
      ...spacer(1),

      // QR 2
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('QR-2: Explainability')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2400, 6960],
        rows: [
          new TableRow({ children: [cell('Metric', 2400, { fill: '2E4057', bold: true, color: 'FFFFFF' }), cell('Top 10 churn predictors identified and ranked by feature importance score (MOR-01)', 6960)] }),
          new TableRow({ children: [cell('Justification', 2400, { fill: 'F0F4F8', bold: true }), cell('A black-box model that produces a churn probability without explanation is not operationally useful. Retention agents need to know why a customer is flagged — for example, whether it is due to declining call minutes, high drop rates, or increased customer care contacts — in order to tailor the retention offer appropriately. Explainability also enables the data science team to debug model behaviour, detect feature drift, and build trust with business stakeholders. This aligns with the SE practice of Model Debugging and Interpretability from the course.', 6960)] }),
          new TableRow({ children: [cell('Linked to', 2400, { fill: 'F0F4F8', bold: true }), cell('MOR-01, QG-02 (what signals predict churn?), SE practice: Model debugging and interpretability', 6960)] }),
        ]
      }),
      ...spacer(1),

      // QR 3
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('QR-3: Scalability and Retrainability')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2400, 6960],
        rows: [
          new TableRow({ children: [cell('Metric', 2400, { fill: '2E4057', bold: true, color: 'FFFFFF' }), cell('Score 100K records in <5 min; retrain monthly without code changes (MOR-03, MOR-05)', 6960)] }),
          new TableRow({ children: [cell('Justification', 2400, { fill: 'F0F4F8', bold: true }), cell('The telecom dataset has 100,000 customer records and the model must be re-scored each month as new usage data arrives. A system that cannot process the full dataset within an acceptable time window is not production-ready. Retrainability is equally important: customer behaviour evolves over time (concept drift), and a model that cannot be updated without developer intervention becomes stale and inaccurate. The scikit-learn Pipeline architecture directly addresses this — calling pipeline.fit(X_new, y_new) retrains all components in the correct order without code changes.', 6960)] }),
          new TableRow({ children: [cell('Linked to', 2400, { fill: 'F0F4F8', bold: true }), cell('MOR-03, MOR-04, MOR-05, SE practice: Process maturity for ML, Continuous evaluation and monitoring', 6960)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 5: SYSTEM ARCHITECTURE
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('5. System Architecture')] }),
      p('The system architecture illustrates both ML and non-ML components, their responsibilities, and data flows. The design follows Layered Architecture (Pattern 2) with a centralised ML Pipeline (Pattern 1).'),
      ...spacer(1),
      placeholder('[System Architecture Diagram]'),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('Component Description')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [1800, 1600, 5960],
        rows: [
          new TableRow({ children: [headerCell('Layer', 1800), headerCell('Component', 1600), headerCell('Responsibility', 5960)] }),
          new TableRow({ children: [cell('Data Layer', 1800, { fill: 'EBF3FA', bold: true }), cell('Raw CSV Store', 1600), cell('Stores Client.csv and Record.csv; source of all input data', 5960)] }),
          new TableRow({ children: [cell('Data Layer', 1800, { fill: 'EBF3FA', bold: true }), cell('DataLayer class', 1600), cell('Loads files, performs inner join on Customer_ID, validates schema', 5960)] }),
          new TableRow({ children: [cell('Processing Layer', 1800, { fill: 'FFF3CD', bold: true }), cell('ProcessingLayer class', 1600), cell('Drops high-null columns, separates feature types, produces stratified train/val/test splits', 5960)] }),
          new TableRow({ children: [cell('Model Layer', 1800, { fill: 'E6F4EA', bold: true }), cell('scikit-learn Pipeline', 1600), cell('Chains ColumnTransformer (impute + encode + scale) with classifier. Encapsulates Pattern 1.', 5960)] }),
          new TableRow({ children: [cell('Model Layer', 1800, { fill: 'E6F4EA', bold: true }), cell('ModelLayer class', 1600), cell('Instantiates and trains three Pipeline objects (LR, RF, XGBoost); selects best by AUC-ROC', 5960)] }),
          new TableRow({ children: [cell('Evaluation Layer', 1800, { fill: 'F0E6FF', bold: true }), cell('EvaluationLayer class', 1600), cell('Produces ROC curves, confusion matrix, feature importance plots, classification report', 5960)] }),
          new TableRow({ children: [cell('Output Layer', 1800, { fill: 'FFF0F0', bold: true }), cell('OutputLayer class', 1600), cell('Serialises best model as best_model.pkl; saves provenance metadata as model_metadata.json', 5960)] }),
          new TableRow({ children: [cell('Output Layer', 1800, { fill: 'FFF0F0', bold: true }), cell('CRM Alert (conceptual)', 1600), cell('Downstream system that consumes churn probability scores to trigger retention workflows', 5960)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 6: ARCHITECTURAL PATTERNS
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('6. Architectural Patterns')] }),

      // 6.1 Pipeline Pattern
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('6.1 Pattern 1: Pipeline Pattern')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2400, 6960],
        rows: [
          new TableRow({ children: [cell('Pattern', 2400, { fill: '2E4057', bold: true, color: 'FFFFFF' }), cell('Pipeline Pattern', 6960)] }),
          new TableRow({ children: [cell('Definition', 2400, { fill: 'F0F4F8', bold: true }), cell('Structures processing as a linear sequence of stages where the output of each stage is the input to the next. Enables automation of the end-to-end ML workflow.', 6960)] }),
          new TableRow({ children: [cell('Justification', 2400, { fill: 'F0F4F8', bold: true }), cell('The ML workflow is inherently sequential: data ingestion → preprocessing → training → evaluation → scoring. Wrapping all steps in a scikit-learn Pipeline prevents data leakage (preprocessing is fit only on training data), ensures consistent preprocessing at inference, and makes the system retrainable by calling pipeline.fit(X_new, y_new) — satisfying MOR-05. This also maps directly to the SE practice of End-to-end ML Pipelines.', 6960)] }),
          new TableRow({ children: [cell('SE Practice', 2400, { fill: 'F0F4F8', bold: true }), cell('End-to-end ML pipelines; Process maturity for ML; Versioning beyond code', 6960)] }),
          new TableRow({ children: [cell('Implementation', 2400, { fill: 'EBF3FA', bold: true }), cell('scikit-learn Pipeline chaining: ColumnTransformer [SimpleImputer → StandardScaler (numeric) | SimpleImputer → OrdinalEncoder (categorical)] → Classifier (LR / RF / XGBoost)', 6960)] }),
        ]
      }),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Pipeline Flow (Pattern 1)')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [CONTENT_W],
        rows: [new TableRow({ children: [new TableCell({
          borders: BORDERS,
          width: { size: CONTENT_W, type: WidthType.DXA },
          shading: { fill: 'F8F9FA', type: ShadingType.CLEAR },
          margins: { top: 120, bottom: 120, left: 200, right: 200 },
          children: [
            new Paragraph({ children: [new TextRun({ text: 'Raw Data (E-01 + E-02)', font: 'Courier New', size: 20, bold: true })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'DataLayer.load_and_merge()     ← [SE: Data engineering as core activity]', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'ProcessingLayer.stratified_split()', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'sklearn Pipeline [Architectural Pattern 1]', font: 'Courier New', size: 20, bold: true })] }),
            new Paragraph({ children: [new TextRun({ text: '  ├─ ColumnTransformer', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: '  │   ├─ num: Imputer → StandardScaler   (DPT-03, DPT-05)', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: '  │   └─ cat: Imputer → OrdinalEncoder   (DPT-03, DPT-04)', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: '  └─ Classifier (LR | Random Forest | XGBoost)', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'EvaluationLayer.plot_*()       ← [SE: Model debugging & interpretability]', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: '    ↓', font: 'Courier New', size: 20 })] }),
            new Paragraph({ children: [new TextRun({ text: 'OutputLayer.save()             ← [SE: Versioning beyond code]', font: 'Courier New', size: 20 })] }),
          ]
        })]})
        ]
      }),

      ...spacer(2),

      // 6.2 Layered Architecture
      new Paragraph({ heading: HeadingLevel.HEADING_2, children: [new TextRun('6.2 Pattern 2: Layered Architecture')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2400, 6960],
        rows: [
          new TableRow({ children: [cell('Pattern', 2400, { fill: '2E4057', bold: true, color: 'FFFFFF' }), cell('Layered Architecture', 6960)] }),
          new TableRow({ children: [cell('Definition', 2400, { fill: 'F0F4F8', bold: true }), cell('Organises the system into horizontal layers where each layer has a single responsibility and interacts only with the layer directly below it. No layer skips a level.', 6960)] }),
          new TableRow({ children: [cell('Justification', 2400, { fill: 'F0F4F8', bold: true }), cell('ML systems suffer from component entanglement — preprocessing logic, model logic, and I/O concerns mixed together become untestable and unmaintainable. Separating into DataLayer, ProcessingLayer, ModelLayer, and OutputLayer makes each layer independently modifiable. For example, the DataLayer can be switched from CSV to a database without touching the ModelLayer. This directly addresses the SE practice of Handling System-level Complexity.', 6960)] }),
          new TableRow({ children: [cell('SE Practice', 2400, { fill: 'F0F4F8', bold: true }), cell('Handling system-level complexity; Data engineering as core SE activity; Cross-functional teams', 6960)] }),
          new TableRow({ children: [cell('Implementation', 2400, { fill: 'EBF3FA', bold: true }), cell('Four Python classes in 99.ipynb: DataLayer (load/join), ProcessingLayer (clean/split), ModelLayer (train/evaluate), OutputLayer (save/metadata). Each class exposes a defined interface and dependencies flow downward only.', 6960)] }),
        ]
      }),
      ...spacer(1),

      new Paragraph({ heading: HeadingLevel.HEADING_3, children: [new TextRun('Layer Stack (Pattern 2)')] }),
      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [3000, 6360],
        rows: [
          new TableRow({ children: [headerCell('Layer', 3000), headerCell('Class | Responsibility | Interface', 6360)] }),
          new TableRow({ children: [cell('OutputLayer', 3000, { fill: 'FFF0F0', bold: true }), cell('OutputLayer | Serialise best_model.pkl + model_metadata.json | Input: pipeline + metrics dict', 6360)] }),
          new TableRow({ children: [cell('EvaluationLayer', 3000, { fill: 'F0E6FF', bold: true }), cell('EvaluationLayer | ROC curves, confusion matrix, feature importance plots | Input: results dict + pipelines', 6360)] }),
          new TableRow({ children: [cell('ModelLayer', 3000, { fill: 'E6F4EA', bold: true }), cell('ModelLayer | Build Pipeline ×3, train on X_train, evaluate on X_test | Input: X_train, y_train, col lists', 6360)] }),
          new TableRow({ children: [cell('ProcessingLayer', 3000, { fill: 'FFF3CD', bold: true }), cell('ProcessingLayer | Drop high-null cols, split feature types, stratified split | Input: merged DataFrame', 6360)] }),
          new TableRow({ children: [cell('DataLayer', 3000, { fill: 'EBF3FA', bold: true }), cell('DataLayer | load_and_merge(Client.csv, Record.csv) + validate_schema() | Input: file paths', 6360)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 7: SE PRACTICES
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('7. Adoption of Software Engineering Practices in ML')] }),
      p('The following SE practices from the course are explicitly adopted in this assignment:'),
      ...spacer(1),

      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2800, 6560],
        rows: [
          new TableRow({ children: [headerCell('SE Practice', 2800), headerCell('Implementation in Assignment', 6560)] }),
          new TableRow({ children: [cell('End-to-end ML pipelines', 2800, { fill: 'EBF3FA' }), cell('scikit-learn Pipeline (Pattern 1) automates data ingestion → preprocessing → training → evaluation as a unified workflow', 6560)] }),
          new TableRow({ children: [cell('Data engineering as core SE activity', 2800, { fill: 'EBF3FA' }), cell('Dedicated DataLayer class with explicit load/join/validate interface; ProcessingLayer handles all cleaning and splitting', 6560)] }),
          new TableRow({ children: [cell('Experimentation-driven development', 2800, { fill: 'EBF3FA' }), cell('Three model experiments (LR → RF → XGBoost) run systematically; metrics logged; best model selected by AUC-ROC', 6560)] }),
          new TableRow({ children: [cell('Versioning beyond code', 2800, { fill: 'EBF3FA' }), cell('OutputLayer saves best_model.pkl + model_metadata.json with dataset version, training date, hyperparameters, and evaluation scores', 6560)] }),
          new TableRow({ children: [cell('Model debugging & interpretability', 2800, { fill: 'EBF3FA' }), cell('Feature importance plotted for top 15 predictors; classification report and confusion matrix generated', 6560)] }),
          new TableRow({ children: [cell('Continuous evaluation & monitoring', 2800, { fill: 'EBF3FA' }), cell('Architecture designed for monthly retraining; MOR-05 specifies retrainability; concept drift monitoring described in architecture', 6560)] }),
          new TableRow({ children: [cell('Handling system-level complexity', 2800, { fill: 'EBF3FA' }), cell('Layered Architecture (Pattern 2) prevents ML component entanglement; each layer has defined inputs/outputs and single responsibility', 6560)] }),
          new TableRow({ children: [cell('Process maturity for ML', 2800, { fill: 'EBF3FA' }), cell('Fixed random_state=42, stratified splits, parameterised thresholds — reproducible pipeline across runs (MOR-04)', 6560)] }),
        ]
      }),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 8: IMPLEMENTATION SCREENSHOTS
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('8. Implementation Screenshots')] }),
      p('After running 99.ipynb, insert screenshots of the following outputs below:'),
      ...spacer(1),

      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [500, 2500, 6360],
        rows: [
          new TableRow({ children: [headerCell('#', 500), headerCell('Output', 2500), headerCell('File / Cell', 6360)] }),
          new TableRow({ children: [cell('1', 500), cell('Churn Distribution Bar Chart', 2500), cell('plot_churn_distribution.png — Notebook Cell 2.1', 6360)] }),
          new TableRow({ children: [cell('2', 500), cell('Missing Value Analysis', 2500), cell('plot_missing_values.png — Notebook Cell 2.2', 6360)] }),
          new TableRow({ children: [cell('3', 500), cell('Feature Distributions by Churn', 2500), cell('plot_feature_distributions.png — Notebook Cell 2.3', 6360)] }),
          new TableRow({ children: [cell('4', 500), cell('Feature Correlations with Churn', 2500), cell('plot_correlations.png — Notebook Cell 2.4', 6360)] }),
          new TableRow({ children: [cell('5', 500), cell('Model Comparison Table', 2500), cell('Notebook Cell 5 — EvaluationLayer.model_comparison_table()', 6360)] }),
          new TableRow({ children: [cell('6', 500), cell('ROC Curves (all models)', 2500), cell('plot_roc_curves.png — Notebook Cell 5', 6360)] }),
          new TableRow({ children: [cell('7', 500), cell('Confusion Matrix (best model)', 2500), cell('plot_confusion_matrix.png — Notebook Cell 5', 6360)] }),
          new TableRow({ children: [cell('8', 500), cell('Feature Importance Plot', 2500), cell('plot_feature_importance.png — Notebook Cell 5', 6360)] }),
          new TableRow({ children: [cell('9', 500), cell('Model Metadata JSON', 2500), cell('model_metadata.json — Notebook Cell 6', 6360)] }),
        ]
      }),
      ...spacer(2),
      placeholder('[Screenshot 1: Churn Distribution]'),
      ...spacer(1),
      placeholder('[Screenshot 2: Missing Value Analysis]'),
      ...spacer(1),
      placeholder('[Screenshot 3: Feature Distributions]'),
      ...spacer(1),
      placeholder('[Screenshot 4: Correlation Chart]'),
      ...spacer(1),
      placeholder('[Screenshot 5: Model Comparison Table]'),
      ...spacer(1),
      placeholder('[Screenshot 6: ROC Curves]'),
      ...spacer(1),
      placeholder('[Screenshot 7: Confusion Matrix]'),
      ...spacer(1),
      placeholder('[Screenshot 8: Feature Importance]'),
      ...spacer(1),
      placeholder('[Screenshot 9: model_metadata.json]'),

      new Paragraph({ children: [new PageBreak()] }),

      // ═══════════════════════════════════════════════════════════════════════
      // SECTION 9: RESULTS SUMMARY
      // ═══════════════════════════════════════════════════════════════════════
      new Paragraph({ heading: HeadingLevel.HEADING_1, children: [new TextRun('9. Results Summary')] }),
      p('Fill in the table below after running 99.ipynb:'),
      ...spacer(1),

      new Table({
        width: { size: CONTENT_W, type: WidthType.DXA },
        columnWidths: [2800, 2400, 2000, 2160],
        rows: [
          new TableRow({ children: [headerCell('Quality Requirement', 2800), headerCell('Metric', 2400), headerCell('Target', 2000), headerCell('Achieved', 2160)] }),
          new TableRow({ children: [cell('Predictive Accuracy (QR-1)', 2800), cell('AUC-ROC', 2400), cell('≥0.80', 2000), cell('', 2160)] }),
          new TableRow({ children: [cell('Predictive Accuracy (QR-1)', 2800), cell('F1-Score', 2400), cell('≥0.70', 2000), cell('', 2160)] }),
          new TableRow({ children: [cell('Predictive Accuracy (QR-1)', 2800), cell('Recall', 2400), cell('≥0.75', 2000), cell('', 2160)] }),
          new TableRow({ children: [cell('Predictive Accuracy (QR-1)', 2800), cell('Precision', 2400), cell('≥0.65', 2000), cell('', 2160)] }),
          new TableRow({ children: [cell('Explainability (QR-2)', 2800), cell('Feature Importance', 2400), cell('Top 10 ranked', 2000), cell('Provided', 2160)] }),
          new TableRow({ children: [cell('Scalability (QR-3)', 2800), cell('Scoring throughput', 2400), cell('<5 min / 100K', 2000), cell('', 2160)] }),
          new TableRow({ children: [cell('Reproducibility (MOR-04)', 2800), cell('Fixed random seed', 2400), cell('42 throughout', 2000), cell('Implemented', 2160)] }),
        ]
      }),
      ...spacer(1),
      p('Best Model Selected: ___________________________     (fill after run)', { italic: true }),
      p('Top 3 Churn Predictors: ________________________    (from feature importance plot)', { italic: true }),

    ]
  }]
});

Packer.toBuffer(doc).then(buffer => {
  fs.writeFileSync('/sessions/trusting-confident-gauss/mnt/SEML Assignment 1/99.docx', buffer);
  console.log('99.docx created successfully.');
}).catch(err => { console.error(err); process.exit(1); });
 process.exit(1); });
