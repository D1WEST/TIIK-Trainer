/* Small, dependency-free DB detector postprocessing and CTC recognition helpers. */
(function(root,factory){const api=factory();if(typeof module==='object')module.exports=api;else root.TIIK_LOCAL_OCR_CORE=api;})(typeof self==='object'?self:globalThis,()=>{
  'use strict';
  function size(width,height,limit=960){const ratio=Math.min(1,limit/Math.max(width,height));return {width:Math.max(32,Math.round(width*ratio/32)*32),height:Math.max(32,Math.round(height*ratio/32)*32)};}
  // RGBA -> BGR, CHW. Bilinear sampling is also used to straighten each detected line.
  function sample(image,x,y,channel){if(x<0||y<0||x>image.width-1||y>image.height-1)return 255;const x0=Math.floor(x),y0=Math.floor(y),x1=Math.min(x0+1,image.width-1),y1=Math.min(y0+1,image.height-1),dx=x-x0,dy=y-y0,d=image.data,w=image.width;return (d[(y0*w+x0)*4+channel]*(1-dx)+d[(y0*w+x1)*4+channel]*dx)*(1-dy)+(d[(y1*w+x0)*4+channel]*(1-dx)+d[(y1*w+x1)*4+channel]*dx)*dy;}
  function detectorInput(image,limit=960){const s=size(image.width,image.height,limit),plane=s.width*s.height,data=new Float32Array(plane*3),means=[.485,.456,.406],std=[.229,.224,.225];for(let y=0;y<s.height;y++)for(let x=0;x<s.width;x++){const sx=(x+.5)*image.width/s.width-.5,sy=(y+.5)*image.height/s.height-.5,i=y*s.width+x;for(let c=0;c<3;c++)data[c*plane+i]=(sample(image,sx,sy,2-c)/255-means[c])/std[c];}return {data,dims:[1,3,s.height,s.width]};}
  function boxes(prob,width,height,imageWidth,imageHeight){
    const visited=new Uint8Array(width*height),queue=new Int32Array(width*height),result=[],sx=imageWidth/width,sy=imageHeight/height;
    for(let start=0;start<prob.length;start++){
      if(visited[start]||prob[start]<.3)continue;let head=0,tail=1,sumX=0,sumY=0,sumXX=0,sumYY=0,sumXY=0,score=0;queue[0]=start;visited[start]=1;
      while(head<tail){const p=queue[head++],x=p%width,y=Math.floor(p/width);sumX+=x;sumY+=y;sumXX+=x*x;sumYY+=y*y;sumXY+=x*y;score+=prob[p];const neighbors=[x>0?p-1:-1,x+1<width?p+1:-1,y>0?p-width:-1,y+1<height?p+width:-1];for(const n of neighbors)if(n>=0&&!visited[n]&&prob[n]>=.3){visited[n]=1;queue[tail++]=n;}}
      if(tail<8||score/tail<.5)continue;const mx=sumX/tail,my=sumY/tail,angle=.5*Math.atan2(2*(sumXY/tail-mx*my),sumXX/tail-mx*mx-(sumYY/tail-my*my)),cos=Math.cos(angle),sin=Math.sin(angle);let u0=Infinity,v0=Infinity,u1=-Infinity,v1=-Infinity;
      for(let i=0;i<tail;i++){const x=queue[i]%width-mx,y=Math.floor(queue[i]/width)-my,u=x*cos+y*sin,v=-x*sin+y*cos;u0=Math.min(u0,u);u1=Math.max(u1,u);v0=Math.min(v0,v);v1=Math.max(v1,v);}
      const w=u1-u0+1,h=v1-v0+1;if(w<5||h<2)continue;const pad=w*h*1.5/(2*(w+h));u0-=pad;u1+=pad;v0-=pad;v1+=pad;
      const point=(u,v)=>({x:(mx+u*cos-v*sin)*sx,y:(my+u*sin+v*cos)*sy});const points=[point(u0,v0),point(u1,v0),point(u1,v1),point(u0,v1)];
      result.push({points,cx:(points[0].x+points[2].x)/2,cy:(points[0].y+points[2].y)/2,width:Math.hypot(points[1].x-points[0].x,points[1].y-points[0].y),height:Math.hypot(points[3].x-points[0].x,points[3].y-points[0].y),score:score/tail});
    }
    return result;
  }
  function rows(boxes){const groups=[];for(const b of [...boxes].sort((a,b)=>a.cy-b.cy)){let row=groups.find(r=>Math.abs(r.cy-b.cy)<Math.min(r.height,b.height)*.5);if(!row){row={cy:b.cy,height:b.height,boxes:[]};groups.push(row);}row.boxes.push(b);row.cy=row.boxes.reduce((s,x)=>s+x.cy,0)/row.boxes.length;row.height=Math.max(row.height,b.height);}return groups.sort((a,b)=>a.cy-b.cy).map(r=>r.boxes.sort((a,b)=>a.cx-b.cx));}
  function lineBox(row){if(row.length===1)return row[0];const anchor=row.reduce((a,b)=>a.width>b.width?a:b),a=anchor.points[0],b=anchor.points[1],angle=Math.atan2(b.y-a.y,b.x-a.x),cos=Math.cos(angle),sin=Math.sin(angle);let u0=Infinity,u1=-Infinity,v0=Infinity,v1=-Infinity;for(const box of row)for(const p of box.points){const u=p.x*cos+p.y*sin,v=-p.x*sin+p.y*cos;u0=Math.min(u0,u);u1=Math.max(u1,u);v0=Math.min(v0,v);v1=Math.max(v1,v);}const point=(u,v)=>({x:u*cos-v*sin,y:u*sin+v*cos});return {points:[point(u0,v0),point(u1,v0),point(u1,v1),point(u0,v1)],width:u1-u0,height:v1-v0,cx:(u0+u1)/2,cy:(v0+v1)/2};}
  function recognizerInput(image,box){const [a,b,,d]=box.points,h=48,ratio=box.width/Math.max(box.height,1),contentWidth=Math.min(2048,Math.max(1,Math.ceil(h*ratio))),w=Math.max(640,Math.min(3072,Math.ceil(contentWidth*1.5/8)*8)),plane=h*w,data=new Float32Array(plane*3);
    for(let y=0;y<h;y++)for(let x=0;x<contentWidth;x++){const u=(x+.5)/contentWidth,v=(y+.5)/h,sx=a.x+(b.x-a.x)*u+(d.x-a.x)*v,sy=a.y+(b.y-a.y)*u+(d.y-a.y)*v,i=y*w+x;for(let c=0;c<3;c++)data[c*plane+i]=sample(image,sx,sy,2-c)/127.5-1;}
    return {data,dims:[1,3,h,w]};
  }
  function decode(data,dims,characters){const classes=dims[dims.length-1],steps=data.length/classes;if(classes!==characters.length)throw Error('Словарь OCR не соответствует модели.');let text='',previous=-1,total=0,count=0;for(let t=0;t<steps;t++){let id=0,score=-Infinity;for(let c=0;c<classes;c++){const value=data[t*classes+c];if(value>score){score=value;id=c;}}if(id!==0&&id!==previous){text+=characters[id];total+=score;count++;}previous=id;}return {text:text.trim(),confidence:count?total/count:0};}
  return {size,detectorInput,boxes,rows,lineBox,recognizerInput,decode};
});
