/**
 * FILE: static/js/websocket.js — The Frontend WebSocket Client
 * =============================================================
 * This file opens a WebSocket connection to our FastAPI server
 * and listens for agent events to display in the log.
 *
 * This is the JAVASCRIPT side of the phone call.
 * Python (backend) is on one end, this browser script is on the other.
 */

const status = document.getElementById("status");

// Open the WebSocket connection to our FastAPI server
const ws = new WebSocket("ws://localhost:8000/ws");

// Fires when the connection is successfully established
ws.onopen = () => {
    status.textContent = "🟢 Connected to Pixel Research Agent!";
    console.log("WebSocket connection established.");
};

// Fires every time the Python backend sends a message
ws.onmessage = (event) => {
    const data = JSON.parse(event.data);

    if (data.type === "report_ready") {
        window.game.events.emit("spawnPaper", data.content);
    } else {
        window.game.events.emit("agentMessage", data);
    }


    // =====================================================================
    // GAP 17: The Event Bus Bridge
    // =====================================================================
    // We are no longer printing text to a <div>.
    // Instead, we must emit a Global Event into the Phaser Engine so the 
    // characters inside the video game can react to Python's message.
    // 
    // In game.js, you created a global object called `game`.
    // It has a built-in event bus located at `window.game.events`.
    //
    // YOUR ASSIGNMENT:
    // 1. Delete the old `addLog()` code inside this function if any exists.
    // 2. Call the emit() function on the game's event bus.
    // 3. The first argument to emit() is the event name string: "agentMessage"
    // 4. The second argument is the raw `data` object you just parsed.
    //
    // Example: window.game.events.emit("eventName", payload);
    //
    // --- FILL IN GAP 17 BELOW ---


    // --- Stop filling in GAP 17 ---
    // =====================================================================
};

// Fires if the connection drops
ws.onclose = () => {
    status.textContent = "🔴 Disconnected from server.";
    status.style.color = "#ff4444";
    console.error("Connection closed.");
};

// Fires if a connection error occurs
ws.onerror = (error) => {
    console.error("WebSocket error. Is the server running?");
};

// Called by the button click in index.html
function sendTopic() {
    const input = document.getElementById("topicInput");
    const topic = input.value.trim();
    if (!topic) return;
    if (ws.readyState !== WebSocket.OPEN) {
        console.error("Not connected! Start the server first.");
        return;
    }
    console.log(`Sending topic: "${topic}"`);
    ws.send(JSON.stringify({ topic: topic }));
    input.value = "";
}

// Allow pressing Enter to submit
document.getElementById("topicInput").addEventListener("keydown", (e) => {
    if (e.key === "Enter") sendTopic();
});
