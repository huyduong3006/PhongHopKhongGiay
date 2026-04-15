setInterval(() => {
    let blocks = document.querySelectorAll('div[aria-live="polite"]');

    blocks.forEach(b => {
        let text = b.innerText;

        if (!text) return;

        console.log("CAPTION:", text);

        // 👇 LOG PHẢI ĐỂ NGOÀI
        console.log("SENDING:", text);

        fetch("http://127.0.0.1:8000/speech-to-text/meet-data/", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                speaker: "Meet",
                text: text
            })
        });
    });

}, 1000);