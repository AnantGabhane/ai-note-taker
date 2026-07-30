/**
 * Teams Chat Extractor - Auto-scroll Version
 * 
 * This version automatically scrolls through the chat to load all messages.
 * 
 * Usage:
 * 1. Open https://teams.microsoft.com in your browser
 * 2. Navigate to the chat you want to export
 * 3. Open Developer Tools (F12)
 * 4. Paste this script in the Console tab
 * 5. Press Enter
 * 6. Wait for scrolling to complete
 * 7. Messages will be copied to clipboard
 */

(async function() {
    'use strict';

    console.log('Starting Teams chat extraction...');
    console.log('This will scroll through the chat to load all messages.');

    // Configuration
    const SCROLL_DELAY = 500; // ms between scrolls
    const MAX_SCROLLS = 100; // Maximum number of scrolls to prevent infinite loop
    const SCROLL_AMOUNT = 500; // pixels to scroll each time

    // Find the scrollable container
    function findScrollContainer() {
        const selectors = [
            '[data-tid="chat-pane-list"]',
            '[class*="chat-pane"]',
            '[class*="message-list"]',
            '[role="list"]',
            '.scrollable'
        ];

        for (const selector of selectors) {
            const el = document.querySelector(selector);
            if (el && el.scrollHeight > el.clientHeight) {
                return el;
            }
        }

        // Fallback: find any scrollable element
        const allElements = document.querySelectorAll('*');
        for (const el of allElements) {
            if (el.scrollHeight > el.clientHeight && el.clientHeight > 100) {
                return el;
            }
        }

        return null;
    }

    // Scroll to top to load older messages
    async function scrollToTop(container) {
        let scrollCount = 0;
        let previousHeight = 0;

        while (scrollCount < MAX_SCROLLS) {
            container.scrollTop = 0;
            await new Promise(r => setTimeout(r, SCROLL_DELAY));

            const currentHeight = container.scrollHeight;
            if (currentHeight === previousHeight) {
                console.log(`Reached top after ${scrollCount} scrolls`);
                break;
            }

            previousHeight = currentHeight;
            scrollCount++;
        }

        return scrollCount;
    }

    // Extract messages from DOM
    function extractMessages() {
        const messages = [];
        const seen = new Set();

        // Try multiple selectors for different Teams versions
        const selectors = [
            '[data-tid="message"]',
            '.ts-message-list-item',
            '[class*="message"]',
            '[role="listitem"]'
        ];

        let messageElements = [];
        for (const selector of selectors) {
            messageElements = document.querySelectorAll(selector);
            if (messageElements.length > 0) break;
        }

        messageElements.forEach(el => {
            try {
                // Extract content
                const contentEl = el.querySelector('[data-tid="message-body"], [class*="message-body"], [class*="content"]');
                const content = contentEl ? contentEl.innerText.trim() : '';
                
                if (!content || seen.has(content)) return;
                seen.add(content);

                // Extract timestamp
                const timeEl = el.querySelector('time, [data-tid="message-timestamp"], [class*="timestamp"]');
                const timestamp = timeEl ? (timeEl.getAttribute('datetime') || timeEl.innerText) : new Date().toISOString();

                // Extract sender
                const senderEl = el.querySelector('[data-tid="message-author"], [class*="author"], [class*="sender"]');
                const sender = senderEl ? senderEl.innerText.trim() : 'Unknown';

                // Extract attachments
                const attachmentEls = el.querySelectorAll('[data-tid="message-attachment"], [class*="attachment"], a[href*="sharepoint"], a[href*="onedrive"]');
                const attachments = Array.from(attachmentEls).map(att => ({
                    filename: att.innerText.trim() || 'attachment',
                    url: att.href || ''
                }));

                // Extract links
                const linkEls = el.querySelectorAll('a[href^="http"]');
                const links = Array.from(linkEls).map(link => link.href);

                messages.push({
                    id: `msg-${messages.length + 1}`,
                    timestamp: timestamp,
                    content: content,
                    sender: sender,
                    chatId: 'exported-chat',
                    attachments: attachments,
                    links: links
                });
            } catch (err) {
                console.warn('Error parsing message:', err);
            }
        });

        return messages;
    }

    // Main extraction flow
    try {
        const container = findScrollContainer();
        if (!container) {
            console.error('Could not find scrollable chat container.');
            console.log('Make sure you are viewing a chat in Teams.');
            return;
        }

        console.log('Found chat container. Scrolling to load all messages...');
        const scrollCount = await scrollToTop(container);
        console.log(`Scrolled ${scrollCount} times to load messages.`);

        console.log('Extracting messages...');
        const messages = extractMessages();

        if (messages.length === 0) {
            console.error('No messages found. Make sure you are viewing a chat.');
            return;
        }

        // Copy to clipboard
        const json = JSON.stringify(messages, null, 2);
        await navigator.clipboard.writeText(json);
        
        console.log(`Successfully extracted ${messages.length} messages!`);
        console.log('Messages copied to clipboard.');
        console.log('Save to a file named "teams_export.json"');

        // Also expose for manual copying
        window.__teamsExport = messages;
        console.log('Messages also available at window.__teamsExport');

    } catch (err) {
        console.error('Extraction failed:', err);
    }
})();
