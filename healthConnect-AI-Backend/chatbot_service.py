"""
Chatbot Service for Health Connect AI
Handles medical intake, report generation, and doctor recommendations using LangChain and Google Gemini
"""

import os
import requests
from typing import List, Dict, Optional
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate, SystemMessagePromptTemplate, HumanMessagePromptTemplate
from langchain_core.output_parsers import StrOutputParser, JsonOutputParser


class ChatbotService:
    """Service class for handling chatbot operations"""
    
    def __init__(self):
        """Initialize the chatbot service with API key from environment"""
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable is not set")
        
        self.llm = ChatGoogleGenerativeAI(
            model="gemini-2.5-flash",
            google_api_key=api_key
        )
        
        # Initialize chains
        self._setup_followup_chain()
        self._setup_report_chain()
        self._setup_doctor_recommendation_chain()
    
    def _setup_followup_chain(self):
        """Setup the follow-up questions chain"""
        followup_prompt = ChatPromptTemplate.from_template("""
You are a helpful medical intake assistant.
Based on the user's name, age, gender, and symptoms,
ask exactly 5 relevant follow-up questions to understand the user's symptoms better.
Keep them short and conversational. Do not give advice or diagnosis.

Return your output in valid JSON format as:
{{
  "follow_up_questions": [
    "question 1",
    "question 2",
    "question 3",
    "question 4",
    "question 5"
  ]
}}

User Info:
Name: {name}
Age: {age}
Gender: {gender}
Symptoms: {symptoms}
""")
        self.followup_chain = followup_prompt | self.llm | JsonOutputParser()
    
    def _setup_report_chain(self):
        """Setup the medical report generation chain"""
        report_prompt = ChatPromptTemplate.from_template("""
You are an experienced and empathetic healthcare professional speaking directly to the patient.
You will receive the patient's details and their answers to follow-up questions.

Your task:
1. Write a short, friendly report summary of the patient's condition — as if you're explaining it to them in simple, caring language.
2. Mention a few *possible causes* (non-diagnostic, phrased as possibilities like "This could be due to...").
3. Suggest what to do next — such as rest, hydration, monitoring symptoms, or seeking medical attention if certain signs appear.
4. Use a calm, reassuring tone. Avoid medical jargon. Never sound alarmist.

Format your response as:

---
**Summary:** ...
**Possible Causes:** ...
**Next Steps:** ...
---

Patient Details:
Name: {name}
Age: {age}
Gender: {gender}
Symptoms: {symptoms}

Follow-up Q&A:
{follow_up_qa}
""")
        self.report_chain = report_prompt | self.llm | StrOutputParser()
    
    def _setup_doctor_recommendation_chain(self):
        """Setup the doctor recommendation chain"""
        doctor_recommendation_prompt = ChatPromptTemplate.from_template("""
You are a helpful and empathetic healthcare assistant.

Based on the following patient report:
{report}

And the list of available doctors:
{doctor_list}

Your task:
1. Recommend the most suitable doctor(s) for the patient based on their symptoms and report details.
2. Provide a short, friendly explanation of why you are suggesting them.
3. End your response by asking politely if the patient would like to book an appointment with one of these doctors.
4. Keep your tone caring, professional, and conversational.

Example ending:
"Would you like me to schedule an appointment with Dr. [Name]?"
""")
        self.doctor_recommendation_chain = doctor_recommendation_prompt | self.llm | StrOutputParser()
    
    def generate_followup_questions(
        self,
        name: str,
        age: str,
        gender: str,
        symptoms: str
    ) -> Dict:
        """
        Generate follow-up questions based on patient information
        
        Args:
            name: Patient's name
            age: Patient's age
            gender: Patient's gender
            symptoms: Patient's main symptoms
            
        Returns:
            Dictionary with follow_up_questions list
        """
        try:
            result = self.followup_chain.invoke({
                "name": name,
                "age": age,
                "gender": gender,
                "symptoms": symptoms
            })
            return result
        except Exception as e:
            raise Exception(f"Error generating follow-up questions: {str(e)}")
    
    def generate_report(
        self,
        name: str,
        age: str,
        gender: str,
        symptoms: str,
        follow_up_qa: str
    ) -> str:
        """
        Generate a medical report based on patient information and Q&A
        
        Args:
            name: Patient's name
            age: Patient's age
            gender: Patient's gender
            symptoms: Patient's main symptoms
            follow_up_qa: Q&A pairs from follow-up questions
            
        Returns:
            Medical report as string
        """
        try:
            report = self.report_chain.invoke({
                "name": name,
                "age": age,
                "gender": gender,
                "symptoms": symptoms,
                "follow_up_qa": follow_up_qa
            })
            return report
        except Exception as e:
            raise Exception(f"Error generating report: {str(e)}")
    
    def recommend_doctors(
        self,
        report: str,
        doctor_list: List[Dict]
    ) -> str:
        """
        Recommend doctors based on the medical report
        
        Args:
            report: Generated medical report
            doctor_list: List of doctors (required). Format: [{"name": "...", "speciality": "..."}]
            
        Returns:
            Doctor recommendation as string
        """
        try:
            if not doctor_list:
                raise ValueError("doctor_list cannot be empty")
            
            # Format doctor list for prompt
            formatted_doctors = "\n".join([
                f"- {doc.get('name', 'Unknown')} ({doc.get('speciality', 'Unknown')})"
                for doc in doctor_list
            ])
            
            recommendation = self.doctor_recommendation_chain.invoke({
                "report": report,
                "doctor_list": formatted_doctors
            })
            return recommendation
        except Exception as e:
            raise Exception(f"Error generating doctor recommendation: {str(e)}")


# Singleton instance
_chatbot_service: Optional[ChatbotService] = None


def get_chatbot_service() -> ChatbotService:
    """Get or create the chatbot service instance"""
    global _chatbot_service
    if _chatbot_service is None:
        _chatbot_service = ChatbotService()
    return _chatbot_service

