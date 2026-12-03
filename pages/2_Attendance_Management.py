import streamlit as st
import pandas as pd
import plotly.express as px
from datetime import date
from database import init_db,get_students,save_attendance,query_df
init_db()
st.title("📅 Attendance Management")
students=get_students()
if students.empty: st.warning("Add students first.")
else:
    with st.form("attendance_form"):
        d=st.date_input("Attendance date",date.today())
        student=st.selectbox("Student",students.id,format_func=lambda x:f"{students.loc[students.id==x,'roll_no'].iloc[0]} — {students.loc[students.id==x,'name'].iloc[0]}")
        status=st.selectbox("Status",["Present","Absent","Leave"])
        submitted=st.form_submit_button("Save attendance")
        if submitted:
            try: save_attendance(student,d.isoformat(),status); st.success("Attendance saved."); st.rerun()
            except Exception as e: st.error(str(e))
    att=query_df("""SELECT s.roll_no,s.name,a.attendance_date,a.status FROM attendance a
        JOIN students s ON s.id=a.student_id ORDER BY a.attendance_date DESC""")
    if not att.empty:
        counted=att[att.status.isin(["Present","Absent"])]
        totals=counted.groupby(["roll_no","name"]).agg(sessions=("status","count"),
            present=("status",lambda x:(x=="Present").sum())).reset_index()
        totals["attendance_percentage"]=100*totals.present/totals.sessions
        st.subheader("Attendance percentage")
        st.dataframe(totals.sort_values("attendance_percentage"),hide_index=True,use_container_width=True)
        st.plotly_chart(px.bar(totals,x="name",y="attendance_percentage",color="attendance_percentage",
            labels={"name":"Student","attendance_percentage":"Attendance (%)"}),use_container_width=True)
        st.subheader("Attendance log")
        st.dataframe(att,hide_index=True,use_container_width=True)
        st.download_button("Download attendance CSV",att.to_csv(index=False).encode(), "attendance.csv","text/csv")
