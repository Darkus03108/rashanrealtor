document.addEventListener("DOMContentLoaded", () => {
    const menuToggle = document.querySelector(".menu-toggle");
    const mobileNav = document.getElementById("mobile-nav");

    if (menuToggle && mobileNav) {
        menuToggle.addEventListener("click", () => {
            const isExpanded = menuToggle.getAttribute("aria-expanded") === "true";
            menuToggle.setAttribute("aria-expanded", String(!isExpanded));
            mobileNav.hidden = isExpanded;
        });

        mobileNav.querySelectorAll("a").forEach((link) => {
            link.addEventListener("click", () => {
                menuToggle.setAttribute("aria-expanded", "false");
                mobileNav.hidden = true;
            });
        });
    }

    const filterButtons = document.querySelectorAll(".filter-btn");
    const mandateCards = document.querySelectorAll(".mandate-card");

    if (filterButtons.length > 0 && mandateCards.length > 0) {
        filterButtons.forEach((button) => {
            button.addEventListener("click", () => {
                const selectedFilter = button.dataset.filter;

                filterButtons.forEach((btn) => {
                    btn.classList.remove("active");
                    btn.setAttribute("aria-selected", "false");
                });
                button.classList.add("active");
                button.setAttribute("aria-selected", "true");

                mandateCards.forEach((card) => {
                    const cardSector = card.dataset.sector;
                    card.hidden = selectedFilter !== "all" && cardSector !== selectedFilter;
                });
            });
        });
    }

    const inquiryForm = document.getElementById("inquiry-form");
    const formFeedback = document.getElementById("form-feedback");
    const submitButton = document.getElementById("submit-btn");

    if (inquiryForm && formFeedback && submitButton) {
        inquiryForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            formFeedback.hidden = true;
            formFeedback.className = "form-feedback";

            if (!inquiryForm.checkValidity()) {
                inquiryForm.reportValidity();
                return;
            }

            const formData = new FormData(inquiryForm);
            const payload = {
                name: String(formData.get("name") || "").trim(),
                phone: String(formData.get("phone") || "").trim(),
                email: String(formData.get("email") || "").trim(),
                service_interest: String(formData.get("service_interest") || "").trim(),
                message: String(formData.get("message") || "").trim(),
            };

            const originalButtonText = submitButton.textContent;
            submitButton.disabled = true;
            submitButton.textContent = "Submitting...";

            try {
                const response = await fetch("/api/inquiry", {
                    method: "POST",
                    headers: {
                        "Content-Type": "application/json",
                    },
                    body: JSON.stringify(payload),
                });

                const result = await response.json();

                if (!response.ok) {
                    let errorMsg = "Please check your details and try again.";
                    if (Array.isArray(result.detail) && result.detail.length > 0) {
                        errorMsg = result.detail[0].msg || errorMsg;
                    } else if (typeof result.detail === "string") {
                        errorMsg = result.detail;
                    }
                    throw new Error(errorMsg);
                }

                formFeedback.textContent = result.message;
                formFeedback.classList.add("success");
                formFeedback.hidden = false;
                inquiryForm.reset();
            } catch (error) {
                formFeedback.textContent = error.message || "Unable to submit right now. Please call 8910455998.";
                formFeedback.classList.add("error");
                formFeedback.hidden = false;
            } finally {
                submitButton.disabled = false;
                submitButton.textContent = originalButtonText;
            }
        });
    }
});
