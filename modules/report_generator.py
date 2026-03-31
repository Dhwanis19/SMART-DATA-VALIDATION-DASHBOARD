
# Generates a downloadable PDF report of the processed dataset

import os
import datetime
import base64
import io
from utils.decorators import log_decorator, timer_decorator, error_handler

from reportlab.lib.pagesizes  import A4
from reportlab.lib             import colors
from reportlab.lib.styles      import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units       import cm
from reportlab.platypus        import (SimpleDocTemplate, Paragraph,
                                        Spacer, Table, TableStyle, HRFlowable)

class ReportGenerator:

    # brand colours used throughout the PDF
    PRIMARY   = colors.HexColor("#4e79a7")
    SECONDARY = colors.HexColor("#f28e2b")
    DARK      = colors.HexColor("#2d2d2d")
    LIGHT     = colors.HexColor("#f5f5f5")
    SUCCESS   = colors.HexColor("#59a14f")

    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_styles()

    def _setup_styles(self):
        self.styles.add(ParagraphStyle(
            name      = 'CustomTitle',
            fontSize  = 22,
            textColor = self.PRIMARY,
            spaceAfter= 6,
            fontName  = 'Helvetica-Bold'
        ))
        self.styles.add(ParagraphStyle(
            name      = 'CustomHeading',
            fontSize  = 13,
            textColor = self.DARK,
            spaceAfter= 4,
            fontName  = 'Helvetica-Bold'
        ))
        self.styles.add(ParagraphStyle(
            name      = 'CustomBody',
            fontSize  = 10,
            textColor = colors.HexColor("#444444"),
            spaceAfter= 3,
            fontName  = 'Helvetica'
        ))

    #build pdf

    @log_decorator
    @timer_decorator
    @error_handler
    def generate_pdf(self, summary: dict, stats: dict,
                     output_path: str = "data/report.pdf"):

        os.makedirs("data", exist_ok=True)
        doc      = SimpleDocTemplate(output_path, pagesize=A4,
                                     leftMargin=2*cm, rightMargin=2*cm,
                                     topMargin=2*cm,  bottomMargin=2*cm)
        elements = []


        elements.append(Paragraph("Smart Data System", self.styles['CustomTitle']))
        elements.append(Paragraph("Automated Analysis Report",
                                  self.styles['CustomHeading']))
        elements.append(HRFlowable(width="100%", thickness=1,
                                   color=self.PRIMARY, spaceAfter=12))


        meta = [
            ["Generated"  , datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
            ["File"       , summary.get("filename", "N/A")],
            ["Total Rows" , str(summary.get("rows", "N/A"))],
            ["Total Cols" , str(summary.get("column_count", "N/A"))],
            ["Processed At", summary.get("processed_at", "N/A")]
        ]

        meta_table = Table(meta, colWidths=[4*cm, 12*cm])
        meta_table.setStyle(TableStyle([
            ('FONTNAME',  (0,0), (-1,-1), 'Helvetica'),
            ('FONTSIZE',  (0,0), (-1,-1), 10),
            ('TEXTCOLOR', (0,0), (0,-1),  self.PRIMARY),
            ('FONTNAME',  (0,0), (0,-1),  'Helvetica-Bold'),
            ('ROWBACKGROUNDS', (0,0), (-1,-1), [self.LIGHT, colors.white]),
            ('GRID',      (0,0), (-1,-1), 0.3, colors.HexColor("#dddddd")),
            ('PADDING',   (0,0), (-1,-1), 6),
        ]))
        elements.append(meta_table)
        elements.append(Spacer(1, 0.5*cm))

        elements.append(Paragraph("Column Statistics", self.styles['CustomHeading']))
        elements.append(HRFlowable(width="100%", thickness=0.5,
                                   color=colors.HexColor("#dddddd"), spaceAfter=8))

        col_stats = stats.get("column_stats", {})

        if col_stats:
            # table header
            table_data = [["Column", "Mean", "Median", "Std Dev",
                            "Min", "Max", "Nulls %"]]

            for col, s in col_stats.items():
                table_data.append([
                    col,
                    str(s.get("mean",    "N/A")),
                    str(s.get("median",  "N/A")),
                    str(s.get("std_dev", "N/A")),
                    str(s.get("minimum", "N/A")),
                    str(s.get("maximum", "N/A")),
                    f"{s.get('null_pct', 0)}%"
                ])

            stats_table = Table(table_data,
                                colWidths=[3.5*cm, 2.2*cm, 2.2*cm,
                                           2.2*cm, 2.2*cm, 2.2*cm, 2.2*cm])
            stats_table.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0),  self.PRIMARY),
                ('TEXTCOLOR',  (0,0), (-1,0),  colors.white),
                ('FONTNAME',   (0,0), (-1,0),  'Helvetica-Bold'),
                ('FONTSIZE',   (0,0), (-1,-1), 9),
                ('ROWBACKGROUNDS', (0,1), (-1,-1), [self.LIGHT, colors.white]),
                ('GRID',       (0,0), (-1,-1), 0.3, colors.HexColor("#dddddd")),
                ('PADDING',    (0,0), (-1,-1), 5),
                ('ALIGN',      (1,0), (-1,-1), 'CENTER'),
            ]))
            elements.append(stats_table)
        else:
            elements.append(Paragraph("No numeric statistics available.",
                                      self.styles['CustomBody']))

        elements.append(Spacer(1, 0.5*cm))

        cleaning_log = summary.get("cleaning_log", [])
        if cleaning_log:
            elements.append(Paragraph("Data Cleaning Summary",
                                      self.styles['CustomHeading']))
            elements.append(HRFlowable(width="100%", thickness=0.5,
                                       color=colors.HexColor("#dddddd"),
                                       spaceAfter=8))
            for action in cleaning_log:
                elements.append(Paragraph(f"• {action}",
                                          self.styles['CustomBody']))
            elements.append(Spacer(1, 0.3*cm))

        elements.append(Spacer(1, 1*cm))
        elements.append(HRFlowable(width="100%", thickness=0.5,
                                   color=self.PRIMARY, spaceAfter=6))
        elements.append(Paragraph(
            "Generated by Smart Data Processing & Validation Dashboard",
            self.styles['CustomBody']
        ))

        doc.build(elements)

        return {
            "success"    : True,
            "output_path": output_path,
            "message"    : "PDF report generated successfully"
        }

    # ── Return PDF as base64 ──────────────────────────────────────────────────
    # Flask uses this to send PDF directly to browser for download

    @error_handler
    def get_pdf_base64(self, summary: dict, stats: dict):
        result = self.generate_pdf(summary, stats)
        if "error" in result:
            return result

        with open(result["output_path"], "rb") as f:
            encoded = base64.b64encode(f.read()).decode("utf-8")

        return {
            "success": True,
            "pdf_b64": encoded,
            "filename": f"report_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        }