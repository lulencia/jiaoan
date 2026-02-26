const fs = require('fs');
const pdf = require('pdf-parse');
const path = require('path');

const filePaths = [
    'e:\\TRAE\\honglou\\一节完整课程从头到尾的AI对话提示词记录——以《红楼梦》为例.pdf',
    'e:\\TRAE\\honglou\\【教案】01红楼梦第一课时.pdf'
];

async function readPdf(filePath) {
    try {
        if (!fs.existsSync(filePath)) {
            console.error(`File not found: ${filePath}`);
            return;
        }
        const dataBuffer = fs.readFileSync(filePath);
        const data = await pdf(dataBuffer);
        console.log(`\n\n=== Content of ${path.basename(filePath)} ===\n`);
        console.log(data.text.substring(0, 5000)); // Limit output to 5000 chars
    } catch (error) {
        console.error(`Error reading ${filePath}:`, error.message);
    }
}

async function main() {
    console.log('Starting PDF reading...');
    for (const filePath of filePaths) {
        await readPdf(filePath);
    }
}

main();
