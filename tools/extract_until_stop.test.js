const assert = require('assert');
const fs = require('fs');
const vm = require('vm');

function emptyList() {
    return [];
}

function makeMessage(content, timestamp) {
    const body = {
        innerText: content,
        querySelectorAll: emptyList
    };

    return {
        scrollHeight: 10,
        clientHeight: 10,
        parentElement: null,
        querySelector(selector) {
            if (selector === '[data-tid="chat-pane-message"]') return body;
            if (selector === '[data-tid="message-author-name"]') return { innerText: 'Anant Gajanan Gabhane' };
            if (selector === 'time') return { getAttribute: () => timestamp };
            return null;
        }
    };
}

async function runExtractor(messagesByPage) {
    let page = 0;
    const scroller = {
        scrollHeight: 1000,
        clientHeight: 300,
        parentElement: null,
        _scrollTop: 500,
        get scrollTop() {
            return this._scrollTop;
        },
        set scrollTop(value) {
            this._scrollTop = value;
            if (value === 0 && page < messagesByPage.length - 1) page += 1;
        }
    };

    for (const pageMessages of messagesByPage) {
        for (const message of pageMessages) message.parentElement = scroller;
    }

    const document = {
        body: {
            appendChild() {},
            removeChild() {}
        },
        createElement() {
            return { click() {} };
        },
        querySelector(selector) {
            if (selector.includes('.fui-unstable-ChatItem')) return messagesByPage[page][0];
            return null;
        },
        querySelectorAll(selector) {
            if (selector === '.fui-unstable-ChatItem') return messagesByPage[page];
            return [];
        }
    };

    const context = {
        Blob: function Blob() {},
        Date,
        URL: { createObjectURL: () => 'blob:test', revokeObjectURL() {} },
        console: { log() {}, error() {}, warn() {} },
        document,
        navigator: {},
        setTimeout: (callback) => {
            callback();
            return 0;
        },
        window: { getComputedStyle: () => ({ overflowY: 'auto' }) }
    };
    context.window.window = context.window;

    const script = fs.readFileSync('tools/extract_until_stop.js', 'utf8');
    const result = vm.runInNewContext(script, context);
    if (result && typeof result.then === 'function') await result;

    return context.window.__teamsExport || [];
}

(async function testContinuesWhenTeamsKeepsScrollHeightFixed() {
    const messages = await runExtractor([
        [makeMessage('newest message', '2026-07-29T06:40:36.864Z')],
        [makeMessage('middle message', '2026-07-01T06:40:36.864Z')],
        [makeMessage('python3 env local register', '2025-05-09T23:00:00.000Z')]
    ]);

    assert.deepStrictEqual(Array.from(messages, msg => msg.content), [
        'python3 env local register',
        'middle message',
        'newest message'
    ]);
    console.log('extract_until_stop scrolls through fixed-height Teams pages');
})();

(async function testKeepsTryingThroughTeamsHistoryStalls() {
    const messages = await runExtractor([
        [makeMessage('newest message', '2026-07-29T06:40:36.864Z')],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [],
        [makeMessage('python3 env local register', '2025-05-09T23:00:00.000Z')]
    ]);

    assert.deepStrictEqual(Array.from(messages, msg => msg.content), [
        'python3 env local register',
        'newest message'
    ]);
    console.log('extract_until_stop keeps trying through Teams history stalls');
})();
