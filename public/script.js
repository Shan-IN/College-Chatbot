document.addEventListener("DOMContentLoaded", function () {
    // ======================
    // CHATBOT ELEMENTS
    // ======================
    const chatbotToggler = document.querySelector(".chatbot-toggler");
    const chatbot = document.querySelector(".chatbot");
    const closeBtn = document.querySelector(".close-btn");
    const sendBtn = document.getElementById("send-btn");
    const userInput = document.getElementById("user-input");
    const chatBody = document.getElementById("chat-body");
    
    // ======================
    // CERTIFICATE DOWNLOAD ELEMENTS
    // ======================
    const loginForm = document.getElementById("login-form");
    const alumniDashboard = document.getElementById("alumni-dashboard");
    const logoutBtn = document.getElementById("logout-btn");
    
    // ======================
    // SHARED FUNCTIONS
    // ======================
    function toggleChatbot() {
        chatbot.classList.toggle("active");
        if (chatbot.classList.contains("active")) {
            fetchLatestEvent(); // Fetch events only when opening the chatbot
        }
    }

    function appendMessage(sender, text) {
        const messageDiv = document.createElement("div");
        messageDiv.classList.add("message", sender);
        messageDiv.innerHTML = text.replace(/\n/g, "<br>");
        chatBody.appendChild(messageDiv);
        chatBody.scrollTop = chatBody.scrollHeight;
    }

    // ======================
    // EVENT NOTIFICATION SYSTEM
    // ======================
    function fetchLatestEvent() {
        fetch("http://localhost/college_chatbot/backend/get_latest_event.php")
            .then(response => response.json())
            .then(data => {
                if (data.success && data.event) {
                    const eventMessage = `
                        📢 <strong>Latest Event:</strong> ${data.event.title}<br>
                        📝 ${data.event.description}
                    `;
                    appendMessage("bot", eventMessage);
                }
            })
            .catch(error => console.error("Error fetching event:", error));
    }

    // ======================
    // CHATBOT FUNCTIONALITY
    // ======================
    function sendMessageToServer(message) {
        // First show user's message in chat
        appendMessage("user", message);
        userInput.value = ""; // Clear input field

        // Check if this is an event-related query
        if (/event|announcement|update|news|information/i.test(message)) {
            fetch("http://localhost/college_chatbot/backend/get_latest_event.php")
                .then(response => response.json())
                .then(data => {
                    if (data.success && data.event) {
                        const eventMessage = `
                            📢 <strong>Latest Event:</strong> ${data.event.title}<br>
                            📝 ${data.event.description}
                        `;
                        appendMessage("bot", eventMessage);
                    } else {
                        appendMessage("bot", "No latest events available.");
                    }
                })
                .catch(error => {
                    console.error("Error fetching event details:", error);
                    appendMessage("bot", "Sorry, I couldn't fetch event details at the moment.");
                });
            return;
        }

        // Regular chatbot functionality
        fetch("http://127.0.0.1:5000/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                message: message,
                user_id: "default_user",
            }),
        })
        .then((response) => response.json())
        .then((data) => {
            if (data.response) {
                appendMessage("bot", data.response);
            } else if (data.answer) {
                appendMessage("bot", data.answer);
            } else {
                appendMessage("bot", "Sorry, I didn't understand that.");
            }
        })
        .catch((error) => {
            console.error("Error:", error);
            appendMessage("bot", "Sorry, something went wrong. Please try again.");
        });
    }

    // ======================
    // CERTIFICATE DOWNLOAD FUNCTIONALITY
    // ======================
    if (loginForm) {
        loginForm.addEventListener("submit", function(e) {
            e.preventDefault();
            const formData = new FormData(loginForm);
            
            fetch("http://127.0.0.1:5000/alumni_login", {
                method: "POST",
                body: formData
            })
            .then(response => {
                if (response.redirected) {
                    window.location.href = response.url;
                }
                return response.text();
            })
            .catch(error => {
                console.error("Error:", error);
                document.getElementById("login-error").textContent = "Login failed. Please try again.";
            });
        });
    }

    if (logoutBtn) {
        logoutBtn.addEventListener("click", function() {
            fetch("http://127.0.0.1:5000/logout")
            .then(() => {
                window.location.href = "/";
            });
        });
    }

    // ======================
    // EVENT LISTENERS
    // ======================
    // Chatbot events
    chatbotToggler.addEventListener("click", toggleChatbot);
    closeBtn.addEventListener("click", toggleChatbot);

    sendBtn.addEventListener("click", function() {
        const message = userInput.value.trim();
        if (message) sendMessageToServer(message);
    });

    userInput.addEventListener("keypress", function(event) {
        if (event.key === "Enter") {
            const message = userInput.value.trim();
            if (message) sendMessageToServer(message);
        }
    });

    // Initialize with welcome message if chat body exists
    if (chatBody && chatBody.children.length === 0) {
        appendMessage("bot", "Hello! I'm your college assistant. How can I help you today?");
    }
});