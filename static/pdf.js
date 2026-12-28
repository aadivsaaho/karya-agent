/* Local visual PDF export. Uses the browser's own text shaping; no upload/API.
   Original selectable content remains available through HTML and Copy Text. */
(function(){
'use strict';
const W=1240,H=1754,M=84,BOTTOM=H-100,WIDTH=W-2*M;
const FONT='"Noto Sans Telugu","Noto Sans Devanagari", "Manrope", sans-serif';
const encoder=new TextEncoder();
const textBytes=s=>encoder.encode(s);
const rgb='#29251d',gold='#755a2e',muted='#615a4e';
function pdfBlob(images){
 const chunks=[],offsets=[0];let length=0;
 function push(data){const bytes=typeof data==='string'?textBytes(data):data;chunks.push(bytes);length+=bytes.length}
 function object(id,body){offsets[id]=length;push(id+' 0 obj\n');body();push('\nendobj\n')}
 push('%PDF-1.4\n');push(new Uint8Array([37,226,227,207,211,10]));
 object(1,()=>push('<< /Type /Catalog /Pages 2 0 R >>'));
 const ids=images.map((_,i)=>3+i*3);
 object(2,()=>push('<< /Type /Pages /Kids ['+ids.map(id=>id+' 0 R').join(' ')+'] /Count '+ids.length+' >>'));
 images.forEach((bytes,i)=>{const page=ids[i],image=page+1,content=page+2;
  object(page,()=>push('<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595.28 841.89] /Resources << /XObject << /Im0 '+image+' 0 R >> >> /Contents '+content+' 0 R >>'));
  object(image,()=>{push('<< /Type /XObject /Subtype /Image /Width '+W+' /Height '+H+' /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length '+bytes.length+' >>\nstream\n');push(bytes);push('\nendstream')});
  const drawing='q\n595.28 0 0 841.89 0 0 cm\n/Im0 Do\nQ\n';
  object(content,()=>push('<< /Length '+textBytes(drawing).length+' >>\nstream\n'+drawing+'endstream'));
 });
 const xref=length;push('xref\n0 '+offsets.length+'\n0000000000 65535 f \n');
 for(let i=1;i<offsets.length;i++)push(String(offsets[i]).padStart(10,'0')+' 00000 n \n');
 push('trailer\n<< /Size '+offsets.length+' /Root 1 0 R >>\nstartxref\n'+xref+'\n%%EOF\n');
 return new Blob(chunks,{type:'application/pdf'});
}
async function create(article,title){
 await document.fonts.ready;
 const images=[];let canvas,ctx,y,page=0;
 const segmenter=typeof Intl.Segmenter==='function'?new Intl.Segmenter(undefined,{granularity:'grapheme'}):null;
 const graphemes=s=>segmenter?Array.from(segmenter.segment(s),v=>v.segment):Array.from(s);
 function font(size,bold=false){ctx.font=(bold?'700 ':'400 ')+size+'px '+FONT;ctx.textBaseline='top'}
 function draw(text,x,top,size,bold=false,color=rgb){font(size,bold);ctx.fillStyle=color;ctx.fillText(text,x,top)}
 function lines(text,width,size,bold=false){
  font(size,bold);const words=String(text).trim().split(/\s+/u);let result=[],line='';
  for(const word of words){if(!word)continue;const candidate=line?line+' '+word:word;
   if(ctx.measureText(candidate).width<=width){line=candidate;continue}
   if(line){result.push(line);line=''}
   for(const g of graphemes(word)){if(line&&ctx.measureText(line+g).width>width){result.push(line);line=''}line+=g}
  }if(line)result.push(line);return result.length?result:[''];
 }
 function rule(top){ctx.strokeStyle='#d9cdb5';ctx.lineWidth=2;ctx.beginPath();ctx.moveTo(M,top);ctx.lineTo(W-M,top);ctx.stroke()}
 function start(){if(++page>60)throw Error('PDF page limit');canvas=document.createElement('canvas');canvas.width=W;canvas.height=H;ctx=canvas.getContext('2d',{alpha:false});ctx.fillStyle='#fffdf9';ctx.fillRect(0,0,W,H);draw('KARYA',M,45,34,true,gold);rule(100);y=124}
 function finish(){rule(H-76);draw('KARYA  |  '+page,M,H-58,21,false,muted);const raw=atob(canvas.toDataURL('image/jpeg',0.94).split(',')[1]);images.push(Uint8Array.from(raw,c=>c.charCodeAt(0)));canvas.width=1;canvas.height=1}
 function next(){finish();start()}
 function paragraph(value,{size=30,bold=false,color=rgb,indent=0,gap=12}={}){
  const lh=Math.ceil(size*1.55);for(const line of lines(value,WIDTH-indent,size,bold)){if(y+lh>BOTTOM)next();draw(line,M+indent,y,size,bold,color);y+=lh}y+=gap;
 }
 function table(t){
  const rows=Array.from(t.rows);if(!rows.length)return;const n=rows[0].cells.length,col=WIDTH/n,size=n>5?20:24,lh=Math.ceil(size*1.55),pad=12;
  for(const row of rows){const header=row.parentElement.tagName==='THEAD';const arr=Array.from(row.cells,c=>lines(c.textContent,col-2*pad,size,header));let offset=0,max=Math.max(...arr.map(a=>a.length));
   while(offset<max){let fit=Math.floor((BOTTOM-y-2*pad)/lh);if(fit<1){next();fit=Math.floor((BOTTOM-y-2*pad)/lh)}
    const count=Math.min(fit,max-offset),height=count*lh+2*pad;
    ctx.fillStyle=header?'#eadfcb':(row.rowIndex%2===0?'#f5efe3':'#fffdf9');ctx.fillRect(M,y,WIDTH,height);
    ctx.strokeStyle='#cdbfa4';ctx.lineWidth=1.5;
    arr.forEach((cell,i)=>{const x=M+i*col;ctx.strokeRect(x,y,col,height);cell.slice(offset,offset+count).forEach((line,j)=>draw(line,x+pad,y+pad+j*lh,size,header))});
    y+=height;offset+=count;if(offset<max)next();
   }
  }y+=20;
 }
 start();paragraph(title,{size:43,bold:true,color:gold,gap:26});
 for(const el of article.children){const tag=el.tagName;
  if(tag==='H3'){if(y+130>BOTTOM)next();paragraph(el.textContent,{size:34,bold:true,color:gold,gap:10})}
  else if(tag==='UL'||tag==='OL'){let i=el.start||1;for(const li of el.children){const prefix=tag==='UL'?'• ':(li.value||i)+'. ';paragraph(prefix+li.textContent,{indent:24,gap:8});i++}}
  else if(el.querySelector('table'))table(el.querySelector('table'));
  else paragraph(el.textContent);
 }
 finish();return pdfBlob(images);
}
async function download(article,title,filename='karya-draft.pdf'){const blob=await create(article,title),url=URL.createObjectURL(blob);const link=document.createElement('a');link.href=url;link.download=filename;document.body.append(link);link.click();link.remove();setTimeout(()=>URL.revokeObjectURL(url),10000)}
window.KaryaPdf={create,download};
})();
