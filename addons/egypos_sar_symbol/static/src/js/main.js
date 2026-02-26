/** @odoo-module **/

import { patch } from "@web/core/utils/patch";
import { WebClient } from "@web/webclient/webclient";

const SAR_SYMBOL = "\uE900";

function wrapSarSymbolInTextNode(textNode) {
    if (!textNode?.nodeValue?.includes(SAR_SYMBOL)) {
        return;
    }

    const parts = textNode.nodeValue.split(SAR_SYMBOL);
    const fragment = document.createDocumentFragment();

    parts.forEach((part, index) => {
        if (part) {
            fragment.appendChild(document.createTextNode(part));
        }
        if (index < parts.length - 1) {
            const span = document.createElement("span");
            span.className = "o_sar_symbol";
            span.textContent = SAR_SYMBOL;
            fragment.appendChild(span);
        }
    });

    textNode.parentNode?.replaceChild(fragment, textNode);
}

function scanForSarSymbol(root) {
    if (!root) {
        return;
    }

    const walker = document.createTreeWalker(
        root,
        NodeFilter.SHOW_TEXT,
        {
            acceptNode(node) {
                if (!node.nodeValue?.includes(SAR_SYMBOL)) {
                    return NodeFilter.FILTER_REJECT;
                }
                const parent = node.parentElement;
                const tag = parent?.tagName;
                if (tag === "SCRIPT" || tag === "STYLE") {
                    return NodeFilter.FILTER_REJECT;
                }
                if (parent?.closest(".o_sar_symbol")) {
                    return NodeFilter.FILTER_REJECT;
                }
                return NodeFilter.FILTER_ACCEPT;
            },
        },
    );

    const matches = [];
    while (walker.nextNode()) {
        matches.push(walker.currentNode);
    }
    matches.forEach(wrapSarSymbolInTextNode);
}

patch(WebClient.prototype, {
    setup() {
        super.setup();

        // Apply once DOM is ready
        setTimeout(() => scanForSarSymbol(document.body), 500);

        // Observe changes
        const observer = new MutationObserver((mutations) => {
            mutations.forEach((mutation) => {
                if (mutation.type === "characterData") {
                    wrapSarSymbolInTextNode(mutation.target);
                    return;
                }
                mutation.addedNodes.forEach((node) => {
                    if (node.nodeType === Node.TEXT_NODE) {
                        wrapSarSymbolInTextNode(node);
                        return;
                    }
                    if (node.nodeType === Node.ELEMENT_NODE) {
                        scanForSarSymbol(node);
                    }
                });
            });
        });
        observer.observe(document.body, {
            childList: true,
            subtree: true,
            characterData: true,
        });
    },
});
