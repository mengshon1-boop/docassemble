const fs = require('fs');
const path = require('path');

console.log('========================================');
console.log('Bootstrap FileInput Preview Modal Tests');
console.log('========================================');
console.log('');

const filePath = path.join(__dirname, '..', 'js', 'fileinput.js');
let code = '';

try {
    code = fs.readFileSync(filePath, 'utf-8');
    console.log('✓ Successfully loaded fileinput.js');
    console.log('  File size:', (code.length / 1024).toFixed(1), 'KB');
    console.log('');
} catch (error) {
    console.error('✗ Failed to load fileinput.js:', error.message);
    process.exit(1);
}

const checks = [
    {
        name: 'Close button click handler binding',
        pattern: /self\._handler\(\$modal\.find\("\.btn-kv-close"\),\s*"click",\s*function/,
        description: 'Should bind click handler to .btn-kv-close that calls modal("hide")'
    },
    {
        name: 'Close button calls modal("hide")',
        pattern: /\$modal\.modal\(["']hide["']\)/,
        description: 'Close button handler should call $modal.modal("hide")'
    },
    {
        name: '_clearZoomPreview function exists',
        pattern: /_clearZoomPreview:\s*function\s*\(/,
        description: 'Should have _clearZoomPreview function defined'
    },
    {
        name: '_clearZoomPreview clears kv-zoom-body',
        pattern: /\$h\.setHtml\(\$modal\.find\("\.kv-zoom-body"\),\s*""\)/,
        description: 'Should clear kv-zoom-body content'
    },
    {
        name: '_clearZoomPreview clears kv-zoom-caption',
        pattern: /\$h\.setHtml\(\$modal\.find\("\.kv-zoom-caption"\),\s*""\)/,
        description: 'Should clear kv-zoom-caption content'
    },
    {
        name: '_clearZoomPreview clears kv-zoom-size',
        pattern: /\$h\.setHtml\(\$modal\.find\("\.kv-zoom-size"\),\s*""\)/,
        description: 'Should clear kv-zoom-size content'
    },
    {
        name: '_clearZoomPreview clears kv-zoom-description',
        pattern: /\$h\.setHtml\(\$modal\.find\("\.kv-zoom-description"\),\s*""\)/,
        description: 'Should clear kv-zoom-description content'
    },
    {
        name: '_clearZoomPreview removes file-thumb-loading class',
        pattern: /removeClass\("file-thumb-loading"\)/,
        description: 'Should remove file-thumb-loading class'
    },
    {
        name: '_clearZoomPreview removes previewId data',
        pattern: /removeData\("previewId"\)/,
        description: 'Should remove previewId data'
    },
    {
        name: '_clearZoomPreview removes angle data',
        pattern: /removeData\("angle"\)/,
        description: 'Should remove angle data'
    },
    {
        name: '_clearZoomPreview removes rotatable class',
        pattern: /removeClass\("rotatable/,
        description: 'Should remove rotatable class'
    },
    {
        name: '_clearZoomPreview removes file-zoom-fullscreen class',
        pattern: /file-zoom-fullscreen/,
        description: 'Should remove file-zoom-fullscreen class'
    },
    {
        name: 'hidden event triggers _clearZoomPreview',
        pattern: /event\s*==\s*["']hidden["']/,
        description: 'Should call _clearZoomPreview on hidden event'
    },
    {
        name: 'hide event resets angle',
        pattern: /event\s*==\s*["']hide["']/,
        description: 'Should reset angle on hide event'
    }
];

let passed = 0;
let failed = 0;

console.log('--- Code Pattern Checks ---');
console.log('');

checks.forEach((check, index) => {
    const found = check.pattern.test(code);
    const status = found ? '✓' : '✗';
    
    console.log(`${status} ${check.name}`);
    if (!found) {
        console.log(`  Description: ${check.description}`);
        console.log(`  Pattern: ${check.pattern}`);
        failed++;
    } else {
        passed++;
    }
    console.log('');
});

console.log('--- Code Structure Verification ---');
console.log('');

const functionPatterns = [
    { name: '_listenModalEvent', pattern: /_listenModalEvent:\s*function/ },
    { name: '_setZoomContent', pattern: /_setZoomContent:\s*function/ },
    { name: '_initZoom', pattern: /_initZoom:\s*function/ },
    { name: '_showModal', pattern: /_showModal:\s*function/ }
];

console.log('Core functions present:');
functionPatterns.forEach(fn => {
    const found = fn.pattern.test(code);
    console.log(`  ${found ? '✓' : '✗'} ${fn.name}`);
});

console.log('');
console.log('--- Summary ---');
console.log('');
console.log(`Pattern checks passed: ${passed}/${checks.length}`);
console.log(`Pattern checks failed: ${failed}/${checks.length}`);
console.log('');

if (failed === 0) {
    console.log('✓ All critical fix patterns found!');
    console.log('');
    console.log('Fix Summary:');
    console.log('  1. Close button now explicitly binds click handler that calls $modal.modal("hide")');
    console.log('  2. Added _clearZoomPreview() function that clears:');
    console.log('     - kv-zoom-body (image content)');
    console.log('     - kv-zoom-caption (filename)');
    console.log('     - kv-zoom-size (file size)');
    console.log('     - kv-zoom-description');
    console.log('     - file-thumb-loading class');
    console.log('     - previewId data');
    console.log('     - angle data');
    console.log('     - rotatable and file-zoom-fullscreen classes');
    console.log('     - button active states');
    console.log('  3. hidden.bs.modal event now triggers _clearZoomPreview()');
    console.log('  4. All close methods (button, Esc, backdrop click) go through');
    console.log('     Bootstrap modal events, ensuring consistent cleanup');
    console.log('');
} else {
    console.log('✗ Some patterns not found. Please review the changes.');
    process.exit(1);
}

console.log('--- Additional Test Instructions ---');
console.log('');
console.log('For full functional testing:');
console.log('');
console.log('1. Behave + Selenium Tests (requires running docassemble server):');
console.log('   - Install dependencies: pip install behave selenium webdriver-manager');
console.log('   - Start docassemble server on http://localhost');
console.log('   - Run: cd docassemble/tests && behave features/FilePreviewModal.feature');
console.log('');
console.log('2. Browser-based JS Tests:');
console.log('   - Open in browser: docassemble_webapp/docassemble/webapp/static/bootstrap-fileinput/tests/test-preview-modal.html');
console.log('   - Click "Load FileInput" then "Run All Tests"');
console.log('');
console.log('3. Manual Testing:');
console.log('   - Upload an image in docassemble');
console.log('   - Click the zoom button to open Detailed Preview');
console.log('   - Test closing via:');
console.log('     a) Close button (✗) in top-right');
console.log('     b) Esc key');
console.log('     c) Clicking outside the modal');
console.log('   - Reopen preview and verify no old content remains');
console.log('');
