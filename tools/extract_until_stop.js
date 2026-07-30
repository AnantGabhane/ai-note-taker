/**
 * Teams Full Extractor - Auto-scroll with Stop Condition
 * 
 * Features:
 * - Auto-scrolls to load older messages
 * - Stops when it finds "python3 env local register" or reaches 05/09/25 13:12
 * - Streams output directly to a downloadable JSON file
 * 
 * Run in Sources → Snippets (Ctrl+Enter)
 */

(async function() {
    'use strict';

    // ============ CONFIGURATION ============
    const STOP_TEXT = 'python3 env local register';    // Stop when this text is found
    const STOP_AT = '05/09/25 13:12';                  // MM/DD/YY HH:mm, local browser time
    const MAX_SCROLLS = 2000;                          // Safety limit
    const SCROLL_DELAY_MS = 700;                       // Delay between scrolls
    const STALL_SCROLLS = 80;                          // Stop after this many scrolls with no new messages
    const OUTPUT_FILENAME = 'new_export_teams.json';   // Output filename
    // =======================================

    console.log('=== TEAMS FULL EXTRACTOR ===');
    console.log(`Stop condition: "${STOP_TEXT}"`);
    console.log(`Stop datetime: ${STOP_AT}`);
    console.log('Starting extraction...\n');

    const allMessages = [];
    const seen = new Set();
    let stopFound = false;
    let scrollCount = 0;

    // Find scrollable container
    function findScrollContainer() {
        function isScrollable(el) {
            if (!el || el.scrollHeight <= el.clientHeight || el.clientHeight <= 100) return false;

            const overflowY = window.getComputedStyle(el).overflowY;
            return overflowY !== 'hidden' && overflowY !== 'clip';
        }

        const messageEl = document.querySelector('.fui-unstable-ChatItem, [data-tid="chat-pane-message"], [data-tid="message"]');
        for (let el = messageEl; el; el = el.parentElement) {
            if (isScrollable(el)) return el;
        }

        const selectors = [
            '[data-tid="chat-pane-list"]',
            '[class*="chat-pane"]',
            '[class*="message-list"]',
            '[class*="scroll"]',
            '[class*="list"]',
            '[role="list"]',
            '[role="log"]',
            '.scrollable'
        ];

        for (const selector of selectors) {
            for (const el of document.querySelectorAll(selector)) {
                if (isScrollable(el)) return el;
            }
        }

        for (const el of document.querySelectorAll('*')) {
            if (isScrollable(el)) {
                return el;
            }
        }

        return null;
    }

    function parseStopAt(value) {
        const match = value.match(/^(\d{1,2})\/(\d{1,2})\/(\d{2,4})\s+(\d{1,2}):(\d{2})$/);
        if (!match) return new Date(value);

        const [, month, day, year, hour, minute] = match;
        const fullYear = Number(year) < 100 ? 2000 + Number(year) : Number(year);
        return new Date(fullYear, Number(month) - 1, Number(day), Number(hour), Number(minute));
    }

    const stopAtDate = STOP_AT ? parseStopAt(STOP_AT) : null;

    function toMessageDate(timestamp) {
        if (!timestamp) return null;

        const date = new Date(timestamp);
        return Number.isNaN(date.getTime()) ? null : date;
    }

    function reachedStopAt(timestamp) {
        if (!stopAtDate || Number.isNaN(stopAtDate.getTime())) return false;

        const messageDate = toMessageDate(timestamp);
        return messageDate ? messageDate <= stopAtDate : false;
    }

    function shouldKeepMessage(msg) {
        if (!stopAtDate || Number.isNaN(stopAtDate.getTime())) return true;

        const messageDate = toMessageDate(msg.timestamp);
        return messageDate ? messageDate >= stopAtDate : true;
    }

    // Extract messages from current view
    function extractVisibleMessages() {
        const chatItems = document.querySelectorAll('.fui-unstable-ChatItem');
        const newMessages = [];

        chatItems.forEach(item => {
            try {
                const bodyEl = item.querySelector('[data-tid="chat-pane-message"]');
                if (!bodyEl) return;

                const content = bodyEl.innerText.trim();
                if (!content) return;

                const authorEl = item.querySelector('[data-tid="message-author-name"]');
                const sender = authorEl ? authorEl.innerText.trim() : 'Unknown';

                const timeEl = item.querySelector('time');
                let timestamp = '';
                if (timeEl) {
                    timestamp = timeEl.getAttribute('datetime') || '';
                }

                const dedupeKey = `${timestamp}|${sender}|${content}`;
                if (seen.has(dedupeKey)) return;
                seen.add(dedupeKey);

                // Skip Teams date dividers (Wednesday, Today, 21 July, etc.)
                const dateDivider = /^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Yesterday|Today|\d{1,2}\s+\w+)$/i;
                if (dateDivider.test(content) && sender === 'Unknown' && !timestamp) return;

                if (!timestamp) timestamp = new Date().toISOString();

                const linkEls = bodyEl.querySelectorAll('a[href^="http"]');
                const links = Array.from(linkEls).map(a => a.href).filter(h => h);

                const attachEls = bodyEl.querySelectorAll('a[href*="sharepoint"], a[href*="onedrive"]');
                const attachments = Array.from(attachEls).map(a => ({
                    filename: a.innerText.trim() || 'file',
                    url: a.href || ''
                }));

                const msg = {
                    id: `msg-${allMessages.length + newMessages.length + 1}`,
                    timestamp: timestamp,
                    content: content,
                    sender: sender,
                    chatId: 'self-chat',
                    attachments: attachments,
                    links: links
                };

                newMessages.push(msg);

                // Check stop condition
                if (content.toLowerCase().includes(STOP_TEXT.toLowerCase())) {
                    stopFound = true;
                    console.log(`✓ Found stop text in message: "${content.substring(0, 50)}..."`);
                } else if (reachedStopAt(timestamp)) {
                    stopFound = true;
                    console.log(`✓ Reached stop datetime at message timestamp: ${timestamp}`);
                }
            } catch (err) {
                // Skip problematic items
            }
        });

        return newMessages;
    }

    // Download JSON file
    function downloadJSON(data, filename) {
        const json = JSON.stringify(data, null, 2);
        const blob = new Blob([json], { type: 'application/json' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
        console.log(`\n✓ Downloaded ${filename} (${data.length} messages)`);
    }

    function scrollToOlderMessages(container) {
        container.scrollTop = 0;
        container.querySelector?.('.fui-unstable-ChatItem')?.scrollIntoView?.({ block: 'start' });
        container.focus?.();

        if (typeof container.dispatchEvent === 'function' && typeof Event === 'function') {
            container.dispatchEvent(new Event('scroll', { bubbles: true }));
        }
        if (typeof container.dispatchEvent === 'function' && typeof WheelEvent === 'function') {
            container.dispatchEvent(new WheelEvent('wheel', { bubbles: true, cancelable: true, deltaY: -1200 }));
        }
        if (typeof container.dispatchEvent === 'function' && typeof KeyboardEvent === 'function') {
            container.dispatchEvent(new KeyboardEvent('keydown', { bubbles: true, key: 'PageUp' }));
        }
    }

    // Main extraction loop
    const container = findScrollContainer();
    if (!container) {
        console.error('Could not find scrollable chat container.');
        return;
    }

    console.log('Scrolling to load messages...');

    let stalledScrolls = 0;
    while (scrollCount < MAX_SCROLLS && !stopFound) {
        // Extract current view
        const newMessages = extractVisibleMessages();
        if (newMessages.length > 0) {
            allMessages.push(...newMessages);
            stalledScrolls = 0;
        } else {
            stalledScrolls++;
        }

        if (stopFound) {
            console.log('Stop condition met!');
            break;
        }

        if (stalledScrolls >= STALL_SCROLLS) {
            console.log(`No new messages after ${STALL_SCROLLS} scrolls. Reached top of chat.`);
            break;
        }

        scrollToOlderMessages(container);
        const waitMs = stalledScrolls > 0 ? SCROLL_DELAY_MS * 2 : SCROLL_DELAY_MS;
        await new Promise(r => setTimeout(r, waitMs));

        scrollCount++;
        if (scrollCount % 10 === 0) {
            console.log(`Scrolled ${scrollCount} times, found ${allMessages.length} messages...`);
        }
    }

    // Final extraction pass
    const finalMessages = extractVisibleMessages();
    allMessages.push(...finalMessages);

    if (allMessages.length === 0) {
        console.error('No messages found.');
        return;
    }

    const exportMessages = allMessages
        .filter(shouldKeepMessage)
        .sort((a, b) => new Date(a.timestamp) - new Date(b.timestamp));

    // Download the file
    console.log(`\n=== EXTRACTION COMPLETE ===`);
    console.log(`Total messages: ${exportMessages.length}`);
    console.log(`Stop condition met: ${stopFound}`);
    downloadJSON(exportMessages, OUTPUT_FILENAME);

    // Also store globally for manual access
    window.__teamsExport = exportMessages;
    console.log('Messages also available at window.__teamsExport');
})();
