(() => {
  const root=document.body.dataset.root||"./";
  const dialog=document.getElementById("search-dialog");
  const field=document.getElementById("query");
  const status=document.getElementById("search-status");
  const hits=document.getElementById("results");
  let loading, timer;
  function loadIndex(){
    if(!loading) loading=new Promise((resolve,reject)=>{
      const script=document.createElement("script");
      script.src=root+"search-index.js";
      script.onload=resolve;
      script.onerror=()=>{loading=null;script.remove();reject(new Error("index"));};
      document.head.append(script);
    });
    return loading;
  }
  function openSearch(){
    if(!dialog.open)dialog.showModal();
    field.focus();
    loadIndex().then(search).catch(()=>status.textContent="索引加载失败，关闭后可重试。");
  }
  async function search(){
    const query=field.value.trim().toLowerCase();
    hits.replaceChildren();
    if(!query){status.textContent="输入中文术语、英文缩写、关键字或 PDF 页码。";return;}
    if(!window.manualPages){status.textContent="正在读取索引…";return;}
    const words=query.split(/\s+/).filter(Boolean);
    const matches=[];
    for(const [url,title,page,body] of window.manualPages){
      const hay=body.toLowerCase(), head=title.toLowerCase();
      const byPage=/^\d+$/.test(query)&&Number(query)===page;
      if(!byPage&&!words.every(w=>hay.includes(w)||head.includes(w)))continue;
      const index=hay.indexOf(words[0]);
      const score=byPage?1000:(page===0?35:0)+(head.includes(query)?28:0)+(hay.includes(query)?10:0)+(index>=0?6/(1+index/80):0);
      matches.push({url,title,page,body,index,score});
    }
    matches.sort((a,b)=>b.score-a.score||a.page-b.page);
    status.textContent=matches.length?(matches.length>40?"找到 "+matches.length+" 项，显示前 40 项。":"找到 "+matches.length+" 项。"):"找不到匹配项，可尝试英文缩写或更短的关键词。";
    for(const m of matches.slice(0,40)){
      const li=document.createElement("li"), a=document.createElement("a"), p=document.createElement("p");
      a.href=root+m.url;a.textContent=m.title+(m.page?" · PDF "+m.page:"");
      const start=Math.max(0,m.index-32);p.textContent=(start?"…":"")+m.body.slice(start,start+140)+(start+140<m.body.length?"…":"");
      li.append(a,p);hits.append(li);
    }
  }
  document.querySelectorAll("[data-search]").forEach(b=>b.addEventListener("click",openSearch));
  document.getElementById("close-search").addEventListener("click",()=>dialog.close());
  dialog.addEventListener("click",e=>{if(e.target===dialog)dialog.close();});
  field.addEventListener("input",()=>{clearTimeout(timer);timer=setTimeout(search,100);});
  document.addEventListener("keydown",e=>{if((e.key==="/"&&!/INPUT|TEXTAREA/.test(document.activeElement.tagName))||((e.ctrlKey||e.metaKey)&&e.key==="k")){e.preventDefault();openSearch();}});
  const jump=document.querySelector(".jump");
  if(jump)jump.addEventListener("submit",async e=>{
    e.preventDefault();try{await loadIndex();const page=Number(jump.elements.page.value);
    const match=window.manualPages.find(row=>row[2]===page);
    if(match)location.href=root+match[0];else jump.elements.page.setCustomValidity("此页还没有译稿。");
    jump.elements.page.reportValidity();jump.elements.page.setCustomValidity("");}catch{openSearch();}
  });
})();
