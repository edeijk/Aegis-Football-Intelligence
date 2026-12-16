"use strict";

/**
 * Persist the selected application language.
 */
(() => {
    const selector = document.getElementById(
        "language-selector"
    );

    if (!selector) {
        return;
    }

    selector.addEventListener("change", () => {
        const language = selector.value;

        if (!["nl", "en"].includes(language)) {
            return;
        }

        const secure = window.location.protocol === "https:"
            ? "; Secure"
            : "";

        document.cookie =
            `aegis_language=${language}; ` +
            "Path=/; Max-Age=31536000; SameSite=Lax" +
            secure;

        const destination = new URL(window.location.href);

        destination.searchParams.delete("refresh");

        window.location.replace(destination.toString());
    });
})();
