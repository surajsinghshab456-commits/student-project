import streamlit as st
from database import init_db,get_students,add_student,update_student,delete_student
init_db()
st.title("👥 Student Management")
df=get_students()
with st.expander("➕ Add student",expanded=False):
    with st.form("add_student"):
        a,b=st.columns(2)
        roll=a.text_input("Roll number*")
        name=b.text_input("Full name*")
        course=a.text_input("Course","BBA")
        semester=b.number_input("Semester",1,12,3)
        department=a.text_input("Department","Management")
        contact=b.text_input("Contact")
        submitted=st.form_submit_button("Save student")
        if submitted:
            if not roll.strip() or not name.strip(): st.error("Roll number and name are required.")
            else:
                try: add_student(roll,name,course,semester,department,contact); st.success("Student added."); st.rerun()
                except Exception as e: st.error(f"Could not add student: {e}")
st.subheader("Student directory")
search=st.text_input("Search by name or roll number")
view=df[df.apply(lambda r: search.lower() in (str(r["name"])+str(r["roll_no"])).lower(),axis=1)] if search else df
st.dataframe(view,hide_index=True,use_container_width=True)
if not df.empty:
    ids=df.id.tolist()
    selected=st.selectbox("Select a student to edit or delete",ids,format_func=lambda x:f"{df.loc[df.id==x,'roll_no'].iloc[0]} — {df.loc[df.id==x,'name'].iloc[0]}")
    row=df[df.id==selected].iloc[0]
    with st.form("edit_student"):
        a,b=st.columns(2)
        roll=a.text_input("Roll number",row.roll_no)
        name=b.text_input("Name",row["name"])
        course=a.text_input("Course",row.course)
        semester=b.number_input("Semester",1,12,int(row.semester))
        department=a.text_input("Department",row.department)
        contact=b.text_input("Contact",row.contact or "")
        x,y=st.columns(2)
        save=x.form_submit_button("Update student")
        remove=y.form_submit_button("Delete student")
        if save:
            try: update_student(selected,roll,name,course,semester,department,contact); st.success("Updated."); st.rerun()
            except Exception as e: st.error(str(e))
        if remove:
            delete_student(selected); st.warning("Student and linked records deleted."); st.rerun()
