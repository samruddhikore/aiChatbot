const apiURL = "http://127.0.0.1:5000/chat";

const chatArea = document.getElementById("chatArea");
const chatbox = document.getElementById("chatbox");
const input = document.getElementById("userInput");
const sendBtn = document.getElementById("sendBtn");
const typing = document.getElementById("typing");

sendBtn.onclick = sendMessage;

input.onkeydown = (e) => {
    if (e.key === "Enter") sendMessage();
};

function scrollToBottom() {
    chatArea.scrollTop = chatArea.scrollHeight;
}

function addMessage(sender, text, type) {
    const div = document.createElement("div");
    div.className = `message ${type}`;
    div.innerHTML = `<strong>${sender}</strong><br>${text}`;
    chatbox.insertBefore(div, typing);
    scrollToBottom();
}

async function sendMessage() {
    const text = input.value.trim();
    if (!text) return;

    addMessage("You", text, "user");
    input.value = "";
    sendBtn.disabled = true;

    typing.classList.remove("hidden");
    scrollToBottom();

    try {
        const res = await fetch(apiURL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: text })
        });

        const data = await res.json();

        typing.classList.add("hidden");
        addMessage("ChatBot", data.reply, "bot");

    } catch (err) {
        typing.classList.add("hidden");
        addMessage("ChatBot", "Server error. Please try again later.", "bot");
    }

    sendBtn.disabled = false;
}

function logout() {
    localStorage.clear();
    sessionStorage.clear();
    window.location.href = "signup.html";
}
