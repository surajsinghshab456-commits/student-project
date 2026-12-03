import streamlit as st
import plotly.express as px
from database import init_db,get_students,query_df,save_mark
init_db()
st.title("📈 Academic Performance Analysis")
students=get_students()
subjects=query_df("SELECT name FROM subjects ORDER BY name")
with st.expander("➕ Enter or update marks"):
    if students.empty: st.warning("Add students first.")
    else:
        with st.form("marks_form"):
            sid=st.selectbox("Student",students.id,format_func=lambda x:f"{students.loc[students.id==x,'roll_no'].iloc[0]} — {students.loc[students.id==x,'name'].iloc[0]}")
            subject=st.text_input("Subject", "Business Analytics")
            exam=st.text_input("Exam name","Mid-term")
            a,b=st.columns(2)
            marks=a.number_input("Marks obtained",0.0,1000.0,75.0)
            maximum=b.number_input("Maximum marks",1.0,1000.0,100.0)
            exam_date=st.date_input("Exam date")
            if st.form_submit_button("Save marks"):
                if marks>maximum: st.error("Marks cannot exceed maximum marks.")
                else:
                    try: save_mark(sid,subject,exam,marks,maximum,exam_date.isoformat()); st.success("Marks saved."); st.rerun()
                    except Exception as e: st.error(str(e))
data=query_df("""SELECT st.roll_no,st.name AS student,m.exam_name,m.exam_date,s.name AS subject,
    m.marks,m.max_marks,100.0*m.marks/m.max_marks AS percentage
    FROM marks m JOIN students st ON st.id=m.student_id JOIN subjects s ON s.id=m.subject_id""")
if data.empty: st.info("No marks recorded yet.")
else:
    st.subheader("Marks register")
    st.dataframe(data,hide_index=True,use_container_width=True)
    st.plotly_chart(px.bar(data,x="name",y="percentage",color="subject",barmode="group",
        labels={"name":"Student","percentage":"Marks (%)"}),use_container_width=True)
    st.subheader("Subject-wise performance")
    sub=data.groupby("subject",as_index=False).percentage.mean()
    st.plotly_chart(px.bar(sub,x="subject",y="percentage",labels={"percentage":"Average (%)"}),use_container_width=True)
    st.download_button("Download marks CSV",data.to_csv(index=False).encode(),"marks.csv","text/csv")
