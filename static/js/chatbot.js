let chatHistory = [];

document.getElementById("sendBtn").addEventListener("click", sendMessage);
document.getElementById("messageInput").addEventListener("keydown", e => {
    if (e.key === "Enter") sendMessage();
});

async function sendMessage() {
    const input = document.getElementById("messageInput");
    const text = input.value.trim();
    if (!text) return;

    addMessage("user", text);
    chatHistory.push({ role: "user", content: text });
    input.value = "";

    try {
        const resp = await fetch("/shop/chatbot", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                message: text,
                history: chatHistory
            })
        });
        const data = await resp.json();

        addMessage("bot", data.response);
        chatHistory.push({ role: "assistant", content: data.response });
    } catch (e) {
        addMessage("bot", "Serveris nav pieejams.");
    }
}

function addMessage(sender, text) {
    const div = document.createElement("div");
    div.className = sender === "user" ? "user-msg" : "bot-msg";
    div.innerText = text;

    const box = document.getElementById("chatContainer");
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}
