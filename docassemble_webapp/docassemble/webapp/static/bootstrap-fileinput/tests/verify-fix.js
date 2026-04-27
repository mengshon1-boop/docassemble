/**
 * Bootstrap FileInput Preview Modal Fix - Test Verification
 * 
 * This script verifies that the preview modal close logic fixes are correctly applied.
 * It extracts the _clearZoomPreview function and verifies all cleanup operations.
 */

const fs = require('fs');
const path = require('path');

console.log('='.repeat(80));
console.log('Bootstrap FileInput Preview Modal Fix - Test Verification');
console.log('='.repeat(80));
console.log('');

const filePath = path.join(__dirname, '..', 'js', 'fileinput.js');
let code = '';

try {
    code = fs.readFileSync(filePath, 'utf-8');
    console.log('[INFO] Successfully loaded fileinput.js');
    console.log(`[INFO] File size: ${(code.length / 1024).toFixed(1)} KB`);
    console.log('');
} catch (error) {
    console.error('[ERROR] Failed to load fileinput.js:', error.message);
    process.exit(1);
}

const testResults = {
    passed: 0,
    failed: 0,
    tests: []
};

function runTest(name, description, testFn) {
    console.log(`[TEST] ${name}`);
    console.log(`       ${description}`);
    
    try {
        const result = testFn();
        if (result.passed) {
            console.log(`       ✓ PASSED: ${result.message}`);
            testResults.passed++;
        } else {
            console.log(`       ✗ FAILED: ${result.message}`);
            testResults.failed++;
        }
        testResults.tests.push({ name, description, passed: result.passed, message: result.message });
    } catch (error) {
        console.log(`       ✗ ERROR: ${error.message}`);
        testResults.failed++;
        testResults.tests.push({ name, description, passed: false, message: `Exception: ${error.message}` });
    }
    console.log('');
}

function extractFunctionBody(functionName) {
    const pattern = new RegExp(`${functionName}:\\s*function\\s*\\(\\s*\\)\\s*\\{([\\s\\S]*?)\\n\\s{4,8}\\},\\s*\\n`);
    const match = code.match(pattern);
    return match ? match[1] : null;
}

// Extract _clearZoomPreview function body
const clearZoomPreviewBody = extractFunctionBody('_clearZoomPreview');

