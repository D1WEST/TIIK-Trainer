const assert=require('node:assert/strict'),fs=require('node:fs'),vm=require('node:vm'),path=require('node:path');
const core=require('../app/local-ocr-core.js');
for(const [w,h] of [[1200,800],[400,1800],[15,40]]){const s=core.size(w,h);assert(s.width%32===0&&s.height%32===0);assert(Math.max(s.width,s.height)<=960);}
const image={width:80,height:32,data:new Uint8ClampedArray(80*32*4).fill(255)};
const input=core.detectorInput(image);assert.deepEqual(input.dims,[1,3,32,96]);assert(Math.abs(input.data[32*96+30]-(1-.456)/.224)<.0001);
const probability=new Float32Array(80*32);for(let y=10;y<19;y++)for(let x=10;x<70;x++)probability[y*80+x]=.9;
const boxes=core.boxes(probability,80,32,160,64);assert.equal(boxes.length,1);assert(boxes[0].width>120&&boxes[0].height>18,'DB shrink region must expand back to a full line');
assert.deepEqual(core.boxes(new Float32Array(80*32),80,32,80,32),[]);
const box={points:[{x:0,y:0},{x:80,y:0},{x:80,y:32},{x:0,y:32}],width:80,height:32,cx:40,cy:16};
const rec=core.recognizerInput(image,box);assert.deepEqual(rec.dims,[1,3,48,640]);assert.equal(rec.data[20*640+50],1);assert.equal(rec.data[20*640+500],0,'padding follows Paddle normalization, not white pixel padding');
const ordered=core.rows([{...box,cx:100,cy:16},{...box,cx:40,cy:65},box]);assert.equal(ordered.length,2);assert.equal(ordered[0][0],box);
const other={...box,points:box.points.map(p=>({x:p.x+100,y:p.y})),cx:140};assert(core.lineBox([box,other]).width>=180,'preserve inter-word context');
function scores(ids,n){const data=new Float32Array(ids.length*n);ids.forEach((id,t)=>data[t*n+id]=.9);return data;}
assert.equal(core.decode(scores([0,1,1,0,1,2,3],4),[1,7,4],['','а','б',' ']).text,'ааб');
assert.throws(()=>core.decode(new Float32Array(12),[1,3,4],['','а']),/словарь/i);
const characters=JSON.parse(fs.readFileSync(path.join(__dirname,'../app/vendor/handwriting/characters.json'),'utf8'));assert.equal(characters.length,852);assert.equal(characters[0],'');assert.equal(characters.at(-1),' ');

async function workerContract(quality){
 const sent=[],urls=[];let released=0;
 const fakeOrt={env:{wasm:{}},Tensor:class{constructor(type,data,dims){this.data=data;this.dims=dims;}},InferenceSession:{create:async url=>{urls.push(url);const det=typeof url==='string'&&url.endsWith('detector.onnx');return {inputNames:['input'],outputNames:['output'],run:async()=>({output:det?{data:probability,dims:[1,1,32,80]}:{data:scores([1,0,2],4),dims:[1,3,4]}}),release:async()=>{released++;}};}}};
 const scope={URL,Uint8ClampedArray,Float32Array,performance,ort:fakeOrt,importScripts:()=>{},fetch:async url=>{assert(url.href.startsWith('https://example.test/repo/app/vendor/handwriting/'));if(url.href.endsWith('medium.json'))return {ok:true,json:async()=>({size:3,parts:[1,2,3].map(i=>({file:`recognizer-medium-${i}.bin`,size:1}))})};if(url.href.endsWith('.bin'))return {ok:true,arrayBuffer:async()=>new Uint8Array([Number(url.href.match(/medium-(\d)/)[1])]).buffer};return {ok:true,json:async()=>['','а','б',' ']};},self:{location:{href:'https://example.test/repo/app/local-ocr-worker.js'},TIIK_LOCAL_OCR_CORE:core,postMessage:m=>sent.push(m)}};
 vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../app/local-ocr-worker.js'),'utf8'),scope);
 await scope.self.onmessage({data:{width:80,height:32,pixels:image.data.buffer,quality}});
 assert.equal(fakeOrt.env.wasm.numThreads,1);assert.equal(fakeOrt.env.wasm.proxy,false);assert.equal(fakeOrt.env.wasm.wasmPaths,'https://example.test/repo/app/vendor/handwriting/');
 assert(urls.filter(url=>typeof url==='string').every(url=>url.startsWith('https://example.test/repo/app/vendor/handwriting/')));
 if(quality==='fast')assert(urls[1].endsWith('recognizer.onnx'));else assert.deepEqual(Array.from(urls[1]),[1,2,3]);
 assert.equal(sent.find(m=>m.type==='result')?.text,'аб');assert.equal(released,2);
}
async function cancellation(){
 const workers=[];let behavior='result';
 class FakeWorker{constructor(url){assert.equal(url.href,'https://example.test/repo/app/local-ocr-worker.js');workers.push(this);}terminate(){this.terminated=true;}postMessage(message){assert.equal(message.quality,'fast');if(behavior==='result')queueMicrotask(()=>this.onmessage({data:{type:'result',text:'Локальный текст'}}));}}
 const scope={window:{},URL,location:{protocol:'https:'},Worker:FakeWorker,WebAssembly,Image:class{width=80;height=32;decode(){return Promise.resolve();}},setTimeout,clearTimeout,document:{baseURI:'https://example.test/repo/app/',createElement:()=>({getContext:()=>({drawImage(){},getImageData:()=>({data:image.data})})})}};
 vm.runInNewContext(fs.readFileSync(path.join(__dirname,'../app/local-ocr.js'),'utf8'),scope);
 const engine=scope.window.TIIK_LOCAL_OCR;assert.equal(await engine.recognize('data:image/jpeg;base64,AA==',()=>{},'fast'),'Локальный текст');assert(workers[0].terminated);
 behavior='pending';const pending=engine.recognize('data:image/jpeg;base64,AA==',()=>{},'fast');await new Promise(resolve=>setImmediate(resolve));const aborted=assert.rejects(pending,/Отменено/);engine.cancel();await aborted;assert(workers[1].terminated);
}
(async()=>{await workerContract('fast');await workerContract('accurate');await cancellation();console.log('PASS: neural OCR normalization, line geometry/order/context, CTC decoding, both local model paths, single-thread WASM, cancellation and worker cleanup.');})().catch(e=>{console.error(e);process.exitCode=1;});
