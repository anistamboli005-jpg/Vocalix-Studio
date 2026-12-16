
const textInput = document.getElementById("text");
const languageSelect = document.getElementById("language");
const voiceSelect = document.getElementById("voice");

const generateBtn = document.getElementById("generateBtn");
const charCount = document.getElementById("charCount");
const statusBox = document.getElementById("status");
const resultBox = document.getElementById("result");
const audioPlayer = document.getElementById("audioPlayer");
const downloadBtn = document.getElementById("downloadBtn");

// Character counter
if (textInput && charCount) {
    textInput.addEventListener("input", () => {
        charCount.textContent = textInput.value.length;
    });
}

// Generate voice
if (generateBtn) {
    generateBtn.addEventListener("click", async () => {

        const text = textInput.value.trim();
        const language = languageSelect.value;
        const voice = voiceSelect.value;

        if (!text) {
            statusBox.textContent = "Please enter some text.";
            return;
        }

        generateBtn.disabled = true;
        generateBtn.textContent = "Generating...";
        statusBox.textContent = "Generating your AI voice...";
        resultBox.style.display = "none";

        try {
            const response = await fetch("/generate", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json"
                },
                body: JSON.stringify({
                    text: text,
                    language: language,
                    voice: voice
                })
            });

            const data = await response.json();

            if (!response.ok || !data.success) {
                throw new Error(data.error || "Voice generation failed.");
            }

            if (!data.audio_url || !data.download_url) {
                throw new Error("Audio URL missing from server response.");
            }

            // Set audio source
            audioPlayer.src = data.audio_url;
            audioPlayer.load();

            // Set download link
            downloadBtn.href = data.download_url;
            downloadBtn.download = data.filename || "vocalix-audio.wav";

            resultBox.style.display = "block";
            statusBox.textContent = "Voice generated successfully!";

            audioPlayer.play().catch(() => {
                statusBox.textContent = "Audio ready. Press Play to listen.";
            });

        } catch (error) {
            console.error(error);
            statusBox.textContent = "❌ " + error.message;

        } finally {
            generateBtn.disabled = false;
            generateBtn.textContent = "Generate Voice";
        }
    });
}
