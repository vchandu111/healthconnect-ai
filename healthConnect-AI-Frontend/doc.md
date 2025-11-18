Here is the improved and complete version including your new UI requirements:

---

### **Task: Build a Chatbot-Style Medical Assistant UI**

Using the existing backend endpoints, create a new frontend route that functions like a conversational medical assistant. Add this new route to the **Navbar**.

---

### **Requirements**

---

## **1. New Route + Navbar**

* Create a new route, e.g. **`/health-assistant`**.
* Add it to the Navbar for easy navigation.
* The entire UI should be designed as a **clean, modern chatbot interface**.

---

## **2. Chatbot UI Requirements**

The chat experience should look and feel like a real conversation.

### **Chat Alignment**

* **User messages** → Display on the **right side** (blue or primary-colored bubble).
* **AI messages** → Display on the **left side** (grey or light-colored bubble).
* Maintain a visually appealing bubble layout with rounded corners.
* Auto-scroll to the latest message.

### **Overall Styling**

* Minimalistic, clean, modern UI.
* Maintain good spacing between messages.
* Use subtle animations (e.g., fade-in, typing indicator).
* Add an input box fixed at the bottom for user replies.

---

## **3. Conversation Flow**

---

### **Step 1: Greeting + Basic User Details**

Chatbot should initiate the conversation:

1. **Greet the user**.
2. Ask for:

   * **Name**
   * **Age**
   * **Gender**

Collect and store each answer one at a time in state.

---

### **Step 2: Ask for Symptoms**

After collecting personal details:

* Ask the user:
  **“Please describe your symptoms.”**
* Store their response.

---

## **4. Follow-Up Questions**

* Call the **follow-up questions endpoint** using the symptom data.
* Backend returns a list of follow-up questions.
* Show **one question at a time** in the chatbot UI (left side).
* User answers one by one (right side).
* Store all question-answer pairs in the frontend.

---

## **5. Generate the Medical Report**

After all follow-up Q&A is completed:

* Call the **report endpoint**.
* Display the generated medical report as an AI response on the **left**.
* Keep the formatting clean and readable.

---

## **6. Doctor Recommendation Flow**

After showing the report:

Ask:

> **“Would you like a doctor recommendation?”**

Show two clickable options:

* **Yes**
* **No**

### **If user selects YES:**

1. Fetch doctor list from the doctor endpoint.
2. Call the **doctor recommendation endpoint** with collected data.
3. Display recommended doctors in the chat UI:

   * Doctor name
   * Specialty
   * Experience
   * Consultation fee
   * Status (Available / Not Available)

### **If user selects NO:**

Display:

> **“Take care! Wishing you good health.”**

---

## **7. Additional Notes**

* Maintain full chat history for the entire conversation.
* Smooth scroll to bottom after every message.
* Ensure all steps feel natural, conversational, and user-friendly.
* UI should look polished and professional.
* Maintain proper loading states and loading indicators

---


