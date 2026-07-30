/**
 * Quick Extract - Last 10 Messages
 * 
 * Extracts the last 10 visible messages from your current Teams chat.
 * No scrolling needed - just paste and run.
 * 
 * Usage:
 * 1. Open https://teams.microsoft.com
 * 2. Click on "Anant Gajanan Gabhane(You)" chat
 * 3. Open DevTools (F12) → Console
 * 4. Paste this script → Press Enter
 * 5. Copy the output and save as teams_export.json
 */

(function() {
    'use strict';

    const MAX_MESSAGES = 10;
    const messages = [];
    const seen = new Set();

    // Find message elements - try multiple selectors for different Teams versions
    const selectors = [
        '[data-tid="message"]',
        '.ts-message-list-item',
        '[class*="message"]',
        '[role="listitem"]',
        '[data-testid="chat-message"]'
    ];

    let messageElements = [];
    for (const selector of selectors) {
        messageElements = document.querySelectorAll(selector);
        if (messageElements.length > 0) {
            console.log(`Found ${messageElements.length} messages with: ${selector}`);
            break;
        }
    }

    if (messageElements.length === 0) {
        console.error('No messages found. Make sure you are viewing a chat.');
        console.log('Try clicking on "Anant Gajanan Gabhane(You)" first.');
        return;
    }

    // Extract messages (last 10)
    const elements = Array.from(messageElements).slice(-MAX_MESSAGES);
    
    elements.forEach(el => {
        try {
            // Get text content
            const contentEl = el.querySelector(
                '[data-tid="message-body"], ' +
                '[class*="message-body"], ' +
                '[class*="content"], ' +
                'p, div[class*="text"]'
            );
            const content = contentEl ? contentEl.innerText.trim() : '';
            
            if (!content || seen.has(content)) return;
            seen.add(content);

            // Get timestamp
            const timeEl = el.querySelector('time, [data-tid*="time"], [class*="timestamp"]');
            let timestamp = new Date().toISOString();
            if (timeEl) {
                timestamp = timeEl.getAttribute('datetime') || 
                           timeEl.getAttribute('title') || 
                           timeEl.innerText;
            }

            // Get sender
            const senderEl = el.querySelector(
                '[data-tid="message-author"], ' +
                '[class*="author"], ' +
                '[class*="sender"], ' +
                'button[aria-label*="name"]'
            );
            const sender = senderEl ? senderEl.innerText.trim() : 'You';

            // Get links
            const linkEls = el.querySelectorAll('a[href^="http"]');
            const links = Array.from(linkEls).map(a => a.href).filter(h => h);

            // Get attachments
            const attachEls = el.querySelectorAll(
                '[data-tid*="attachment"], ' +
                '[class*="attachment"], ' +
                'a[href*="sharepoint"], ' +
                'a[href*="onedrive"]'
            );
            const attachments = Array.from(attachEls).map(a => ({
                filename: a.innerText.trim() || 'file',
                url: a.href || ''
            }));

            messages.push({
                id: `msg-${messages.length + 1}`,
                timestamp: timestamp,
                content: content,
                sender: sender === 'You' ? 'Anant Gajanan Gabhane' : sender,
                chatId: 'self-chat',
                attachments: attachments,
                links: links
            });
        } catch (err) {
            console.warn('Error:', err);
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
    console.log('\nCopy this JSON and save as teams_export.json:\n');
    console.log(json);
    
    // Try clipboard
    navigator.clipboard.writeText(json).then(() => {
        console.log('\n✓ Also copied to clipboard!');
    }).catch(() => {
        console.log('\n(Copy the JSON above manually)');
    });

    // Store globally
    window.__teamsExport = messages;
})();
