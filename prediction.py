"""Machine-learning risk estimation using available student summary features."""
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score

def train_risk_model(summary):
    data=summary.copy()
    if len(data)<8:
        return None, None, "At least 8 students with records are needed for a model."
    data=data.dropna(subset=["attendance_percentage","average_percentage"])
    # Transparent rule-derived labels provide a reproducible teaching example.
    data["label"]=((data["attendance_percentage"]<75)|(data["average_percentage"]<40)).astype(int)
    X=data[["attendance_percentage","average_percentage"]]
    y=data["label"]
    if y.nunique()<2:
        return None, None, "The current dataset contains only one risk class; add varied records."
    model=RandomForestClassifier(n_estimators=150,random_state=42,class_weight="balanced")
    X_train,X_test,y_train,y_test=train_test_split(X,y,test_size=.25,random_state=42,stratify=y)
    model.fit(X_train,y_train)
    accuracy=accuracy_score(y_test,model.predict(X_test))
    model.fit(X,y)
    return model, accuracy, None

def predict_risk(model, summary):
    result=summary.copy()
    if model is None:
        result["predicted_risk"]="Not available"
        return result
    result["predicted_risk"]=model.predict(result[["attendance_percentage","average_percentage"]])
    result["predicted_risk"]=result["predicted_risk"].map({1:"At Risk",0:"Not At Risk"})
    result["risk_probability"]=model.predict_proba(result[["attendance_percentage","average_percentage"]])[:,1]
    return result
