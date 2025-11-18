import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional, Dict
from dotenv import load_dotenv
from chatbot_service import get_chatbot_service

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Health Connect AI Backend",
    description="Backend API for Health Connect AI with Chatbot functionality",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with specific origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Pydantic models for request/response validation
class PatientInfo(BaseModel):
    name: str
    age: str
    gender: str
    symptoms: str


class FollowUpQAResponse(BaseModel):
    question: str
    answer: str


class GenerateReportRequest(BaseModel):
    name: str
    age: str
    gender: str
    symptoms: str
    follow_up_qa: List[FollowUpQAResponse]


# FilterDoctorsRequest removed - no filtering needed


class DoctorInfo(BaseModel):
    name: str
    speciality: str


class RecommendDoctorsRequest(BaseModel):
    report: str
    doctor_list: List[DoctorInfo]


@app.get("/")
def read_root():
    return {"message": "Hello from healthconnect-ai-backend!"}


@app.get("/health")
def health_check():
    """Health check endpoint"""
    return {"status": "healthy"}


# ============================================
# STEP 1: Generate Follow-up Questions
# ============================================
@app.post("/chatbot/followup-questions")
async def generate_followup_questions(patient_info: PatientInfo):
    """
    STEP 1: Generate follow-up questions based on patient information
    
    This is the first endpoint in the chatbot flow.
    Send patient's basic information to get 5 follow-up questions.
    
    Request body:
    - name: Patient's name
    - age: Patient's age
    - gender: Patient's gender
    - symptoms: Patient's main symptoms
    
    Returns:
    - follow_up_questions: List of 5 follow-up questions
    """
    try:
        chatbot_service = get_chatbot_service()
        result = chatbot_service.generate_followup_questions(
            name=patient_info.name,
            age=patient_info.age,
            gender=patient_info.gender,
            symptoms=patient_info.symptoms
        )
        return result
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating follow-up questions: {str(e)}")


# ============================================
# STEP 2: Generate Report from Q&A
# ============================================
@app.post("/chatbot/generate-report")
async def generate_report(request: GenerateReportRequest):
    """
    STEP 2: Generate a medical report based on patient information and all follow-up Q&A responses
    
    After getting follow-up questions from Step 1, send all questions and answers here.
    This will generate a personalized medical report.
    
    Request body:
    - name: Patient's name
    - age: Patient's age
    - gender: Patient's gender
    - symptoms: Patient's main symptoms
    - follow_up_qa: List of all question-answer pairs from Step 1
    
    Returns:
    - report: Generated medical report with summary, possible causes, and next steps
    """
    try:
        # Format Q&A pairs as string
        qa_text = "\n".join([
            f"Q: {qa.question}\nA: {qa.answer}"
            for qa in request.follow_up_qa
        ])
        
        chatbot_service = get_chatbot_service()
        report = chatbot_service.generate_report(
            name=request.name,
            age=request.age,
            gender=request.gender,
            symptoms=request.symptoms,
            follow_up_qa=qa_text
        )
        return {"report": report}
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating report: {str(e)}")


# ============================================
# STEP 3: Recommend Doctors Based on Report
# ============================================
@app.post("/chatbot/recommend-doctors")
async def recommend_doctors(request: RecommendDoctorsRequest):
    """
    STEP 3: Recommend doctors based on the medical report and available doctors list
    
    After generating the report (Step 2), use this endpoint to get AI-powered doctor recommendations.
    The frontend should fetch doctors from the main API and pass them here.
    
    Request body:
    - report: Generated medical report from Step 2 (string)
    - doctor_list: List of doctors, each with:
      - name: Doctor's name (string, required)
      - speciality: Doctor's specialization (string, required)
    
    Example request:
    {
      "report": "---\n**Summary:** ...\n**Possible Causes:** ...\n**Next Steps:** ...\n---",
      "doctor_list": [
        {
          "name": "Dr. Richard James",
          "speciality": "Cardiology"
        },
        {
          "name": "Dr. Sarah White",
          "speciality": "Urology"
        }
      ]
    }
    
    Returns:
    - recommendation: AI-generated doctor recommendation text explaining which doctor(s) are best suited
    """
    try:
        if not request.doctor_list:
            raise HTTPException(
                status_code=400,
                detail="doctor_list is required. Please provide a list of doctors."
            )
        
        chatbot_service = get_chatbot_service()
        
        # Convert DoctorInfo objects to dictionaries for the service
        doctor_list_dict = [
            {
                "name": doc.name,
                "speciality": doc.speciality
            }
            for doc in request.doctor_list
        ]
        
        recommendation = chatbot_service.recommend_doctors(
            report=request.report,
            doctor_list=doctor_list_dict
        )
        return {"recommendation": recommendation}
    except ValueError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating doctor recommendation: {str(e)}")




if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
