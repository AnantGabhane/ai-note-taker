/**
 * Teams Chat Extractor
 * 
 * Run this in the browser console while viewing a Teams chat.
 * It will extract all visible messages and copy them to clipboard as JSON.
 * 
 * Usage:
 * 1. Open https://teams.microsoft.com in your browser
 * 2. Navigate to the chat you want to export
 * 3. Scroll to load all messages you want to capture
 * 4. Open Developer Tools (F12)
 * 5. Paste this script in the Console tab
 * 6. Press Enter
 * 7. Messages will be copied to clipboard
 */

(function() {
    'use strict';

    // Find all message elements
    const messageElements = document.querySelectorAll('[data-tid="message"]');
    
    if (messageElements.length === 0) {
        // Try alternative selectors for different Teams versions
        const altSelectors = [
            '.ts-message-list-item',
            '[class*="message"]',
            '[role="listitem"]'
        ];
        
        let found = false;
        for (const selector of altSelectors) {
            const elements = document.querySelectorAll(selector);
            if (elements.length > 0) {
                console.log(`Found ${elements.length} messages with selector: ${selector}`);
                found = true;
                break;
            }
        }
        
        if (!found) {
            console.error('Could not find messages. Make sure you are viewing a chat in Teams.');
            return;
        }
    }

    const messages = [];
    const seen = new Set();

    messageElements.forEach(el => {
        try {
            // Extract message content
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

    if (messages.length === 0) {
        console.error('No messages extracted. Try scrolling to load more messages first.');
        return;
    }

    // Copy to clipboard
    const json = JSON.stringify(messages, null, 2);
    navigator.clipboard.writeText(json).then(() => {
        console.log(`Successfully extracted ${messages.length} messages!`);
        console.log('Messages copied to clipboard.');
        console.log('Save to a file named "teams_export.json"');
    }).catch(err => {
        console.error('Failed to copy to clipboard:', err);
        console.log('Messages (copy manually):', json);
    });

    // Also expose for manual copying
    window.__teamsExport = messages;
    console.log('Messages also available at window.__teamsExport');
})();
