import streamlit as st
import plotly.express as px
from database import init_db,get_students,query_df
from analytics import student_summary
from prediction import train_risk_model,predict_risk
init_db()
st.title("🤖 Predictive Analytics")
students=get_students()
marks=query_df("""SELECT m.*,s.name AS subject FROM marks m
 JOIN subjects s ON s.id=m.subject_id JOIN students st ON st.id=m.student_id""")
attendance=query_df("SELECT * FROM attendance")
summary=student_summary(students,marks,attendance)
if summary.empty: st.info("Add student, attendance and marks data first.")
else:
    st.warning("Model outputs are estimates for educational demonstration, not guaranteed academic outcomes. Training labels are derived from the 75% attendance / 40% marks risk rules.")
    model,accuracy,error=train_risk_model(summary)
    if error: st.info(error)
    else:
        st.metric("Holdout model accuracy",f"{accuracy:.1%}")
        predictions=predict_risk(model,summary)
        st.dataframe(predictions[["roll_no","name","attendance_percentage","average_percentage","predicted_risk","risk_probability"]],
            hide_index=True,use_container_width=True)
        st.plotly_chart(px.scatter(predictions,x="attendance_percentage",y="average_percentage",
            color="predicted_risk",size="risk_probability",hover_name="name",
            labels={"attendance_percentage":"Attendance (%)","average_percentage":"Average marks (%)"}),
            use_container_width=True)
        st.caption("Accuracy is measured against rule-generated labels in this sample dataset; it is not evidence of real-world predictive validity.")
