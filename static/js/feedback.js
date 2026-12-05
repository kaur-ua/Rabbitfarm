document.addEventListener("DOMContentLoaded", function () {
    const stars = document.querySelectorAll(".rating-star");
    const ratingInput = document.querySelector("#id_rating");
    const starsContainer = document.querySelector(".rating-stars");

    if (!stars.length || !ratingInput || !starsContainer) {
        return;
    }

    let selectedRating = 0;

    function updateStars(rating) {
        stars.forEach(star => {
            const value = Number(star.dataset.value);
            star.textContent = value <= rating ? "★" : "☆";
            star.classList.toggle("active", value <= rating);
        });
        
    }

    stars.forEach(star => {
        star.addEventListener("click", function () {
            selectedRating = Number(this.dataset.value);
            ratingInput.value = selectedRating;
            updateStars(selectedRating);
        });

        star.addEventListener("mouseenter", function () {
            updateStars(Number(this.dataset.value));
        });
    });

    starsContainer.addEventListener("mouseleave", function () {
        updateStars(selectedRating);
    });
});
