import streamlit as st
import pandas as pd
import plotly.express as px
import os
from pathlib import Path
from dotenv import load_dotenv
from database import init_db, query_df, get_students, import_students
from analytics import student_summary, subject_summary, monthly_attendance
from reports import excel_bytes, pdf_bytes

load_dotenv(Path(__file__).parent / ".env")

st.set_page_config(
    page_title=os.getenv("APP_TITLE", "Student Analytics"),
    page_icon=os.getenv("APP_ICON", "📊"),
    layout="wide"
)
init_db()

st.markdown("""
<style>
.stApp {background:#f5f7fc;color:#172554}
[data-testid="stSidebar"] {background:#111f43}
[data-testid="stSidebar"] * {color:white}
.kpi {background:white;border:1px solid #e2e8f0;border-radius:14px;padding:18px;
      box-shadow:0 4px 14px rgba(15,23,42,.05)}
.kpi-label {color:#64748b;font-size:13px}.kpi-value {color:#172554;font-size:27px;font-weight:750}
h1,h2,h3 {color:#172554}
</style>
""",unsafe_allow_html=True)

students=get_students()
marks=query_df("""SELECT m.*,s.name AS subject,st.name AS student_name,st.roll_no
 FROM marks m JOIN subjects s ON s.id=m.subject_id JOIN students st ON st.id=m.student_id""")
attendance=query_df("""SELECT a.*,s.name AS student_name,s.roll_no,s.id AS student_id
 FROM attendance a JOIN students s ON s.id=a.student_id""")
summary=student_summary(students,marks,attendance)

with st.sidebar:
    st.title("🎓 Student Analytics")
    st.caption("Data Analytics with Python")
    page=st.radio("Navigation",["Overview","Data Import"])
    st.divider()
    st.caption("Academic monitoring • Insights • Reports")

if page=="Overview":
    st.title("Student Performance & Attendance")
    st.write("A centralized view of student progress, attendance patterns and academic risk.")
    c1,c2,c3,c4,c5=st.columns(5)
    metrics=[
        ("Total Students",len(students)),
        ("Average Marks",f"{summary.average_percentage.mean():.1f}%" if len(summary) else "0%"),
        ("Average Attendance",f"{summary.attendance_percentage.mean():.1f}%" if len(summary) else "0%"),
        ("Students at Risk",int((summary.risk_level!="Low Risk").sum()) if len(summary) else 0),
        ("Pass Percentage",f"{100*(summary.average_percentage>=40).mean():.1f}%" if len(summary) else "0%")
    ]
    for col,(label,value) in zip([c1,c2,c3,c4,c5],metrics):
        col.markdown(f'<div class="kpi"><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>',unsafe_allow_html=True)
    st.divider()
    left,right=st.columns(2)
    with left:
        st.subheader("Grade distribution")
        if len(summary):
            counts=summary.grade.value_counts().rename_axis("Grade").reset_index(name="Students")
            st.plotly_chart(px.pie(counts,names="Grade",values="Students",hole=.48,
                color_discrete_sequence=px.colors.qualitative.Bold),use_container_width=True)
        else: st.info("Add student marks to view grades.")
    with right:
        st.subheader("Attendance vs performance")
        if len(summary):
            st.plotly_chart(px.scatter(summary,x="attendance_percentage",y="average_percentage",
                color="risk_level",hover_name="name",labels={"attendance_percentage":"Attendance (%)",
                "average_percentage":"Average marks (%)"}),use_container_width=True)
        else: st.info("No student data available.")
    left,right=st.columns(2)
    with left:
        st.subheader("Subject-wise average")
        sub=subject_summary(marks)
        if len(sub): st.plotly_chart(px.bar(sub,x="subject",y="average_percentage",color="average_percentage",
            labels={"average_percentage":"Average (%)","subject":"Subject"}),use_container_width=True)
        else: st.info("Add marks to view subject analysis.")
    with right:
        st.subheader("Monthly attendance trend")
        trend=monthly_attendance(attendance)
        if len(trend): st.plotly_chart(px.line(trend,x="month",y="attendance_percentage",markers=True,
            labels={"attendance_percentage":"Attendance (%)","month":"Month"}),use_container_width=True)
        else: st.info("Add attendance records to view trends.")
    st.subheader("Top 10 students")
    if len(summary):
        st.dataframe(summary.sort_values("average_percentage",ascending=False)[
            ["roll_no","name","average_percentage","attendance_percentage","grade"]].head(10),
            use_container_width=True,hide_index=True)
    st.subheader("Student risk register")
    if len(summary):
        st.dataframe(summary[summary.risk_level!="Low Risk"][[
            "roll_no","name","average_percentage","attendance_percentage","risk_level"]],
            use_container_width=True,hide_index=True)
    st.divider()
    st.subheader("Download class reports")
    a,b=st.columns(2)
    a.download_button("⬇ Download Excel summary",excel_bytes(summary), "student_summary.xlsx",
                      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    b.download_button("⬇ Download PDF report",pdf_bytes("Student Performance & Attendance Report",summary),
                      "class_report.pdf","application/pdf")

else:
    st.title("Import Student Dataset")
    st.write("Upload a CSV or Excel file with at least `roll_no` and `name` columns. Optional columns: course, semester, department, contact.")
    upload=st.file_uploader("Choose CSV or XLSX",type=["csv","xlsx"])
    if upload:
        try:
            df=pd.read_csv(upload) if upload.name.lower().endswith(".csv") else pd.read_excel(upload)
            st.dataframe(df.head(10),use_container_width=True)
            if st.button("Import student records",type="primary"):
                n=import_students(df)
                st.success(f"Imported {n} new student record(s). Existing roll numbers were skipped.")
                st.rerun()
        except Exception as e: st.error(f"Could not read file: {e}")
    st.info("The database is stored locally in data/students.db. Back up this file to preserve your records.")
