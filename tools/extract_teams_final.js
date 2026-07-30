/**
 * Teams Chat Extractor - Final Working Version
 * 
 * Run in Sources → Snippets (Ctrl+Enter)
 * Extracts last 10 messages from current chat.
 */

(function() {
    'use strict';

    const MAX_MESSAGES = 10;
    const messages = [];
    const seen = new Set();

    // Find all ChatItem containers
    const chatItems = document.querySelectorAll('.fui-unstable-ChatItem');
    
    if (chatItems.length === 0) {
        console.error('No chat items found. Make sure you are viewing a chat.');
        return;
    }

    console.log(`Found ${chatItems.length} chat items`);

    // Process last N items
    const items = Array.from(chatItems).slice(-MAX_MESSAGES);

    items.forEach((item, index) => {
        try {
            // Get message body using data-tid
            const bodyEl = item.querySelector('[data-tid="chat-pane-message"]');
            if (!bodyEl) return;

            // Get text content
            const content = bodyEl.innerText.trim();
            if (!content || seen.has(content)) return;

            const authorEl = item.querySelector('[data-tid="message-author-name"]');
            const sender = authorEl ? authorEl.innerText.trim() : 'Anant Gajanan Gabhane';

            const timeEl = item.querySelector('time');
            let timestamp = '';
            if (timeEl) {
                timestamp = timeEl.getAttribute('datetime') ||
                           timeEl.getAttribute('title') ||
                           timeEl.innerText;
            }

            // Skip Teams date dividers
            const dateDivider = /^(Monday|Tuesday|Wednesday|Thursday|Friday|Saturday|Sunday|Yesterday|Today|\d{1,2}\s+\w+)$/i;
            if (dateDivider.test(content) && !timestamp) return;

            seen.add(content);
            if (!timestamp) timestamp = new Date().toISOString();

            // Get links
            const linkEls = bodyEl.querySelectorAll('a[href^="http"]');
            const links = Array.from(linkEls).map(a => a.href).filter(h => h);

            // Get attachments
            const attachEls = bodyEl.querySelectorAll('a[href*="sharepoint"], a[href*="onedrive"]');
            const attachments = Array.from(attachEls).map(a => ({
                filename: a.innerText.trim() || 'file',
                url: a.href || ''
            }));

            messages.push({
                id: `msg-${messages.length + 1}`,
                timestamp: timestamp,
                content: content,
                sender: sender,
                chatId: 'self-chat',
                attachments: attachments,
                links: links
            });
        } catch (err) {
            console.warn('Error parsing item:', err);
        }
    });

    if (messages.length === 0) {
        console.error('Could not extract messages.');
        return;
    }

    // Output
    const json = JSON.stringify(messages, null, 2);
    
    console.log('\n=== EXTRACTION COMPLETE ===');
    console.log(`Found ${messages.length} messages`);
    console.log('\nCopy this JSON:\n');
    console.log(json);
    
    // Try clipboard
    navigator.clipboard.writeText(json).then(() => {
        console.log('\n✓ Copied to clipboard!');
    }).catch(() => {
        console.log('\n(Copy the JSON above manually)');
    });

    window.__teamsExport = messages;
})();
