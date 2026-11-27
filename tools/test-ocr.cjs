const assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
let sent,mode='ok',terminated=0;
const context={window:{},document:{baseURI:'https://example.test/trainer/app/'},URL,AbortController,fetch:async(url,options)=>{sent={url,options};return mode==='quota'?{ok:false,status:429}:mode==='empty'?{ok:true,json:async()=>({candidates:[]})}:{ok:true,json:async()=>({candidates:[{content:{parts:[{text:'Условие задания'}]}}]})};}};
vm.runInNewContext(fs.readFileSync(require.resolve('../app/ocr.js'),'utf8'),context);
(async()=>{
 const O=context.window.TIIK_OCR;
 await assert.rejects(()=>O.handwriting('data:image/jpeg;base64,AA==','','model'),/ключ/);assert.equal(sent,undefined);
 await assert.rejects(()=>O.handwriting('data:image/jpeg;base64,AA==','fake-key','../bad'),/имя/);assert.equal(sent,undefined);
 assert.equal(await O.handwriting('data:image/jpeg;base64,AA==','fake-key','gemini-test'), 'Условие задания');
 assert.equal(sent.url,'https://generativelanguage.googleapis.com/v1beta/models/gemini-test:generateContent');
 assert.equal(sent.options.headers['x-goog-api-key'],'fake-key');assert(!sent.url.includes('fake-key'));
 const body=JSON.parse(sent.options.body);assert.equal(body.contents[0].parts[1].inline_data.data,'AA==');
 assert.equal(body.contents[0].parts[1].inline_data.mime_type,'image/jpeg');
 mode='quota';await assert.rejects(()=>O.handwriting('data:image/jpeg;base64,AA==','fake-key','gemini-test'),/лимит/);
 mode='empty';await assert.rejects(()=>O.handwriting('data:image/jpeg;base64,AA==','fake-key','gemini-test'),/не вернула/);
 await assert.rejects(()=>O.photo({size:26*1024*1024,type:'image/jpeg'}),/25 МБ/);
 await assert.rejects(()=>O.photo({size:100,type:'image/svg+xml'}),/JPG/);
 // Local engine URLs stay under the app prefix, including GitHub Pages deployment.
 context.document.createElement=()=>({remove(){}});context.document.head={append:script=>script.onload()};
 context.Tesseract={createWorker:async(languages,oem,options)=>{
  assert.deepEqual(Array.from(languages),['rus','eng']);assert.equal(oem,1);
  for(const path of ['workerPath','corePath','langPath'])assert(options[path].startsWith('https://example.test/trainer/app/vendor/ocr/'));
  assert.equal(options.gzip,false);assert.equal(options.workerBlobURL,false);
  return {setParameters:async()=>{},recognize:async()=>({data:{text:' Локальный текст '}}),terminate:async()=>{terminated++;}};
 }};
 assert.equal(await O.recognize('data:image/jpeg;base64,AA==',()=>{}),'Локальный текст');assert.equal(terminated,1);
 await O.cancel();
 console.log('PASS: optional Gemini request contract and failures (mock), key validation, local-only OCR paths, worker cleanup, image validation. No live cloud call.');
})().catch(e=>{console.error(e);process.exitCode=1;});
