import streamlit as st
from database import init_db,get_students,query_df
from analytics import student_summary
from reports import excel_bytes,pdf_bytes,csv_bytes
init_db()
st.title("📄 Reports & Exports")
students=get_students()
marks=query_df("""SELECT m.*,s.name AS subject FROM marks m
 JOIN subjects s ON s.id=m.subject_id JOIN students st ON st.id=m.student_id""")
attendance=query_df("""SELECT a.*,s.roll_no,s.name FROM attendance a JOIN students s ON s.id=a.student_id""")
summary=student_summary(students,marks,attendance)
st.write("Generate downloadable class-level reports.")
a,b=st.columns(2)
a.download_button("Download student summary (Excel)",excel_bytes(summary),"student_summary.xlsx",
    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",use_container_width=True)
b.download_button("Download class report (PDF)",pdf_bytes("Class Performance Report",summary),
    "class_performance.pdf","application/pdf",use_container_width=True)
st.download_button("Download attendance data (CSV)",csv_bytes(attendance),"attendance_report.csv","text/csv")
if not summary.empty:
    chosen=st.selectbox("Individual student",summary.id,format_func=lambda x:f"{summary.loc[summary.id==x,'roll_no'].iloc[0]} — {summary.loc[summary.id==x,'name'].iloc[0]}")
    one=summary[summary.id==chosen]
    st.download_button("Download individual PDF",pdf_bytes("Individual Student Report",one),
        f"student_{chosen}_report.pdf","application/pdf")
