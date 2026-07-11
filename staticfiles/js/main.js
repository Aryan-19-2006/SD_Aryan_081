// careersync — shared client-side JS.
// Module-specific JS files are added alongside their app's templates.

document.addEventListener("DOMContentLoaded", () => {
    // Auto-dismiss alerts after 5s
    document.querySelectorAll(".alert").forEach((alert) => {
        setTimeout(() => {
            const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
            bsAlert.close();
        }, 5000);
    });

    initThemeToggle();
    initCursorBubbles();
});

// -----------------------------------------------------------------------
// MODULE 20: Dark Mode — toggle + persistence (localStorage)
// -----------------------------------------------------------------------
function initThemeToggle() {
    const toggleBtn = document.getElementById("cb-theme-toggle");
    const icon = document.getElementById("cb-theme-icon");
    if (!toggleBtn) return;

    const applyIcon = (theme) => {
        icon.className = theme === "dark" ? "bi bi-sun-fill" : "bi bi-moon-stars-fill";
    };

    // Theme itself is already set pre-paint by the inline <script> in <head>;
    // this just syncs the icon and wires up the click handler.
    applyIcon(document.documentElement.getAttribute("data-bs-theme") || "dark");

    toggleBtn.addEventListener("click", () => {
        const current = document.documentElement.getAttribute("data-bs-theme");
        const next = current === "dark" ? "light" : "dark";
        document.documentElement.setAttribute("data-bs-theme", next);
        localStorage.setItem("cb-theme", next);
        applyIcon(next);
    });
}

// -----------------------------------------------------------------------
// Cursor bubble trail + click ripple (visual flourish, dark mode vibe)
// -----------------------------------------------------------------------
function initCursorBubbles() {
    const layer = document.getElementById("cb-cursor-layer");
    if (!layer) return;

    let lastSpawn = 0;
    const SPAWN_INTERVAL_MS = 60;

    document.addEventListener("mousemove", (e) => {
        const now = performance.now();
        if (now - lastSpawn < SPAWN_INTERVAL_MS) return;
        lastSpawn = now;

        const bubble = document.createElement("div");
        bubble.className = "cb-bubble";
        const size = 6 + Math.random() * 10;
        bubble.style.width = `${size}px`;
        bubble.style.height = `${size}px`;
        bubble.style.left = `${e.clientX}px`;
        bubble.style.top = `${e.clientY}px`;
        layer.appendChild(bubble);
        bubble.addEventListener("animationend", () => bubble.remove());
    });

    document.addEventListener("click", (e) => {
        const ripple = document.createElement("div");
        ripple.className = "cb-ripple";
        ripple.style.left = `${e.clientX}px`;
        ripple.style.top = `${e.clientY}px`;
        layer.appendChild(ripple);
        ripple.addEventListener("animationend", () => ripple.remove());
    });
}
