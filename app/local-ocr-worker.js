/* All models and runtime assets are same-origin; no cloud, WebGPU or COOP headers. */
'use strict';
importScripts('./vendor/handwriting/ort.wasm.min.js','./local-ocr-core.js');
const base=new URL('./vendor/handwriting/',self.location.href),core=self.TIIK_LOCAL_OCR_CORE;
ort.env.wasm.wasmPaths=base.href;
ort.env.wasm.numThreads=1;
ort.env.wasm.proxy=false;
ort.env.logLevel='error';
const progress=text=>self.postMessage({type:'progress',text});
async function recognitionSession(quality,options){
  if(quality==='fast')return ort.InferenceSession.create(new URL('recognizer.onnx',base).href,options);
  const response=await fetch(new URL('medium.json',base));if(!response.ok)throw Error('Не загружено описание модели.');const descriptor=await response.json();
  if(!Number.isInteger(descriptor.size)||descriptor.size<1||descriptor.size>80*1024*1024||!Array.isArray(descriptor.parts)||descriptor.parts.length!==3)throw Error('Повреждено описание модели.');
  const bytes=new Uint8Array(descriptor.size);let offset=0;
  for(const [i,part] of descriptor.parts.entries()){
    if(!/^recognizer-medium-[1-3]\.bin$/.test(part.file))throw Error('Некорректный файл модели.');progress(`Загружаем точную модель: ${i+1} из 3…`);
    const response=await fetch(new URL(part.file,base));if(!response.ok)throw Error('Не загружена часть модели. Обнови офлайн-копию.');const chunk=new Uint8Array(await response.arrayBuffer());
    if(chunk.length!==part.size||offset+chunk.length>bytes.length)throw Error('Неполный файл модели.');bytes.set(chunk,offset);offset+=chunk.length;
  }
  if(offset!==bytes.length)throw Error('Модель загружена не полностью.');
  return ort.InferenceSession.create(bytes,options);
}
self.onmessage=async({data:request})=>{
  let detector,recognizer;
  try{
    const started=performance.now();progress('Готовим локальную нейросеть…');
    const response=await fetch(new URL('characters.json',base));if(!response.ok)throw Error('Не загружен словарь модели.');const characters=await response.json();
    const options={executionProviders:['wasm'],graphOptimizationLevel:'all'};
    detector=await ort.InferenceSession.create(new URL('detector.onnx',base).href,options);
    recognizer=await recognitionSession(request.quality,options);
    const image={width:request.width,height:request.height,data:new Uint8ClampedArray(request.pixels)};
    progress('Находим строки на фото…');const input=core.detectorInput(image),found=await detector.run({[detector.inputNames[0]]:new ort.Tensor('float32',input.data,input.dims)}),map=found[detector.outputNames[0]],height=map.dims.at(-2),width=map.dims.at(-1);
    const boxes=core.boxes(map.data,width,height,image.width,image.height);if(boxes.length>180)throw Error('На фото слишком много текста. Сними только само задание крупнее.');const rows=core.rows(boxes),lines=[];let done=0;
    for(const row of rows){progress(`Читаем рукопись: строка ${++done} из ${rows.length}`);const input=core.recognizerInput(image,core.lineBox(row)),output=await recognizer.run({[recognizer.inputNames[0]]:new ort.Tensor('float32',input.data,input.dims)}),tensor=output[recognizer.outputNames[0]],decoded=core.decode(tensor.data,tensor.dims,characters);if(decoded.text&&decoded.confidence>=.2)lines.push(decoded.text);}
    self.postMessage({type:'result',text:lines.join('\n'),lines:lines.length,elapsedMs:Math.round(performance.now()-started)});
  }catch(error){self.postMessage({type:'error',message:error.message||'Не удалось запустить локальную модель.'});}
  finally{await detector?.release();await recognizer?.release();}
};
