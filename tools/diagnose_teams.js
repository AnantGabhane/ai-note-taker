/**
 * Teams DOM Diagnostic
 * 
 * Run this first to discover how messages are structured in your Teams.
 * Paste in Sources → Snippets and run with Ctrl+Enter.
 */

(function() {
    'use strict';

    console.log('=== TEAMS DOM DIAGNOSTIC ===\n');

    // 1. Find all elements with "message" in attributes
    const messageAttrs = document.querySelectorAll('[class*="message"], [data-tid*="message"], [data-testid*="message"]');
    console.log(`Elements with "message" in class/data-tid: ${messageAttrs.length}`);
    
    if (messageAttrs.length > 0) {
        console.log('Sample:', messageAttrs[0]);
    }

    // 2. Find chat container
    const chatContainers = document.querySelectorAll('[class*="chat"], [data-tid*="chat"], [role="log"], [role="list"]');
    console.log(`\nChat containers found: ${chatContainers.length}`);
    chatContainers.forEach((el, i) => {
        console.log(`  ${i}: tag=${el.tagName}, class="${el.className?.substring(0, 60)}...", children=${el.children.length}`);
    });

    // 3. Find list items (messages are often list items)
    const listItems = document.querySelectorAll('[role="listitem"], li');
    console.log(`\nList items found: ${listItems.length}`);

    // 4. Find elements with ARIA labels mentioning message
    const ariaMessages = document.querySelectorAll('[aria-label*="message"], [aria-label*="Message"]');
    console.log(`\nARIA message elements: ${ariaMessages.length}`);

    // 5. Find all unique data-tid attributes
    const dataTids = new Set();
    document.querySelectorAll('[data-tid]').forEach(el => {
        dataTids.add(el.getAttribute('data-tid'));
    });
    console.log(`\nAll data-tid values (${dataTids.size} unique):`);
    const relevantTids = [...dataTids].filter(t => 
        t.includes('message') || t.includes('chat') || t.includes('bubble') || t.includes('text')
    );
    console.log('Relevant:', relevantTids);

    // 6. Find elements with text content (potential messages)
    const textBlocks = [];
    document.querySelectorAll('div, p, span').forEach(el => {
        const text = el.innerText?.trim();
        if (text && text.length > 10 && text.length < 1000 && el.children.length < 3) {
            textBlocks.push({
                tag: el.tagName,
                class: el.className?.substring(0, 40),
                text: text.substring(0, 60)
            });
        }
    });
    console.log(`\nText blocks (potential messages): ${textBlocks.length}`);
    console.log('Samples:', textBlocks.slice(0, 5));

    // 7. Find timestamp elements
    const times = document.querySelectorAll('time, [datetime], [class*="time"], [data-tid*="time"]');
    console.log(`\nTimestamp elements: ${times.length}`);
    if (times.length > 0) {
        console.log('Sample:', times[0].outerHTML.substring(0, 200));
    }

    console.log('\n=== END DIAGNOSTIC ===');
    console.log('Copy this output and share it so I can fix the extractor script.');
})();
