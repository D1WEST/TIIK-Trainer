/* One disposable worker per photo keeps neural inference away from the UI. */
window.TIIK_LOCAL_OCR=(()=>{
  let active=null,generation=0;
  function cancel(){generation++;if(active){const job=active;active=null;job.worker.terminate();clearTimeout(job.timeout);job.reject(Error('Отменено'));}}
  async function recognize(data,onProgress,quality='accurate'){
    cancel();const token=generation;
    if(location.protocol==='file:')throw Error('Для OCR открой приложение через «Запустить.cmd» или установленную HTTPS-версию.');
    if(typeof Worker==='undefined'||typeof WebAssembly==='undefined')throw Error('Этот браузер не поддерживает локальную модель. Попробуй современный Chrome или режим «Печатный».');
    onProgress('Открываем фото для нейросети…');const image=new Image();image.src=data;await image.decode();if(token!==generation)throw Error('Отменено');
    const scale=Math.min(1,1800/Math.max(image.width,image.height)),canvas=document.createElement('canvas');canvas.width=Math.round(image.width*scale);canvas.height=Math.round(image.height*scale);const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(image,0,0,canvas.width,canvas.height);const pixels=ctx.getImageData(0,0,canvas.width,canvas.height);
    return new Promise((resolve,reject)=>{
      const worker=new Worker(new URL('./local-ocr-worker.js',document.baseURI));
      const finish=(error,text)=>{if(active?.worker!==worker)return;clearTimeout(active.timeout);active=null;worker.terminate();error?reject(error):resolve(text);};
      const timeout=setTimeout(()=>finish(Error('Распознавание заняло слишком много времени. Сними меньше текста или используй режим «Печатный».')),180000);
      active={worker,reject,timeout};
      worker.onmessage=({data:message})=>{if(active?.worker!==worker)return;if(message.type==='progress')onProgress(message.text);else if(message.type==='result')finish(null,message.text);else if(message.type==='error')finish(Error('Локальная модель: '+message.message+' Можно выбрать режим «Печатный».'));};
      worker.onerror=()=>finish(Error('Не удалось загрузить локальную модель. Обнови приложение с интернетом и дождись готовности офлайн-копии. Можно выбрать режим «Печатный».'));
      worker.postMessage({quality:quality==='fast'?'fast':'accurate',width:canvas.width,height:canvas.height,pixels:pixels.data.buffer},[pixels.data.buffer]);
    });
  }
  return {recognize,cancel};
})();
