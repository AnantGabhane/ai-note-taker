/**
 * Deep Diagnostic - Inspect single ChatItem structure
 */

(function() {
    'use strict';

    const chatItems = document.querySelectorAll('.fui-unstable-ChatItem');
    
    if (chatItems.length === 0) {
        console.error('No chat items found');
        return;
    }

    // Inspect the last chat item in detail
    const lastItem = chatItems[chatItems.length - 1];
    
    console.log('=== LAST CHAT ITEM STRUCTURE ===');
    console.log('Outer HTML (first 2000 chars):');
    console.log(lastItem.outerHTML.substring(0, 2000));
    
    console.log('\n=== ALL CHILDREN ===');
    const allChildren = lastItem.querySelectorAll('*');
    allChildren.forEach((el, i) => {
        const tag = el.tagName;
        const cls = el.className ? el.className.toString().substring(0, 80) : '';
        const tid = el.getAttribute('data-tid') || '';
        const text = el.innerText?.trim().substring(0, 50) || '';
        
        if (tid || cls.includes('message') || cls.includes('body') || cls.includes('author') || cls.includes('time') || text) {
            console.log(`${i}: <${tag}> data-tid="${tid}" class="${cls}" text="${text}"`);
        }
    });

    console.log('\n=== TEXT CONTENT ===');
    console.log(lastItem.innerText?.trim().substring(0, 500));

    console.log('\n=== END DIAGNOSTIC ===');
})();
