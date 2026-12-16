"use strict";

(() => {
    const panel = document.getElementById("matchweek-panel");
    if (!panel) return;

    let controller;
    let committedUrl = window.location.href;

    const refresh = document.querySelector("a.refresh-button");

    function enhance() {
        const submit = panel.querySelector(
            "[data-matchweek-submit]"
        );

        if (submit) submit.style.display = "none";
    }

    async function navigate(url, push = true, focus = null) {
        controller?.abort();

        const current = new AbortController();
        controller = current;

        panel.setAttribute("aria-busy", "true");

        try {
            const response = await fetch(url, {
                signal: current.signal,
                credentials: "same-origin",
                cache: "no-store"
            });

            if (!response.ok) {
                throw new Error("Navigation failed");
            }

            const html = await response.text();

            const doc = new DOMParser().parseFromString(
                html,
                "text/html"
            );

            const next = doc.getElementById("matchweek-panel");

            if (
                !next ||
                doc.documentElement.lang !==
                    document.documentElement.lang
            ) {
                throw new Error("Invalid matchweek response");
            }

            if (current.signal.aborted) return;

            const oldHeight = panel.getBoundingClientRect().height;
            const x = window.scrollX;
            const y = window.scrollY;

            panel.style.minHeight = `${oldHeight}px`;

            panel.replaceChildren(...next.childNodes);

            enhance();

            if (push && url.href !== window.location.href) {
                history.pushState(null, "", url.href);
            }

            committedUrl = window.location.href;

            const nextRefresh = doc.querySelector(
                "a.refresh-button"
            );

            if (refresh && nextRefresh) {
                refresh.href = nextRefresh.href;
            }

            if (focus) {
                const target =
                    panel.querySelector(focus) ||
                    panel.querySelector("#matchweek");

                target?.focus({
                    preventScroll: true
                });
            }

            panel.style.minHeight = "";

            window.scrollTo({
                left: x,
                top: y,
                behavior: "instant"
            });

        } catch (error) {
            if (current.signal.aborted) return;

            // Fall back to the server-rendered page
            // if enhancement fails.
            if (push) {
                window.location.assign(url.href);
            } else {
                window.location.reload();
            }

        } finally {
            if (controller === current) {
                panel.style.minHeight = "";
                panel.setAttribute("aria-busy", "false");
            }
        }
    }

    panel.addEventListener("click", (event) => {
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
            "a.matchweek-button"
        );

        if (!link) return;

        const url = new URL(link.href);

        if (
            url.origin !== location.origin ||
            url.pathname !== location.pathname
        ) {
            return;
        }

        event.preventDefault();

        const links = [
            ...panel.querySelectorAll(
                ".matchweek-toolbar > .matchweek-button"
            )
        ];

        const focus = links.indexOf(link) === 0
            ? ".matchweek-toolbar > a.matchweek-button:first-child"
            : ".matchweek-toolbar > a.matchweek-button:last-child";

        void navigate(url, true, focus);
    });

    function selectWeek() {
        const select = panel.querySelector("#matchweek");

        if (!select || !select.value) return;

        const url = new URL(
            location.pathname,
            location.origin
        );

        url.searchParams.set(
            "matchweek",
            select.value
        );

        void navigate(url, true, "#matchweek");
    }

    panel.addEventListener("change", (event) => {
        if (event.target.matches("#matchweek")) {
            selectWeek();
        }
    });

    panel.addEventListener("submit", (event) => {
        if (!event.target.matches(".matchweek-form")) {
            return;
        }

        event.preventDefault();

        selectWeek();
    });

    window.addEventListener("popstate", () => {
        if (location.href !== committedUrl || controller) {
            void navigate(
                new URL(location.href),
                false
            );
        }
    });

    enhance();
})();
