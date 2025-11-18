import React, { useState, useEffect, useRef } from "react";
import { FontAwesomeIcon } from "@fortawesome/react-fontawesome";
import {
  faPaperPlane,
  faRobot,
  faPlus,
  faPhone,
  faArrowLeft,
  faArrowUp,
  faUser,
} from "@fortawesome/free-solid-svg-icons";
import Loader from "./Common/Loader";

const API_BASE_URL = "https://backend-health-connect.vercel.app";
const CHATBOT_API_BASE_URL = "http://127.0.0.1:8000"; // Local backend for chatbot endpoints

const HealthAssistant = () => {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState("");
  const [loading, setLoading] = useState(false);
  const [conversationState, setConversationState] = useState("greeting");
  const [userData, setUserData] = useState({
    name: "",
    age: "",
    gender: "",
    symptoms: "",
  });
  const [followUpQuestions, setFollowUpQuestions] = useState([]);
  const [currentQuestionIndex, setCurrentQuestionIndex] = useState(0);
  const [followUpAnswers, setFollowUpAnswers] = useState([]);
  const [medicalReport, setMedicalReport] = useState("");
  const [recommendedDoctors, setRecommendedDoctors] = useState([]);
  const messagesEndRef = useRef(null);

  // Auto-scroll to bottom
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  // Initialize conversation
  useEffect(() => {
    const greetingMessage = {
      type: "ai",
      text: "Hello! I'm your Health Assistant. I'm here to help you understand your symptoms and provide guidance. Let's start by getting to know you a bit better.",
    };
    const nameQuestion = {
      type: "ai",
      text: "What's your name?",
    };
    setMessages([greetingMessage, nameQuestion]);
    setConversationState("collecting_name");
  }, []);

  const addMessage = (type, text, buttons = null, doctors = null) => {
    setMessages((prev) => [...prev, { type, text, buttons, doctors }]);
  };

  const handleSendMessage = async () => {
    if (!inputValue.trim() || loading) return;

    const userMessage = inputValue.trim();
    setInputValue("");
    addMessage("user", userMessage);

    // Handle different conversation states
    switch (conversationState) {
      case "collecting_name":
        setUserData((prev) => ({ ...prev, name: userMessage }));
        addMessage("ai", "Thank you! How old are you?");
        setConversationState("collecting_age");
        break;

      case "collecting_age":
        setUserData((prev) => ({ ...prev, age: userMessage }));
        addMessage("ai", "What's your gender?");
        setConversationState("collecting_gender");
        break;

      case "collecting_gender":
        setUserData((prev) => ({ ...prev, gender: userMessage }));
        addMessage("ai", "Please describe your symptoms.");
        setConversationState("collecting_symptoms");
        break;

      case "collecting_symptoms":
        const updatedUserData = { ...userData, symptoms: userMessage };
        setUserData(updatedUserData);
        await fetchFollowUpQuestions(updatedUserData);
        break;

      case "followup_questions":
        handleFollowUpAnswer(userMessage);
        break;

      default:
        break;
    }
  };

  const fetchFollowUpQuestions = async (data = null) => {
    setLoading(true);
    const dataToUse = data || userData;
    try {
      const response = await fetch(
        `${CHATBOT_API_BASE_URL}/chatbot/followup-questions`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            name: dataToUse.name,
            age: dataToUse.age,
            gender: dataToUse.gender,
            symptoms: dataToUse.symptoms,
          }),
        }
      );

      if (!response.ok) throw new Error("Failed to fetch follow-up questions");

      const data = await response.json();
      const questions = data.follow_up_questions || [];
      setFollowUpQuestions(questions);
      setCurrentQuestionIndex(0);

      if (questions.length > 0) {
        addMessage("ai", questions[0]);
        setConversationState("followup_questions");
      } else {
        await generateReport();
      }
    } catch (error) {
      console.error("Error fetching follow-up questions:", error);
      addMessage(
        "ai",
        "I apologize, but I encountered an error. Please try again later."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleFollowUpAnswer = async (answer) => {
    const currentQuestion = followUpQuestions[currentQuestionIndex];
    const newAnswers = [
      ...followUpAnswers,
      { question: currentQuestion, answer },
    ];
    setFollowUpAnswers(newAnswers);

    if (currentQuestionIndex < followUpQuestions.length - 1) {
      const nextIndex = currentQuestionIndex + 1;
      setCurrentQuestionIndex(nextIndex);
      addMessage("ai", followUpQuestions[nextIndex]);
    } else {
      await generateReport();
    }
  };

  const generateReport = async () => {
    setLoading(true);
    addMessage(
      "ai",
      "Thank you for providing all the information. I'm analyzing your symptoms and generating a medical report..."
    );

    try {
      const response = await fetch(
        `${CHATBOT_API_BASE_URL}/chatbot/generate-report`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            name: userData.name,
            age: userData.age,
            gender: userData.gender,
            symptoms: userData.symptoms,
            follow_up_qa: followUpAnswers.map((qa) => ({
              question: qa.question,
              answer: qa.answer,
            })),
          }),
        }
      );

      if (!response.ok) throw new Error("Failed to generate report");

      const data = await response.json();
      const report = data.report || "";
      setMedicalReport(report);
      addMessage("ai", report);
      setConversationState("report_generated");

      setTimeout(() => {
        addMessage(
          "ai",
          "Would you like a doctor recommendation?",
          [
            { label: "Yes", action: "yes" },
            { label: "No", action: "no" },
          ],
          null
        );
      }, 500);
    } catch (error) {
      console.error("Error generating report:", error);
      addMessage(
        "ai",
        "I apologize, but I encountered an error generating your report. Please try again later."
      );
    } finally {
      setLoading(false);
    }
  };

  const handleDoctorRecommendation = async (choice) => {
    if (choice === "no") {
      addMessage("ai", "Take care! Wishing you good health.");
      setConversationState("completed");
      return;
    }

    setLoading(true);
    addMessage("ai", "Let me find the best doctors for you...");

    try {
      const doctorsResponse = await fetch(`${API_BASE_URL}/doctors`);
      if (!doctorsResponse.ok) throw new Error("Failed to fetch doctors");

      const doctorsData = await doctorsResponse.json();

      const doctorList = doctorsData.map((doctor) => ({
        name: doctor.name,
        speciality: doctor.speciality?.title || doctor.speciality || "General",
      }));

      const recommendationResponse = await fetch(
        `${CHATBOT_API_BASE_URL}/chatbot/recommend-doctors`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
          },
          body: JSON.stringify({
            report: medicalReport,
            doctor_list: doctorList,
          }),
        }
      );

      if (!recommendationResponse.ok)
        throw new Error("Failed to get recommendations");

      const recommendationData = await recommendationResponse.json();
      const recommendation = recommendationData.recommendation || "";

      const recommendedDoctorNames = extractDoctorNames(recommendation);

      const filteredDoctors = doctorsData.filter((doctor) =>
        recommendedDoctorNames.some((name) =>
          doctor.name.toLowerCase().includes(name.toLowerCase())
        )
      );

      setRecommendedDoctors(
        filteredDoctors.length > 0 ? filteredDoctors : doctorsData.slice(0, 3)
      );

      addMessage("ai", recommendation);

      if (filteredDoctors.length > 0 || doctorsData.length > 0) {
        const doctorsToShow =
          filteredDoctors.length > 0
            ? filteredDoctors
            : doctorsData.slice(0, 3);

        const doctorsMessage = formatDoctorsMessage(doctorsToShow);
        addMessage("ai", doctorsMessage, null, doctorsToShow);
      } else {
        addMessage("ai", "No doctors are available at the moment.");
      }
    } catch (error) {
      console.error("Error getting doctor recommendations:", error);
      addMessage(
        "ai",
        "I apologize, but I encountered an error finding doctors. Please try again later."
      );
    } finally {
      setLoading(false);
      setConversationState("completed");
    }
  };

  const extractDoctorNames = (text) => {
    const doctorPattern = /Dr\.?\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)/g;
    const matches = [];
    let match;
    while ((match = doctorPattern.exec(text)) !== null) {
      matches.push(match[1] || match[0]);
    }
    return matches;
  };

  const formatDoctorsMessage = (doctors) => {
    if (doctors.length === 0) return "No doctors available at the moment.";
    return "Here are the recommended doctors for you:";
  };

  const handleKeyPress = (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSendMessage();
    }
  };

  return (
    <div className="h-screen bg-white flex items-center justify-center overflow-hidden">
      {/* Chat Container */}
      <div className="flex flex-col max-w-md w-full h-[600px] max-h-[600px] bg-white shadow-lg rounded-lg overflow-hidden">
        {/* Header */}
        <div className="bg-white border-b border-gray-200 px-4 py-3 flex items-center justify-between flex-shrink-0">
          <div className="flex items-center space-x-3">
            <h1 className="text-lg font-semibold text-red-500">
              Health Assistant
            </h1>
          </div>
          <button className="text-blue-600 hover:text-gray-900 transition">
            <FontAwesomeIcon icon={faPhone} className="text-lg" />
          </button>
        </div>

        {/* MESSAGES AREA — FIXED HEIGHT WITH SCROLL */}
        <div className="overflow-y-auto overflow-x-hidden px-4 py-4 bg-white space-y-4 h-[460px]">
          {messages.map((message, index) => (
            <div
              key={index}
              className={`flex items-start ${
                message.type === "user"
                  ? "justify-end flex-row-reverse"
                  : "justify-start"
              } animate-fadeIn`}
            >
              <div className="flex items-center justify-center flex-shrink-0 mr-2">
                {message.type === "ai" ? (
                  <FontAwesomeIcon
                    icon={faRobot}
                    className="text-blue-500 text-sm"
                  />
                ) : (
                  <FontAwesomeIcon
                    icon={faUser}
                    className="text-blue-500 text-sm"
                  />
                )}
              </div>

              <div
                className={`max-w-[75%] rounded-xl px-4 py-3 ${
                  message.type === "user"
                    ? "bg-blue-500 text-white rounded-tr-sm"
                    : "bg-gray-200 text-gray-900 rounded-tl-sm"
                }`}
              >
                {message.type === "ai" && message.buttons ? (
                  <div>
                    <p className="mb-3 text-sm">{message.text}</p>
                    <div className="flex flex-col gap-2">
                      <button
                        onClick={() => handleDoctorRecommendation("yes")}
                        className="bg-gray-300 hover:bg-gray-400 text-gray-800 px-5 py-2.5 rounded-lg text-sm font-medium transition"
                      >
                        Yes
                      </button>
                      <button
                        onClick={() => handleDoctorRecommendation("no")}
                        className="bg-gray-300 hover:bg-gray-400 text-gray-800 px-5 py-2.5 rounded-lg text-sm font-medium transition"
                      >
                        No
                      </button>
                    </div>
                  </div>
                ) : message.type === "ai" && message.doctors ? (
                  <div>
                    <p className="mb-3 text-sm">{message.text}</p>
                    <div className="space-y-2 mt-3">
                      {message.doctors.map((doctor, idx) => (
                        <div
                          key={idx}
                          className="bg-white border border-gray-300 rounded-lg p-3"
                        >
                          <div className="flex items-center justify-between mb-1">
                            <h3 className="font-semibold text-sm text-gray-800">
                              {doctor.name}
                            </h3>
                            <span
                              className={`px-2 py-0.5 rounded text-xs ${
                                doctor.available
                                  ? "bg-gray-200 text-gray-700"
                                  : "bg-gray-300 text-gray-700"
                              }`}
                            >
                              {doctor.available ? "Available" : "Not Available"}
                            </span>
                          </div>
                          <p className="text-xs text-gray-600">
                            <span className="font-medium">Specialty:</span>{" "}
                            {doctor.speciality?.title ||
                              doctor.speciality ||
                              "General"}
                          </p>
                          {doctor.experience && (
                            <p className="text-xs text-gray-600">
                              <span className="font-medium">Experience:</span>{" "}
                              {doctor.experience}
                            </p>
                          )}
                          {doctor.fees && (
                            <p className="text-xs text-gray-600">
                              <span className="font-medium">Fee:</span> $
                              {doctor.fees}
                            </p>
                          )}
                        </div>
                      ))}
                    </div>
                  </div>
                ) : (
                  <p className="text-sm leading-relaxed whitespace-pre-wrap">
                    {message.text}
                  </p>
                )}
              </div>
            </div>
          ))}

          {loading && (
            <div className="flex items-start justify-start">
              <div className="flex items-center justify-center flex-shrink-0 mr-2">
                <FontAwesomeIcon
                  icon={faRobot}
                  className="text-blue-500 text-sm"
                />
              </div>
              <div className=" rounded-2xl rounded-tl-sm px-4 py-3">
                <Loader visible={true} height={40} width={40} inline={true} />
              </div>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Area */}
        <div className="bg-white border-t border-gray-200 px-4 py-3 flex-shrink-0">
          <div className="flex items-center space-x-3">
            <input
              type="text"
              value={inputValue}
              onChange={(e) => setInputValue(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Type a message"
              className="flex-1 bg-gray-100 border-0 rounded-full px-4 py-4 w-full focus:outline-none focus:ring-2 focus:ring-gray-300 text-sm text-gray-900 placeholder-gray-500"
              disabled={loading || conversationState === "completed"}
            />
            <button
              onClick={handleSendMessage}
              disabled={
                loading ||
                !inputValue.trim() ||
                conversationState === "completed"
              }
              className="flex items-center justify-center disabled:opacity-50 disabled:cursor-not-allowed hover:bg-gray-300 transition"
            >
              <FontAwesomeIcon
                icon={faArrowUp}
                className="text-blue-600 text-xl ml-10"
              />
            </button>
          </div>
        </div>
      </div>
    </div>
  );
};

export default HealthAssistant;
