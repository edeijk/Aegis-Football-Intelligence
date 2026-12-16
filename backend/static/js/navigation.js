"use strict";

/**
 * Preserve the scroll position during same-page navigation.
 */
(() => {
    const storageKey = "aegis.navigation.scroll";

    function saveScrollPosition() {
        try {
            const position = {
                pathname: window.location.pathname,
                x: window.scrollX,
                y: window.scrollY
            };

            sessionStorage.setItem(
                storageKey,
                JSON.stringify(position)
            );
        } catch {
            // Navigation remains available without browser storage.
        }
    }

    function restoreScrollPosition() {
        try {
            const storedPosition = sessionStorage.getItem(
                storageKey
            );

            if (!storedPosition) {
                return;
            }

            sessionStorage.removeItem(storageKey);

            const position = JSON.parse(storedPosition);

            if (position.pathname !== window.location.pathname) {
                return;
            }

            window.requestAnimationFrame(() => {
                window.scrollTo({
                    left: position.x,
                    top: position.y,
                    behavior: "instant"
                });
            });
        } catch {
            // Ignore unavailable or invalid browser storage.
        }
    }

    document.addEventListener("click", (event) => {
        if (
            event.defaultPrevented ||
            event.button !== 0 ||
            event.ctrlKey ||
            event.metaKey ||
            event.shiftKey ||
            event.altKey
        ) {
            return;
        }

        const link = event.target.closest(
            "a.matchweek-button, a.refresh-button"
        );

        if (!link) {
            return;
        }

        const destination = new URL(
            link.href,
            window.location.href
        );

        if (
            destination.origin === window.location.origin &&
            destination.pathname === window.location.pathname
        ) {
            saveScrollPosition();
        }
    });

    document.addEventListener("submit", (event) => {
        if (
            !event.defaultPrevented &&
            event.target.matches(".matchweek-form")
        ) {
            saveScrollPosition();
        }
    });

    window.addEventListener("pageshow", restoreScrollPosition);
})();
