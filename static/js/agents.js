/**
 * FILE: static/js/agents.js — The Sprite Object Classes
 * =======================================================
 * 
 * In python, you built the `BaseAgent` class to give all your AI agents 
 * a shared set of rules. We are doing the exact same thing here in Javascript 
 * using Object-Oriented Programming (OOP), but for their VISUAL bodies.
 * 
 * Every character in our game is an `AgentSprite`. 
 * It manages:
 * 1. The visual pixel art graphic (the body)
 * 2. The physical coordinates (X, Y)
 * 3. A text bubble graphic that hovers exactly above their head
 * 4. The actual text inside the bubble
 */

class AgentSprite {

    // =====================================================================
    // GAP 18: The Object Constructor
    // =====================================================================
    // The constructor is the Javascript equivalent of Python's `__init__`.
    // It runs the exact moment we spawn the character into the game.
    //
    // YOUR ASSIGNMENT:
    // 1. We passed in `x` and `y` coordinates. 
    //    Use `scene.add.image(x, y, spriteKey)` to draw the character's body
    //    and save it to `this.body`.
    //
    // 2. We need a speech bubble background! 
    //    Use `scene.add.rectangle(x, y - 60, 200, 50, 0x000000)` to draw a black box
    //    hovering 60 pixels above their head. Save it to `this.bubbleBg`.
    //
    // 3. We need text!
    //    Use `scene.add.text(x, y - 60, "...", { fontFamily: '"Press Start 2P"', fontSize: '10px', fill: '#00ff88', wordWrap: { width: 180 } })`
    //    Save it to `this.bubbleText`.
    //    Set `this.bubbleText.setOrigin(0.5)` to center the text exactly.
    //
    // --- FILL IN GAP 18 BELOW ---
    constructor(scene, x, y, name, color, spriteKey) {
        this.scene = scene;
        this.name = name;
        this.color = color;

        // -> Create this.body here (Requirement 1)
        this.body = scene.add.image(x, y, spriteKey);
        this.body.setScale(0.15); // The AI generated image was massive! Scale it down 15%

        // -> Create this.bubbleBg here (Requirement 2)
        // -> Set this.bubbleBg.setAlpha(0.8) to make it slightly transparent!
        this.bubbleBg = scene.add.rectangle(x, y - 60, 200, 50, 0x000000);
        this.bubbleBg.setAlpha(0.8);
        // -> Create this.bubbleText here (Requirement 3)
        // -> Set this.bubbleText.setOrigin(0.5)
        this.bubbleText = scene.add.text(x, y - 60, "...", { fontFamily: '"Press Start 2P"', fontSize: '10px', fill: '#00ff88', wordWrap: { width: 180 } });
        this.bubbleText.setOrigin(0.5);
        // Add a name label below the character so we know who is who!
        this.nameLabel = scene.add.text(x, y + 40, name.toUpperCase(), { 
            fontFamily: '"Press Start 2P"', 
            fontSize: '10px', 
            fill: color 
        });
        this.nameLabel.setOrigin(0.5);

        // Start with the bubble hidden until they actually speak!
        this.bubbleBg.setVisible(false);
        this.bubbleText.setVisible(false);
    }
    // --- Stop filling in GAP 18 ---
    // =====================================================================


    /**
     * This function makes the speech bubble appear above the character!
     */
    speak(message) {
        // Change the text to the AI's message
        this.bubbleText.setText(message);
        this.bubbleText.setColor(this.color);
        
        // Dynamically resize the black background box to fit the text!
        const bounds = this.bubbleText.getBounds();
        this.bubbleBg.setSize(bounds.width + 20, bounds.height + 20);
        // We also need to move the background up slightly so it stays centered behind the text
        this.bubbleBg.setPosition(this.bubbleText.x, this.bubbleText.y);

        // Make the bubble visible on screen
        this.bubbleBg.setVisible(true);
        this.bubbleText.setVisible(true);

        // Turn it off automatically after 4 seconds
        if (this.timer) {
            this.scene.time.removeEvent(this.timer);
        }
        this.timer = this.scene.time.delayedCall(4000, () => {
            this.bubbleBg.setVisible(false);
            this.bubbleText.setVisible(false);
        });
    }
}
