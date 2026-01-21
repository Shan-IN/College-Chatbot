# 🤖 AI-Powered Chatbot for Academic Services

An AI-driven web chatbot designed to automate and streamline academic services for students, staff, and alumni using conversational AI and full-stack web technologies.

---

## 📌 Project Overview

This project was developed as part of my **M.Sc. Artificial Intelligence final year project**.

Educational institutions often rely on manual processes to handle academic queries such as course details, timetables, faculty information, and certificate requests. These processes are time-consuming and inefficient.

To address this, I designed and implemented an **AI-powered academic chatbot** that enables users to access academic services **24/7** through natural language interaction.

---

## 🎯 Problem Statement

* Delays in accessing academic information
* High administrative workload
* Lack of real-time, centralized academic support
* Manual handling of certificates and schedules

---

## 💡 Solution

A **web-based AI chatbot** that:

* Interacts with users in natural language
* Retrieves real-time academic data from databases
* Automates repetitive academic services
* Provides secure workflows for sensitive operations like certificate downloads

---

## ✨ Key Features

* 📚 Course and syllabus information retrieval
* 👨‍🏫 Faculty details and profile access
* 🗓️ Student and staff timetable generation (daily & weekly)
* 📄 Secure alumni certificate download:

  * Transfer Certificate
  * Consolidated Marksheet
  * Provisional Certificate
* 🔐 Multi-step identity verification (Name, Roll No, DOB)
* 👥 Role-based user handling (Student / Staff / Alumni)
* 📢 Event notifications
* 📧 Automated email-based timetable alerts

---

## 🛠️ Technologies Used

### AI / NLP

* **LLaMA (via Ollama)** – Natural Language Understanding & response generation

### Backend

* Python
* Flask (Web Framework)
* RESTful APIs

### Frontend

* HTML
* CSS
* JavaScript

### Database

* MySQL (via XAMPP)

### Additional Tools

* PHPMailer (Email automation)
* Visual Studio Code

---

## 🏗️ System Highlights

* Real-time database-driven responses
* Secure, multi-step workflows for certificate access
* Modular and scalable architecture
* Clean, responsive chatbot UI embedded in a web application

---

## 🔄 System Workflow

1. User sends a query via chatbot UI
2. Flask backend identifies user intent
3. Backend retrieves data from:

   * MySQL (structured queries)
   * LLaMA (natural language queries)
4. Response is returned and displayed in real time
5. Conversation continues seamlessly

---

## 📂 Project Modules

### Frontend Module

* Chatbot pop-up widget
* Responsive UI
* Dynamic message rendering

### Backend Module

* Flask server
* Intent handling
* LLM integration
* Certificate verification logic

### Database Module

* Courses
* Faculty
* Timetables
* Alumni certificates
* Events

---

## 🔐 Certificate Download Flow

1. User selects certificate type
2. Enters personal details
3. Backend verifies credentials
4. Secure download link is generated

---

## 🧪 Testing

The system was functionally tested for:

* Course inquiries
* Faculty information
* Student and staff timetables
* Certificate verification and download
* Event notifications
* Email-based timetable alerts

All core features performed reliably during testing.

---

## 🚀 How to Run the Project Locally

### Prerequisites

* Python 3.x
* XAMPP (MySQL)
* Ollama with LLaMA model
* Git

### Setup Steps

```bash
git clone https://github.com/Shan-IN/College-Chatbot.git
cd ai-powered-academic-chatbot
```

1. Start MySQL using XAMPP
2. Create required databases and tables
3. Install dependencies:

```bash
pip install flask mysql-connector-python flask-cors ollama
```

4. Run the Flask server:

```bash
python app.py
```

5. Open in browser:

```
http://localhost:5000
```

---

## 📈 Learning Outcomes

Through this project, I gained hands-on experience in:

* Conversational AI and LLM integration
* Full-stack web application development
* Database-driven systems
* Secure workflow design
* Solving real-world academic automation problems

---

## 🔮 Future Enhancements

* Voice-based interaction
* Multilingual support
* Mobile application (Android/iOS)
* WhatsApp / Telegram integration
* Admin dashboard
* Calendar synchronization
* Performance scaling and load testing

---

## 👨‍💻 Author

**Shanmuganathan A**
M.Sc Artificial Intelligence
Bharathidasan University

* GitHub: `https://github.com/Shan-IN`
* LinkedIn: `https://www.linkedin.com/in/<your-linkedin>`




