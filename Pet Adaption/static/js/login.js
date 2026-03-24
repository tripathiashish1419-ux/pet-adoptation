const loginForm = document.getElementById("loginForm");
const loginMessage = document.getElementById("loginMessage");

loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    loginMessage.textContent = "Signing you in...";
    loginMessage.className = "form-message";

    const formData = new FormData(loginForm);
    const payload = Object.fromEntries(formData.entries());

    try {
        const response = await fetch("/api/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to login.");
        }

        loginMessage.textContent = data.message;
        loginMessage.className = "form-message success";
        window.location.href = data.redirect;
    } catch (error) {
        loginMessage.textContent = error.message;
        loginMessage.className = "form-message error";
    }
});
