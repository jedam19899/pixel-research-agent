/**
 * FILE: static/js/game.js — The Phaser.js Game Engine
 * ====================================================
 * Welcome to the Infinite Loop.
 * 
 * Unlike standard HTML/CSS which is static DOM placement, a game engine 
 * is governed by physics and rendering loops. Phaser draws pixels to a <canvas>
 * exactly 60 times every second.
 * 
 * To manage this, Phaser relies on three Core Lifecycle functions:
 * 1. preload() -> Runs ONCE before the game starts. Used to load heavy assets (images, audio) into RAM.
 * 2. create()  -> Runs ONCE after preload is finished. Used to place objects onto the screen at Frame 0.
 * 3. update()  -> Runs 60 TIMES A SECOND forever. Used to check logic (did the player move? Did an API message arrive?).
 */

// =====================================================================
// GAP 16: The Phaser Configuration Object
// =====================================================================
// Before we write the loop, we must configure the Universe itself.
// We need to tell Phaser how big the canvas is, where to inject it into the HTML,
// and what functions to use for the loop.
//
// 1. Set `type` to Phaser.AUTO 
// 2. Set `width` to 800 and `height` to 600
// 3. Set `parent` to 'game-container' (This is the div you just made in index.html!)
// 4. Set `pixelArt` to true (This prevents our retro assets from looking blurry)
//
// --- FILL IN GAP 16 BELOW ---

const config = {
    type: Phaser.AUTO,
    width: 800,
    height: 600,
    parent: 'game-container',
    pixelArt: true,

    // We bind our 3 lifecycle functions to the engine here:
    scene: {
        preload: preload,
        create: create,
        update: update
    }
};

// This boots the universe!
window.game = new Phaser.Game(config);

// --- Stop filling in GAP 16 ---

// =====================================================================


function preload() {
    // Tell Phaser to load our background image from the hard drive into RAM.
    // We give it a key "office_bg" so we can refer to it later.
    this.load.image("office_bg", "/static/assets/lab_background.png");

    // Load the character sprite into RAM
    this.load.image("scientist", "/static/assets/scientist.png");
}

function create() {
    // The screen is 800x600. The coordinates (0,0) are the TOP LEFT corner.
    // We want to place our background image.
    // In Phaser, if you place an image at (400, 300), you are placing its *center*
    // perfectly in the middle of the 800x600 screen.

    this.add.image(400, 300, "office_bg");

    // =====================================================================
    // GAP 19: Spawning the Agents
    // =====================================================================
    // Now that the AgentSprite blueprint exists in `agents.js`, we need to 
    // actually use it to place characters into our universe at Frame 0!
    //
    // YOUR ASSIGNMENT:
    // 1. Create a global object to hold our agents so we can talk to them later.
    //    `window.agents = {};`
    window.agents = {};
    // 2. Spawn the Researcher agent using the `new AgentSprite(...)` constructor you just wrote!
    //    It requires 6 arguments: (scene, x, y, name, color, spriteKey).
    //    - scene: `this`
    //    - x, y: Use `150, 400` so he sits at the left desk.
    //    - name: `"researcher"`
    //    - color: `"#00bfff"`
    //    - spriteKey: `"scientist"`
    //    Save the result to `window.agents.researcher`.
    window.agents.researcher = new AgentSprite(this, 150, 250, "researcher", "#00bfff", "scientist");
    // 3. Do the exact same thing for the Writer (x: 400, y: 400, name: "writer", color: "#ff69b4")
    //    and the Judge (x: 650, y: 400, name: "judge", color: "#ffd700").
    window.agents.writer = new AgentSprite(this, 400, 250, "writer", "#ff69b4", "scientist");
    window.agents.judge = new AgentSprite(this, 650, 250, "judge", "#ffd700", "scientist");
    // --- FILL IN GAP 19 BELOW ---


    // --- Stop filling in GAP 19 ---
    // =====================================================================

    // =====================================================================
    // GAP 20: The Grand Finale (Event Listener)
    // =====================================================================
    // The sprites exist. The WebSocket is emitting messages to the Event Bus.
    // But right now, no one is listening!
    // 
    // YOUR ASSIGNMENT:
    // 1. Tell Phaser to listen for the "agentMessage" event.
    window.game.events.on("agentMessage", (data) => {
        const speakingAgent = window.agents[data.agent];
        if (speakingAgent) { speakingAgent.speak(data.message); }
    });

    // =====================================================================
    // GAP 25: The Clickable Paper Sprite
    // =====================================================================
    window.game.events.on("spawnPaper", (reportText) => {
        // 1. Create the paper at coordinates (620, 240) which is the Judge's desk
        const paper = this.add.text(620, 240, "📄", { fontSize: '40px' });

        // 2. Make it clickable so the engine knows it has a hitbox
        paper.setInteractive();

        // 3. Attach the event listener for the mouse click
        paper.on('pointerdown', () => {
            console.log("Paper clicked! Opening modal.");

            // 4. Access the HTML Modal and inject the report text
            document.getElementById("report-content").innerText = reportText;

            // 5. Make the modal visible
            document.getElementById("report-modal").style.display = "block";
        });
    });

    // Add some test text
    this.add.text(20, 20, "Phaser Engine Online", {
        fontFamily: '"Press Start 2P"',
        fontSize: '16px',
        fill: '#00ff88'
    });
}

function update() {
    // We will leave this blank for now. We aren't moving anything 60 times a second yet!
}
