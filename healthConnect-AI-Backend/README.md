# Health Connect AI Backend

Backend API for Health Connect AI with Chatbot functionality using FastAPI, LangChain, and Google Gemini.

## Features

- **Medical Intake Chatbot**: Generate follow-up questions based on patient information
- **Medical Report Generation**: Create personalized health reports based on patient symptoms and Q&A
- **Doctor Recommendations**: AI-powered doctor recommendations based on medical reports
- **RESTful API**: Clean, documented API endpoints with FastAPI

## Setup

### Prerequisites

- Python 3.12+
- Google Gemini API Key (Get from [Google AI Studio](https://makersuite.google.com/app/apikey))

### Installation

1. Clone the repository and navigate to the backend directory:
```bash
cd healthConnect-AI-Backend
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file in the backend directory:
```bash
GOOGLE_API_KEY=your_google_api_key_here
```

4. Run the server:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload
```

The API will be available at `http://127.0.0.1:8000`

## API Endpoints

### Health Check
- `GET /` - Welcome message
- `GET /health` - Health check endpoint

### Chatbot Endpoints (Sequential Flow)

The chatbot follows a 4-step sequential flow:

#### STEP 1: Generate Follow-up Questions
**POST** `/chatbot/followup-questions`

Generate 5 follow-up questions based on patient information. This is the first step in the chatbot flow.

**Request Body:**
```json
{
  "name": "John Doe",
  "age": "30",
  "gender": "Male",
  "symptoms": "Headache and fever"
}
```

**Response:**
```json
{
  "follow_up_questions": [
    "How long have you been experiencing these symptoms?",
    "What is the severity of your headache on a scale of 1-10?",
    "Do you have any other symptoms besides headache and fever?",
    "Have you taken any medication for these symptoms?",
    "Are you experiencing any nausea or vomiting?"
  ]
}
```

---

#### STEP 2: Generate Medical Report
**POST** `/chatbot/generate-report`

After getting follow-up questions from Step 1, send all questions and answers to generate a personalized medical report.

**Request Body:**
```json
{
  "name": "John Doe",
  "age": "30",
  "gender": "Male",
  "symptoms": "Headache and fever",
  "follow_up_qa": [
    {
      "question": "How long have you been experiencing these symptoms?",
      "answer": "2 days"
    },
    {
      "question": "What is the severity of your headache on a scale of 1-10?",
      "answer": "7 out of 10"
    },
    {
      "question": "Do you have any other symptoms besides headache and fever?",
      "answer": "Slight body ache"
    },
    {
      "question": "Have you taken any medication for these symptoms?",
      "answer": "Yes, I took paracetamol"
    },
    {
      "question": "Are you experiencing any nausea or vomiting?",
      "answer": "No"
    }
  ]
}
```

**Response:**
```json
{
  "report": "---\n**Summary:** ...\n**Possible Causes:** ...\n**Next Steps:** ...\n---"
}
```

---

#### STEP 3: Fetch and Filter Doctors
**POST** `/chatbot/filter-doctors`

Fetch doctors from the API and filter them by name and/or specialization. If no filters are provided, returns all doctors.

**Request Body:**
```json
{
  "name": "John",  // Optional: Filter by doctor name (partial match)
  "specialization": "Cardiology"  // Optional: Filter by specialization (exact match)
}
```

**Response:**
```json
{
  "doctors": [
    {
      "id": 1,
      "name": "Dr. Richard James",
      "speciality": "Cardiology",
      "degree": "MBBS",
      "experience": "4 Years",
      "available": true,
      "fees": 50
    }
  ],
  "count": 1
}
```

---

#### STEP 4: Recommend Doctors Based on Report
**POST** `/chatbot/recommend-doctors`

Get AI-powered doctor recommendations based on the medical report (from Step 2) and filtered doctors list (from Step 3).

**Request Body:**
```json
{
  "report": "Generated medical report from Step 2...",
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
```

**Response:**
```json
{
  "recommendation": "Based on your symptoms and medical history, I recommend Dr. Richard James (Cardiology) because..."
}
```

## API Documentation

Once the server is running, you can access:
- **Swagger UI**: `http://127.0.0.1:8000/docs`
- **ReDoc**: `http://127.0.0.1:8000/redoc`

## Environment Variables

- `GOOGLE_API_KEY`: Your Google Gemini API key (required)

## Project Structure

```
healthConnect-AI-Backend/
├── main.py                 # FastAPI application and endpoints
├── chatbot_service.py       # Chatbot service with LangChain integration
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (create this)
└── README.md              # This file
```

## Error Handling

All endpoints include proper error handling and return appropriate HTTP status codes:
- `200`: Success
- `500`: Server error (with error details in response)

## CORS

CORS is enabled for all origins. In production, update the `allow_origins` in `main.py` to specific frontend URLs.

## License

MIT

