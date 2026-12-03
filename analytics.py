"""Reusable calculations and analytical dataframes."""
import pandas as pd
import numpy as np

def grade(pct):
    if pd.isna(pct): return "N/A"
    if pct >= 90: return "A+"
    if pct >= 80: return "A"
    if pct >= 70: return "B"
    if pct >= 60: return "C"
    if pct >= 40: return "D"
    return "F"

def student_summary(students, marks, attendance):
    if students.empty:
        return pd.DataFrame()
    if marks.empty:
        performance = pd.DataFrame(columns=["id", "average_percentage", "average_marks"])
    else:
        m = marks.copy()
        m["percentage"] = 100 * m["marks"] / m["max_marks"]
        performance = m.groupby("student_id").agg(
            average_percentage=("percentage", "mean"),
            average_marks=("marks", "mean")
        ).reset_index().rename(columns={"student_id": "id"})
    if attendance.empty:
        att = pd.DataFrame(columns=["id", "attendance_percentage", "sessions"])
    else:
        a = attendance[attendance["status"].isin(["Present", "Absent"])].copy()
        att = a.groupby("student_id").agg(
            sessions=("status", "count"),
            present=("status", lambda x: (x == "Present").sum())
        ).reset_index().rename(columns={"student_id": "id"})
        att["attendance_percentage"] = np.where(
            att["sessions"] > 0, 100 * att["present"] / att["sessions"], np.nan
        )
    out = students.merge(performance, on="id", how="left").merge(att, on="id", how="left")
    out["average_percentage"] = out["average_percentage"].fillna(0)
    out["attendance_percentage"] = out["attendance_percentage"].fillna(0)
    out["grade"] = out["average_percentage"].apply(grade)
    out["risk_score"] = (
        (out["attendance_percentage"] < 75).astype(int) +
        (out["average_percentage"] < 40).astype(int)
    )
    out["risk_level"] = out["risk_score"].map({2: "High Risk", 1: "Medium Risk", 0: "Low Risk"})
    return out

def subject_summary(marks):
    if marks.empty: return pd.DataFrame()
    x=marks.copy()
    x["percentage"]=100*x["marks"]/x["max_marks"]
    return x.groupby("subject").agg(average_percentage=("percentage","mean"),
        students=("student_id","nunique")).reset_index().sort_values("average_percentage",ascending=False)

def monthly_attendance(attendance):
    if attendance.empty: return pd.DataFrame()
    x=attendance[attendance["status"].isin(["Present","Absent"])].copy()
    x["month"]=pd.to_datetime(x["attendance_date"]).dt.to_period("M").astype(str)
    return x.groupby("month").apply(lambda g: pd.Series({
        "attendance_percentage":100*(g["status"]=="Present").sum()/len(g)
    }),include_groups=False).reset_index()
