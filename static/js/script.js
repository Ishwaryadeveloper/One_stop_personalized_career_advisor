// ===========================
// Mobile Navigation Toggle
// ===========================
document.addEventListener("DOMContentLoaded", function () {
    const navToggle = document.getElementById("navToggle");
    const navLinks = document.getElementById("navLinks");

    if (navToggle && navLinks) {
        navToggle.addEventListener("click", function () {
            navLinks.classList.toggle("active");
        });

        // Close menu when a link is clicked (mobile)
        const links = navLinks.querySelectorAll("a");
        links.forEach(function (link) {
            link.addEventListener("click", function () {
                navLinks.classList.remove("active");
            });
        });
    }

    // ===========================
    // Auto-dismiss Flash Messages
    // ===========================
    const flashMessages = document.querySelectorAll(".flash-message");
    flashMessages.forEach(function (message) {
        setTimeout(function () {
            message.style.transition = "opacity 0.4s ease";
            message.style.opacity = "0";
            setTimeout(function () {
                message.remove();
            }, 400);
        }, 4000);
    });

    // ===========================
    // Career Test - Progress Feedback (optional UX touch)
    // ===========================
    const testForm = document.querySelector(".test-form");
    if (testForm) {
        testForm.addEventListener("submit", function (e) {
            const allAnswered = testForm.querySelectorAll("input[type='radio']:checked").length;
            const totalQuestions = testForm.querySelectorAll(".test-question").length;

            if (allAnswered < totalQuestions) {
                e.preventDefault();
                alert("Please answer all questions before submitting.");
            }
        });
    }
});

    // ===========================
    // Animate Score Bars (Recommendations Page)
    // ===========================
    const scoreFills = document.querySelectorAll(".score-fill");
    scoreFills.forEach(function (fill) {
        const width = fill.getAttribute("data-width");
        if (width !== null) {
            setTimeout(function () {
                fill.style.width = width + "%";
            }, 100);
        }
    });
