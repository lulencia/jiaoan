
const fs = require('fs');
const path = require('path');
const mammoth = require('mammoth');
const TurndownService = require('turndown');

const inputPath = path.join(__dirname, '六年级课程', '《汤姆·索亚历险记》阅读课教案 第一课时.docx');
const outputPath = path.join(__dirname, '六年级课程', '《汤姆·索亚历险记》阅读课教案 第一课时.md');

// Also save to the path user mentioned, just in case
const outputPathUser = path.join(__dirname, '《汤姆·索亚历险记》阅读课教案 第一课时.md');


console.log(`Reading file from: ${inputPath}`);

if (!fs.existsSync(inputPath)) {
    console.error(`Error: File not found at ${inputPath}`);
    process.exit(1);
}

mammoth.convertToHtml({path: inputPath})
    .then(function(result){
        const html = result.value; // The generated HTML
        const messages = result.messages; // Any messages, such as warnings during conversion
        
        const turndownService = new TurndownService();
        const markdown = turndownService.turndown(html);
        
        fs.writeFileSync(outputPath, markdown);
        console.log(`Successfully converted to ${outputPath}`);

        // fs.writeFileSync(outputPathUser, markdown);
        // console.log(`Also saved to ${outputPathUser}`);
    })
    .catch(function(error) {
        console.error(error);
        process.exit(1);
    });