console.log('[INFO] Extracted _clearZoomPreview function:');
if (clearZoomPreviewBody) {
    console.log(`[INFO]   Body length: ${clearZoomPreviewBody.length} chars`);
} else {
    console.log('[INFO]   Failed to extract function body with first pattern');
    // Try alternative pattern
    const altPattern = /_clearZoomPreview:\s*function\s*\(\)\s*\{([\s\S]*?)\n\s{4,8}_initZoom/;
    const altMatch = code.match(altPattern);
    if (altMatch) {
        console.log('[INFO]   Successfully extracted with alternative pattern');
    }
}
console.log('');

// ============================================
// Test Group 1: Close Button Fix
// ============================================

console.log('-'.repeat(80));
console.log('Test Group 1: Close Button Fix');
console.log('-'.repeat(80));
console.log('');

runTest(
    'Close button has explicit click handler',
    'Verify that .btn-kv-close has an explicit click handler binding',
    () => {
        const found = /self\._handler\(\$modal\.find\(\s*["']\.btn-kv-close["']\s*\),\s*["']click["']/.test(code);
        return {
            passed: found,
            message: found ? 'Found click handler binding for .btn-kv-close' 
                           : 'Missing explicit click handler for .btn-kv-close'
        };
    }
);

runTest(
    'Close button calls $modal.modal("hide")',
    'Verify that clicking close button triggers $modal.modal("hide")',
    () => {
        const handlerSection = code.match(
            /_handler\(\$modal\.find\(\s*["']\.btn-kv-close["']\s*\),\s*["']click["'],\s*function\s*\(\)\s*\{([\s\S]*?)\}\s*\);/
        );
        
        if (!handlerSection) {
            return { passed: false, message: 'Could not find close button handler section' };
        }
        
        const callsHide = /\$modal\.modal\(\s*["']hide["']\s*\)/.test(handlerSection[0]);
        return {
            passed: callsHide,
            message: callsHide ? 'Close button handler calls $modal.modal("hide")'
                               : 'Close button handler does not call $modal.modal("hide")'
        };
    }
);

// ============================================
// Test Group 2: State Cleanup Fix
// ============================================

console.log('-'.repeat(80));
console.log('Test Group 2: State Cleanup Fix');
console.log('-'.repeat(80));
console.log('');

runTest(
    '_clearZoomPreview function exists',
    'Verify that _clearZoomPreview function is defined',
    () => {
        const found = /_clearZoomPreview:\s*function\s*\(/.test(code);
        return {
            passed: found,
            message: found ? 'Found _clearZoomPreview function definition'
                           : 'Missing _clearZoomPreview function'
        };
    }
);

// Search in the entire code for these patterns within _clearZoomPreview context
const clearZoomSection = code.match(
    /_clearZoomPreview:\s*function\s*\(\s*\)\s*\{([\s\S]*?)\n\s{4,8}[a-zA-Z_]+:\s*function/
);
const fnBody = clearZoomSection ? clearZoomSection[1] : '';

console.log(`[DEBUG] Searching in _clearZoomPreview body (${fnBody.length} chars)`);
console.log('');

runTest(
    '_clearZoomPreview clears .kv-zoom-body',
    'Verify that _clearZoomPreview clears the image content',
    () => {
        const found = /\$h\.setHtml\(\$modal\.find\(\s*["']\.kv-zoom-body["']\s*\),\s*["'"]\s*["'"]\)/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Clears .kv-zoom-body (image content)'
                           : 'Does not clear .kv-zoom-body'
        };
    }
);

runTest(
    '_clearZoomPreview clears .kv-zoom-caption',
    'Verify that _clearZoomPreview clears the filename',
    () => {
        const found = /\$h\.setHtml\(\$modal\.find\(\s*["']\.kv-zoom-caption["']\s*\),\s*["'"]\s*["'"]\)/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Clears .kv-zoom-caption (filename)'
                           : 'Does not clear .kv-zoom-caption'
        };
    }
);

runTest(
    '_clearZoomPreview clears .kv-zoom-size',
    'Verify that _clearZoomPreview clears the file size',
    () => {
        const found = /\$h\.setHtml\(\$modal\.find\(\s*["']\.kv-zoom-size["']\s*\),\s*["'"]\s*["'"]\)/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Clears .kv-zoom-size (file size)'
                           : 'Does not clear .kv-zoom-size'
        };
    }
);

runTest(
    '_clearZoomPreview clears .kv-zoom-description',
    'Verify that _clearZoomPreview clears the description',
    () => {
        const found = /\$h\.setHtml\(\$modal\.find\(\s*["']\.kv-zoom-description["']\s*\),\s*["'"]\s*["'"]\)/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Clears .kv-zoom-description'
                           : 'Does not clear .kv-zoom-description'
        };
    }
);

runTest(
    '_clearZoomPreview removes file-thumb-loading class',
    'Verify that _clearZoomPreview removes loading state',
    () => {
        const found = /removeClass\(\s*["']file-thumb-loading["']\s*\)/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Removes file-thumb-loading class'
                           : 'Does not remove file-thumb-loading class'
        };
    }
);

runTest(
    '_clearZoomPreview removes previewId data',
    'Verify that _clearZoomPreview removes previewId data attribute',
    () => {
        const found = /removeData\(\s*["']previewId["']\s*\)/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Removes previewId data'
                           : 'Does not remove previewId data'
        };
    }
);

runTest(
    '_clearZoomPreview removes angle data',
    'Verify that _clearZoomPreview removes angle data attribute',
    () => {
        const found = /removeData\(\s*["']angle["']\s*\)/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Removes angle data'
                           : 'Does not remove angle data'
        };
    }
);

runTest(
    '_clearZoomPreview removes rotatable class',
    'Verify that _clearZoomPreview removes rotatable class',
    () => {
        const found = /removeClass\([^)]*rotatable/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Removes rotatable class'
                           : 'Does not remove rotatable class'
        };
    }
);

runTest(
    '_clearZoomPreview removes file-zoom-fullscreen class',
    'Verify that _clearZoomPreview removes fullscreen class',
    () => {
        const found = /removeClass\([^)]*file-zoom-fullscreen/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Removes file-zoom-fullscreen class'
                           : 'Does not remove file-zoom-fullscreen class'
        };
    }
);

runTest(
    '_clearZoomPreview removes button active states',
    'Verify that _clearZoomPreview removes button active classes',
    () => {
        const found = /\.btn-kv-fullscreen[^}]*?removeClass\(\s*["']active["']/.test(fnBody);
        return {
            passed: found,
            message: found ? 'Removes button active states'
                           : 'Does not remove button active states'
        };
    }
);

// ============================================
// Test Group 3: Event Flow Integration
// ============================================

console.log('-'.repeat(80));
console.log('Test Group 3: Event Flow Integration');
console.log('-'.repeat(80));
console.log('');

// Extract _listenModalEvent function
const listenEventSection = code.match(
    /_listenModalEvent:\s*function\s*\(\s*event\s*\)\s*\{([\s\S]*?)\n\s{4,8}[a-zA-Z_]+:\s*function/
);
const listenEventBody = listenEventSection ? listenEventSection[1] : '';

runTest(
    'hide event resets angle data',
    'Verify that hide.bs.modal event resets angle data to 0',
    () => {
        const found = /event\s*==\s*["']hide["'][\s\S]{0,200}\$modal\.data\(\s*["']angle["']\s*,\s*0\s*\)/.test(listenEventBody);
        return {
            passed: found,
            message: found ? 'hide.bs.modal resets angle to 0'
                           : 'hide.bs.modal does not reset angle'
        };
    }
);

runTest(
    'hidden event triggers _clearZoomPreview',
    'Verify that hidden.bs.modal event calls _clearZoomPreview',
    () => {
        const found = /event\s*==\s*["']hidden["'][\s\S]{0,200}self\._clearZoomPreview\(\)/.test(listenEventBody);
        return {
            passed: found,
            message: found ? 'hidden.bs.modal triggers _clearZoomPreview() - All close methods will clean up state!'
                           : 'hidden.bs.modal does NOT trigger _clearZoomPreview()'
        };
    }
);

// ============================================
// Summary
// ============================================

console.log('-'.repeat(80));
console.log('Test Summary');
console.log('-'.repeat(80));
console.log('');
console.log(`Total Tests: ${testResults.passed + testResults.failed}`);
console.log(`  Passed: ${testResults.passed}`);
console.log(`  Failed: ${testResults.failed}`);
console.log('');

if (testResults.failed === 0) {
    console.log('✓ All tests passed!');
    console.log('');
    console.log('='.repeat(80));
    console.log('Fix Verification Complete');
    console.log('='.repeat(80));
    console.log('');
    console.log('The following fixes have been verified:');
    console.log('');
    console.log('1. CLOSE BUTTON FIX:');
    console.log('   - .btn-kv-close now has explicit click handler');
    console.log('   - Handler calls $modal.modal("hide")');
    console.log('');
    console.log('2. STATE CLEANUP FIX:');
    console.log('   - New _clearZoomPreview() function clears:');
    console.log('     * .kv-zoom-body (image content)');
    console.log('     * .kv-zoom-caption (filename)');
    console.log('     * .kv-zoom-size (file size)');
    console.log('     * .kv-zoom-description');
    console.log('     * file-thumb-loading class');
    console.log('     * previewId data attribute');
    console.log('     * angle data attribute');
    console.log('     * rotatable class');
    console.log('     * file-zoom-fullscreen class');
    console.log('     * button active states');
    console.log('');
    console.log('3. EVENT FLOW INTEGRATION:');
    console.log('   - hide.bs.modal event resets angle to 0');
    console.log('   - hidden.bs.modal event triggers _clearZoomPreview()');
    console.log('   - All close methods go through the same cleanup:');
    console.log('     a) Close button click → modal("hide") → hidden event → _clearZoomPreview()');
    console.log('     b) Esc key → Bootstrap modal close → hidden event → _clearZoomPreview()');
    console.log('     c) Backdrop click → Bootstrap modal close → hidden event → _clearZoomPreview()');
    console.log('');
} else {
    console.log('✗ Some tests failed!');
    console.log('');
    console.log('Failed tests:');
    testResults.tests.filter(t => !t.passed).forEach(t => {
        console.log(`  - ${t.name}: ${t.message}`);
    });
    console.log('');
    
    // Debug: show the extracted function body
    if (fnBody) {
        console.log('Debug: _clearZoomPreview function body:');
        console.log(fnBody.substring(0, 1000));
        console.log('...');
    }
    
    process.exit(1);
}

// ============================================
// Test Files Information
// ============================================

console.log('='.repeat(80));
console.log('Test Files Information');
console.log('='.repeat(80));
console.log('');
console.log('1. CODE VERIFICATION (This Script):');
console.log('   Location: docassemble_webapp/docassemble/webapp/static/bootstrap-fileinput/tests/verify-fix.js');
console.log('   Run: node verify-fix.js');
console.log('');
console.log('2. BEHAVE + SELENIUM TESTS (E2E):');
console.log('   Feature:  docassemble/tests/features/FilePreviewModal.feature');
console.log('   Steps:    docassemble/tests/features/steps/docassemble.py (lines 690+)');
console.log('   Test Images:');
console.log('     - docassemble/tests/testfile.png');
console.log('     - docassemble/tests/testfile2.png');
console.log('');
console.log('   Behave Test Coverage:');
console.log('   - Close button click hides modal and cleans state');
console.log('   - Esc key hides modal and triggers same cleanup');
console.log('   - Backdrop click hides modal and triggers same cleanup');
console.log('   - Reopening preview does not show old content');
console.log('   - All state items are verified cleared:');
console.log('     * preview modal hidden');
console.log('     * preview body empty');
console.log('     * preview caption empty');
console.log('     * preview size empty');
console.log('     * file-thumb-loading class not present');
console.log('     * modal previewId data cleared');
console.log('     * modal angle data cleared');
console.log('     * rotatable class removed');
console.log('     * file-zoom-fullscreen class removed');
console.log('');
console.log('   Requirements for Behave Tests:');
console.log('   - Python 3.x');
console.log('   - pip install behave selenium webdriver-manager');
console.log('   - Chrome browser');
console.log('   - docassemble server running on http://localhost');
console.log('');
console.log('   Run Command:');
console.log('   cd docassemble/tests');
console.log('   behave features/FilePreviewModal.feature');
console.log('');
console.log('='.repeat(80));
