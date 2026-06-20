// dashboard.js

// ---------- Animated counters ----------
function animateCounters() {
    const counters = document.querySelectorAll(".report-number[data-target]");

    counters.forEach(counter => {
        const target = parseInt(counter.getAttribute("data-target"), 10);
        const prefix = counter.getAttribute("data-prefix") || "";
        const duration = 1200; // ms
        const frameRate = 30;
        const totalFrames = Math.round(duration / (1000 / frameRate));
        let frame = 0;

        const timer = setInterval(() => {
            frame++;
            // ease-out so it slows down near the end
            const progress = 1 - Math.pow(1 - frame / totalFrames, 3);
            const current = Math.round(target * progress);

            counter.textContent = prefix + current.toLocaleString();

            if (frame >= totalFrames) {
                counter.textContent = prefix + target.toLocaleString();
                clearInterval(timer);
            }
        }, 1000 / frameRate);
    });
}

document.addEventListener("DOMContentLoaded", animateCounters);

// ---------- Revenue chart ----------
window.addEventListener("DOMContentLoaded", () => {
    const ctx = document.getElementById("revenueChart");
    if (!ctx) return; // only run this on pages that have the chart

    new Chart(ctx, {
        type: "line",
        data: {
            labels: ["Jan", "Feb", "Mar", "Apr", "May", "Jun"],
            datasets: [{
                label: "Revenue (KES)",
                data: [210000, 240000, 265000, 290000, 320000, 350000],
                borderColor: "#2563eb",
                backgroundColor: "rgba(37, 99, 235, 0.12)",
                borderWidth: 3,
                tension: 0.4,
                fill: true,
                pointBackgroundColor: "#1e3a8a",
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            animation: {
                duration: 1400,
                easing: "easeOutQuart"
            },
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: {
                    beginAtZero: false,
                    ticks: {
                        callback: value => "KES " + value.toLocaleString()
                    }
                }
            }
        }
    });
});