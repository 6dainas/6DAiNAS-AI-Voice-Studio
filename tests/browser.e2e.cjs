// Manual check with a real Chromium and its fake microphone. Needs Playwright; not part of CI.
// Usage: node tests/browser.e2e.cjs OUTPUT_DIR   (saves reference.webm and voice-profile.json there)
const assert=require("node:assert/strict"),path=require("node:path"),{pathToFileURL}=require("node:url");
const {chromium}=require("playwright");
const out=process.argv[2];if(!out)throw new Error("Give an output directory outside Git");
(async()=>{
  const browser=await chromium.launch({args:["--use-fake-device-for-media-stream","--use-fake-ui-for-media-stream"]});
  try{
    const page=await (await browser.newContext({acceptDownloads:true})).newPage();
    const errors=[];page.on("pageerror",e=>errors.push(e.message));page.on("console",m=>{if(m.type()==="error")errors.push(m.text());});
    const save=async id=>{const [d]=await Promise.all([page.waitForEvent("download"),page.click(id)]);await d.saveAs(path.join(out,d.suggestedFilename()));};
    await page.goto(pathToFileURL(path.join(__dirname,"..","web","index.html")).href);
    assert.equal(await page.isDisabled("#record"),true);
    await page.check("#rights");await page.click("#record");
    await page.waitForFunction(()=>document.getElementById("recordStatus").textContent.startsWith("Recording"));
    await page.waitForTimeout(4000);await page.click("#stop");
    await page.waitForFunction(()=>document.getElementById("reference").readyState>=1);
    await save("#saveAudio");
    await page.fill("#name","My voice");await page.fill("#transcript","வணக்கம்");await page.fill("#script","இது ஒரு சோதனை");
    await save("#saveProfile");
    await page.uncheck("#rights");
    assert.equal(await page.isDisabled("#saveAudio"),true);assert.equal(await page.isDisabled("#saveProfile"),true);
    assert.equal(await page.getAttribute("#reference","src"),null);
    assert.deepEqual(errors,[]);
    console.log("Real browser record, export and permission withdrawal: passed (fake microphone).");
  }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1);});
