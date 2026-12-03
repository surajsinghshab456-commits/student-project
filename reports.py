"""CSV, Excel and PDF report exports."""
from io import BytesIO
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

def excel_bytes(summary):
    bio=BytesIO()
    with pd.ExcelWriter(bio,engine="openpyxl") as writer:
        summary.to_excel(writer,index=False,sheet_name="Student Summary")
    return bio.getvalue()

def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8")

def pdf_bytes(title, df):
    bio=BytesIO()
    doc=SimpleDocTemplate(bio,pagesize=landscape(A4),rightMargin=24,leftMargin=24,topMargin=24,bottomMargin=24)
    styles=getSampleStyleSheet()
    story=[Paragraph(title,styles["Title"]),Spacer(1,12)]
    if df.empty:
        story.append(Paragraph("No records available.",styles["BodyText"]))
    else:
        data=[list(map(str,df.columns))]+df.fillna("").astype(str).values.tolist()
        # Keep wide exports readable by limiting to first 9 columns.
        data=[row[:9] for row in data]
        widths=[(landscape(A4)[0]-48)/len(data[0])]*len(data[0])
        table=Table(data,colWidths=widths,repeatRows=1)
        table.setStyle(TableStyle([
            ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#172554")),
            ("TEXTCOLOR",(0,0),(-1,0),colors.white),
            ("GRID",(0,0),(-1,-1),.35,colors.HexColor("#CBD5E1")),
            ("FONTSIZE",(0,0),(-1,-1),7),("VALIGN",(0,0),(-1,-1),"MIDDLE"),
            ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#EFF6FF")]),
            ("LEFTPADDING",(0,0),(-1,-1),4),("RIGHTPADDING",(0,0),(-1,-1),4)
        ]))
        story.append(table)
    doc.build(story)
    return bio.getvalue()
