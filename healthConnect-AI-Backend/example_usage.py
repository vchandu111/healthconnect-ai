"""
Example usage of Health Connect AI Chatbot APIs
This file demonstrates the sequential flow of the chatbot endpoints
"""

import requests
import json

# Base URL - update this to match your server
BASE_URL = "http://127.0.0.1:8000"


def step1_generate_followup_questions():
    """
    STEP 1: Generate follow-up questions
    Send patient's basic information to get 5 follow-up questions
    """
    print("\n" + "="*60)
    print("STEP 1: Generating Follow-up Questions")
    print("="*60)
    
    url = f"{BASE_URL}/chatbot/followup-questions"
    
    payload = {
        "name": "John Doe",
        "age": "30",
        "gender": "Male",
        "symptoms": "Headache and fever for the past 2 days"
    }
    
    response = requests.post(url, json=payload)
    result = response.json()
    
    print("Response:")
    print(json.dumps(result, indent=2))
    
    return result.get("follow_up_questions", [])


def step2_generate_report(questions_and_answers):
    """
    STEP 2: Generate medical report
    Send all follow-up questions and answers to generate a report
    """
    print("\n" + "="*60)
    print("STEP 2: Generating Medical Report")
    print("="*60)
    
    url = f"{BASE_URL}/chatbot/generate-report"
    
    # Example answers (in real scenario, these come from user input)
    example_answers = [
        "2 days",
        "7 out of 10",
        "Slight body ache",
        "Yes, I took paracetamol",
        "No"
    ]
    
    # Create Q&A pairs
    follow_up_qa = [
        {"question": q, "answer": a}
        for q, a in zip(questions_and_answers, example_answers)
    ]
    
    payload = {
        "name": "John Doe",
        "age": "30",
        "gender": "Male",
        "symptoms": "Headache and fever for the past 2 days",
        "follow_up_qa": follow_up_qa
    }
    
    response = requests.post(url, json=payload)
    result = response.json()
    
    print("Response:")
    print(json.dumps(result, indent=2))
    
    return result.get("report", "")


def step3_recommend_doctors(report, doctors_list):
    """
    STEP 3: Recommend doctors based on report
    Get AI-powered recommendations based on the medical report and doctors list
    Note: Frontend should fetch doctors from the main API and pass them here
    """
    print("\n" + "="*60)
    print("STEP 3: Getting Doctor Recommendations")
    print("="*60)
    
    url = f"{BASE_URL}/chatbot/recommend-doctors"
    
    # Format doctors list for recommendation (only name and speciality needed)
    formatted_doctors = [
        {
            "name": doc.get("name"),
            "speciality": doc.get("speciality")
        }
        for doc in doctors_list
    ]
    
    payload = {
        "report": report,
        "doctor_list": formatted_doctors
    }
    
    response = requests.post(url, json=payload)
    result = response.json()
    
    print("Recommendation:")
    print(result.get("recommendation", ""))
    
    return result.get("recommendation", "")


def complete_flow_example():
    """
    Complete example showing all 4 steps in sequence
    """
    print("\n" + "="*60)
    print("COMPLETE CHATBOT FLOW EXAMPLE")
    print("="*60)
    
    # STEP 1: Generate follow-up questions
    questions = step1_generate_followup_questions()
    
    if not questions:
        print("Error: No questions received")
        return
    
    # STEP 2: Generate report (with example answers)
    report = step2_generate_report(questions)
    
    if not report:
        print("Error: No report generated")
        return
    
    # STEP 3: Get recommendations
    # Note: In real scenario, frontend fetches doctors from main API
    # For this example, we'll use a sample doctors list
    sample_doctors = [
        {"name": "Dr. Richard James", "speciality": "Cardiology"},
        {"name": "Dr. Sarah White", "speciality": "Urology"},
        {"name": "Dr. Emma Brown", "speciality": "Dental Care"}
    ]
    
    recommendation = step3_recommend_doctors(report, sample_doctors)
    
    print("\n" + "="*60)
    print("Flow completed successfully!")
    print("="*60)


if __name__ == "__main__":
    # Run the complete flow
    complete_flow_example()
    
    # Or run individual steps:
    # questions = step1_generate_followup_questions()
    # report = step2_generate_report(questions)
    # doctors = [{"name": "...", "speciality": "..."}]  # Fetch from main API
    # recommendation = step3_recommend_doctors(report, doctors)
