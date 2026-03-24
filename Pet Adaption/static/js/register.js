const registerForm = document.getElementById("registerForm");
const registerMessage = document.getElementById("registerMessage");

registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    registerMessage.textContent = "Creating your account...";
    registerMessage.className = "form-message";

    const formData = new FormData(registerForm);
    const payload = Object.fromEntries(formData.entries());

    try {
        const response = await fetch("/api/register", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to register.");
        }

        registerMessage.textContent = data.message;
        registerMessage.className = "form-message success";
        window.location.href = data.redirect;
    } catch (error) {
        registerMessage.textContent = error.message;
        registerMessage.className = "form-message error";
    }
});
