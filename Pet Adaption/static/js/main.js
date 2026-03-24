const petGrid = document.getElementById("petGrid");
const petSearch = document.getElementById("petSearch");
const petCount = document.getElementById("petCount");
const logoutBtn = document.getElementById("logoutBtn");
const matchForm = document.getElementById("matchForm");
const matchMessage = document.getElementById("matchMessage");
const matchResult = document.getElementById("matchResult");
const petDetailModal = document.getElementById("petDetailModal");
const petDetailContent = document.getElementById("petDetailContent");
const closePetModal = document.getElementById("closePetModal");

let pets = [];

function renderPets(filteredPets) {
    petCount.textContent = filteredPets.length;

    if (!filteredPets.length) {
        petGrid.innerHTML = `
            <div class="empty-state">
                <p>No pets matched your search. Try another name, species, or breed.</p>
            </div>
        `;
        return;
    }

    petGrid.innerHTML = filteredPets
        .map(
            (pet) => `
                <article class="pet-card" data-pet-id="${pet.id}" tabindex="0" role="button" aria-label="View details for ${pet.name}">
                    <img src="${pet.image}" alt="${pet.name}">
                    <div class="pet-card-content">
                        <div>
                            <h4>${pet.name}</h4>
                            <p>${pet.description}</p>
                        </div>
                        <div class="pet-meta">
                            <span>${pet.species}</span>
                            <span>${pet.breed}</span>
                            <span>${pet.age}</span>
                            <span>${pet.location}</span>
                        </div>
                        <p class="tap-hint">Click this pet card to view owner details and address.</p>
                    </div>
                </article>
            `
        )
        .join("");
}

function renderMatch(result) {
    const { pet, score, reasons } = result;

    matchResult.innerHTML = `
        <div class="match-result-card">
            <img src="${pet.image}" alt="${pet.name}">
            <div class="match-result-copy">
                <p class="eyebrow">Your best match</p>
                <h4>${pet.name}</h4>
                <p>${pet.description}</p>
                <div class="match-score">Compatibility score: ${score}/12</div>
                <div class="pet-meta">
                    <span>${pet.species}</span>
                    <span>${pet.breed}</span>
                    <span>${pet.age}</span>
                    <span>${pet.location}</span>
                </div>
                <div class="contact-box match-contact-box">
                    <h5>Owner Contact</h5>
                    <p><strong>Owner:</strong> ${pet.owner_name}</p>
                    <p><strong>Phone:</strong> ${pet.owner_phone}</p>
                    <p><strong>Email:</strong> ${pet.owner_email}</p>
                    <p><strong>Address:</strong> ${pet.address}</p>
                </div>
                <div class="reason-list">
                    ${reasons.map((reason) => `<p>${reason}</p>`).join("")}
                </div>
            </div>
        </div>
    `;
    matchResult.classList.remove("hidden");
}

async function loadPets() {
    try {
        const response = await fetch("/api/pets");
        if (response.redirected) {
            window.location.href = response.url;
            return;
        }

        const data = await response.json();
        pets = data;
        renderPets(pets);
    } catch (error) {
        petGrid.innerHTML = `
            <div class="empty-state">
                <p>Unable to load pets right now. Please refresh and try again.</p>
            </div>
        `;
    }
}

function openPetModal(petId) {
    const pet = pets.find((item) => String(item.id) === String(petId));
    if (!pet) {
        return;
    }

    petDetailContent.innerHTML = `
        <div class="pet-modal-layout">
            <img src="${pet.image}" alt="${pet.name}">
            <div class="pet-modal-copy">
                <p class="eyebrow">Pet Details</p>
                <h3>${pet.name}</h3>
                <p>${pet.description}</p>
                <div class="pet-meta">
                    <span>${pet.species}</span>
                    <span>${pet.breed}</span>
                    <span>${pet.age}</span>
                    <span>${pet.location}</span>
                </div>
                <div class="contact-box modal-contact-box">
                    <h5>Owner and Address</h5>
                    <p><strong>Owner:</strong> ${pet.owner_name}</p>
                    <p><strong>Phone:</strong> ${pet.owner_phone}</p>
                    <p><strong>Email:</strong> ${pet.owner_email}</p>
                    <p><strong>Address:</strong> ${pet.address}</p>
                </div>
            </div>
        </div>
    `;

    petDetailModal.classList.remove("hidden");
    petDetailModal.setAttribute("aria-hidden", "false");
}

function closeModal() {
    petDetailModal.classList.add("hidden");
    petDetailModal.setAttribute("aria-hidden", "true");
}

petSearch.addEventListener("input", (event) => {
    const term = event.target.value.trim().toLowerCase();
    const filteredPets = pets.filter((pet) =>
        [pet.name, pet.species, pet.breed].some((value) =>
            value.toLowerCase().includes(term)
        )
    );
    renderPets(filteredPets);
});

petGrid.addEventListener("click", (event) => {
    const card = event.target.closest(".pet-card");
    if (!card) {
        return;
    }
    openPetModal(card.dataset.petId);
});

petGrid.addEventListener("keydown", (event) => {
    const card = event.target.closest(".pet-card");
    if (!card) {
        return;
    }

    if (event.key === "Enter" || event.key === " ") {
        event.preventDefault();
        openPetModal(card.dataset.petId);
    }
});

closePetModal.addEventListener("click", closeModal);

petDetailModal.addEventListener("click", (event) => {
    if (event.target.dataset.close === "true") {
        closeModal();
    }
});

document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && !petDetailModal.classList.contains("hidden")) {
        closeModal();
    }
});

matchForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    matchMessage.textContent = "Finding your strongest pet match...";
    matchMessage.className = "form-message";

    const payload = Object.fromEntries(new FormData(matchForm).entries());

    try {
        const response = await fetch("/api/match", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify(payload),
        });

        const data = await response.json();

        if (!response.ok) {
            throw new Error(data.error || "Unable to calculate your match.");
        }

        matchMessage.textContent = `We found a great match for you: ${data.pet.name}.`;
        matchMessage.className = "form-message success";
        renderMatch(data);
    } catch (error) {
        matchMessage.textContent = error.message;
        matchMessage.className = "form-message error";
        matchResult.classList.add("hidden");
    }
});

logoutBtn.addEventListener("click", async () => {
    const response = await fetch("/api/logout", { method: "POST" });
    const data = await response.json();
    window.location.href = data.redirect;
});

loadPets();
