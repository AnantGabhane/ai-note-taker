/**
 * Teams Chat Extractor - Fixed for fui-ChatItem structure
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
            // Get message body
            const bodyEl = item.querySelector('.fui-ChatMyMessage__body, [class*="ChatMessage__body"]');
            if (!bodyEl) return;

            // Get text content - look for the actual text paragraph
            const textEl = bodyEl.querySelector('p, div[class*="text"], [data-tid*="message"]');
            const content = textEl ? textEl.innerText.trim() : bodyEl.innerText.trim();
            
            if (!content || seen.has(content)) return;
            seen.add(content);

            // Get author name
            const authorEl = item.querySelector('[data-tid="message-author-name"]');
            const sender = authorEl ? authorEl.innerText.trim() : 'Anant Gajanan Gabhane';

            // Get timestamp
            const timeEl = item.querySelector('time');
            let timestamp = new Date().toISOString();
            if (timeEl) {
                timestamp = timeEl.getAttribute('datetime') || 
                           timeEl.getAttribute('title') || 
                           timeEl.innerText;
                // If still empty, check parent
                if (!timestamp || timestamp === '') {
                    const parent = timeEl.closest('[id*="time"]');
                    if (parent) {
                        const timeText = parent.innerText.trim();
                        if (timeText) timestamp = timeText;
                    }
                }
            }

            // Get links
            const linkEls = bodyEl.querySelectorAll('a[href^="http"]');
            const links = Array.from(linkEls).map(a => a.href).filter(h => h);

            // Get attachments
            const attachEls = bodyEl.querySelectorAll('a[href*="sharepoint"], a[href*="onedrive"], [class*="attachment"]');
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
        console.error('Could not extract messages from chat items.');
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
