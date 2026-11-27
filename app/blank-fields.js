/* Semantic blank controls. Brackets alone never imply a dropdown. */
(function(root){
 'use strict';
 const yesNo=['Да','Нет'],fieldKinds=['конечное поле','бесконечное поле'];
 function control(task,index){
  const expected=String(task.answer[index]).trim(),lower=expected.toLowerCase();
  if(yesNo.some(v=>v.toLowerCase()===lower))return {type:'select',options:yesNo};
  if(fieldKinds.includes(lower))return {type:'select',options:fieldKinds};
  if(task.id===2)return {type:'select',options:['1','2','+∞']};
  if(task.id>=226&&task.id<=235&&/выпадающ/i.test(task.template))return {type:'select',options:['0','1','2','3']};
  return {type:'input',inputMode:/^\d+$/.test(expected)?'numeric':/^[+-]?\d+[.,]\d+$/.test(expected)?'decimal':'text'};
 }
 function plan(task){
  const matches=[...task.template.matchAll(/\[(?!IMG:)([^\]]+)\]/g)];
  const fields=[];let end=0;
  for(let i=0;i<matches.length;i++){
   const m=matches[i];fields.push({index:i,before:task.template.slice(end,m.index).trim(),...control(task,i)});end=m.index+m[0].length;
  }
  const tail=task.template.slice(end).trim();
  const bits=task.answer.length>1&&task.answer.every(a=>a==='0'||a==='1')&&fields.slice(1).every(f=>!f.before)&&!tail;
  const paired=task.id>=194&&task.id<=203&&fields.length===12;
  if(task.id>=226&&task.id<=235&&fields.length===9){
   const groups=[];
   for(let i=0;i<9;i+=3)groups.push({text:'Входы сумматора '+(i/3+1),fields:fields.slice(i,i+3).map((f,j)=>({...f,label:['Первый индекс','Второй индекс','Третий индекс'][j]}))});
   return {layout:'paired',lead:fields[0].before.replace(/К сумматору 1[\s\S]*$/,''),groups,tail};
  }
  if(paired){
   const groups=[];
   for(let i=0;i<fields.length;i+=2){let label=fields[i].before;if(i===0)label=label.slice(label.indexOf('Количество'));
    groups.push({text:label,fields:[{...fields[i],label:'Выколотый код'},{...fields[i+1],label:'Дуальный код'}]});
   }
   return {layout:'paired',groups,tail};
  }
  if(bits)return {layout:'bits',lead:fields[0].before,fields,tail};
  if(task.id===7&&tail)fields[fields.length-1].before+=' '+tail;
  return {layout:'rows',fields:fields.map(f=>({...f,before:f.before.replace(/^(?:Введите значения в поля из выпадающего списка|Числовое значение введите в поля)\s*/i,'').replace(/^\s*-\s*/,''),label:f.before.trim()==='и'?'Второй участник':undefined})),tail:task.id===7?'':tail};
 }
 const api={control,plan};if(typeof module!=='undefined')module.exports=api;else root.TIIK_BLANKS=api;
})(typeof window!=='undefined'?window:globalThis);
