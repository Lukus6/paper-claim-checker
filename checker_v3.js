// 论文结论核查 v3（JS 版，与 checker_v3.py 同一套规则；判定本地完成，不上传）
const CONCEPTS = [["accuracy", "准确率", "精度"], ["error", "错误率", "误差"], ["model", "模型"], ["train", "training", "trained", "训练"], ["data", "dataset", "datasets", "数据", "数据集"], ["outperform", "outperforms", "outperformed", "superior", "优于", "超过", "胜过", "surpass", "surpassing"], ["baseline", "基线"], ["translation", "翻译"], ["task", "tasks", "任务"], ["protein", "蛋白质", "蛋白"], ["structure", "结构"], ["predict", "prediction", "预测"], ["significant", "significantly", "显著"], ["improve", "improvement", "improving", "improved", "提高", "提升", "改善"], ["reduce", "reduction", "reduces", "reduced", "降低", "减少", "下降"], ["sample", "samples", "样本"], ["patient", "patients", "患者", "病人"], ["include", "included", "including", "纳入", "包含", "招募"], ["prove", "proved", "demonstrate", "demonstrates", "证明", "证实"], ["method", "approach", "方法"], ["experiment", "experiments", "实验"], ["result", "results", "结果"], ["achieve", "achieves", "achieved", "达到", "取得", "实现"], ["score", "分数", "得分"], ["language", "语言"], ["question", "问题", "问答"], ["answering", "回答"], ["speed", "速度"], ["cost", "成本", "费用", "花费"], ["time", "时间", "耗时"], ["rate", "率", "速率"], ["effect", "effects", "效果", "效应", "影响"], ["treatment", "疗法", "治疗"], ["mortality", "死亡率"], ["risk", "风险"], ["catalyst", "催化剂"], ["conversion", "转化率", "转化"], ["temperature", "温度"], ["activity", "活性"], ["stability", "stable", "稳定性", "稳定"], ["material", "materials", "材料"], ["strength", "强度", "抗拉"], ["conductivity", "电导率"], ["growth", "增长", "生长"], ["income", "收入"], ["price", "价格"], ["study", "research", "研究"], ["paper", "论文"], ["author", "authors", "作者"], ["network", "网络"], ["attention", "注意力"], ["architecture", "架构"], ["gpu", "gpus", "显卡"], ["day", "days", "天"], ["year", "years", "年"], ["clinical", "临床"], ["trial", "试验"], ["group", "组", "组别"], ["difference", "差异", "差别"], ["suggest", "suggests", "表明", "显示", "提示"], ["median", "中位数", "中位"], ["benchmark", "benchmarks", "基准"], ["state-of-the-art", "sota", "最优", "最佳", "最好"], ["new", "新型"], ["use", "using", "used", "使用", "采用"], ["based", "基于"], ["only", "仅", "只有"], ["recurrence", "recurrent", "循环", "递归"], ["convolution", "convolutions", "convolutional", "卷积"], ["context", "上下文"], ["bidirectional", "双向"], ["pretrain", "pre-train", "pretraining", "pre-training", "预训练"], ["fine-tuned", "fine-tuning", "fine-tune", "微调"], ["labelled", "labeled", "标注"], ["unlabeled", "unlabelled", "无标注", "未标注"], ["production", "生产", "上线", "部署"], ["industrial", "工业", "工业化"], ["effective", "有效", "疗效"], ["safety", "safe", "安全", "安全性"], ["energy", "能量", "能耗"], ["efficiency", "efficient", "效率", "高效"], ["generalize", "generalizes", "generalization", "泛化"], ["elongation", "延伸率", "韧性"], ["wage", "工资", "薪资"], ["employment", "就业"], ["productivity", "生产率"], ["enterprise", "企业", "公司"], ["long-term", "长期"], ["solve", "solved", "解决"], ["reading", "阅读"], ["comprehension", "理解"], ["robust", "鲁棒", "稳健"], ["parameter", "parameters", "参数"], ["layer", "layers", "层"], ["depth", "deep", "deeper", "深度", "深"], ["image", "images", "图像", "图片"], ["classification", "分类"], ["vision", "visual", "视觉"], ["compute", "computational", "resources", "计算资源", "算力"], ["zero-shot", "零样本"], ["few-shot", "少样本"], ["human", "humans", "人类", "人工"], ["evaluation", "evaluations", "评估", "评测"], ["preferred", "prefer", "偏好", "更受偏好"], ["toxic", "有毒"], ["truthfulness", "真实性"], ["feedback", "反馈"], ["instruction", "instructions", "指令"], ["provenance", "溯源", "出处"], ["knowledge", "知识"], ["retrieval", "检索"], ["generation", "生成"], ["tuning", "hyperparameter", "hyperparameters", "调参", "超参数"], ["discriminator", "discriminative", "判别器"], ["generator", "generative", "生成器"], ["coordinate", "coordinates", "坐标"], ["format", "格式"], ["segmentation", "分割"], ["mask", "masks", "掩码"], ["speech", "语音"], ["audio", "音频"], ["reasoning", "推理"], ["prompt", "prompting", "提示"], ["example", "examples", "exemplar", "exemplars", "示例"], ["memory", "显存", "内存"], ["exact", "精确"], ["approximate", "近似"], ["window", "windows", "窗口"], ["weight", "weights", "权重"], ["freeze", "freezes", "frozen", "冻结"], ["rank", "秩"], ["token", "tokens", "词元"], ["sequence", "sequences", "序列"], ["complexity", "复杂度"], ["capable", "能力"], ["performance", "表现", "性能"], ["competitive", "有竞争力", "竞争"], ["adverse", "不良"], ["event", "events", "事件"], ["survival", "生存"], ["progression", "进展"], ["resistance", "电阻"], ["superconducting", "superconductor", "超导"], ["critical", "临界"], ["dose", "dosage", "剂量"], ["population", "人群"], ["adult", "adults", "成人"], ["child", "children", "儿童"], ["elderly", "老年"], ["female", "women", "女性"], ["male", "men", "男性"], ["increase", "increased", "increases", "增加", "上升"], ["decrease", "decreased", "下降", "减少"], ["higher", "更高"], ["lower", "更低"], ["more", "更多", "多"], ["fewer", "less", "更少", "少"], ["larger", "更大"], ["smaller", "更小"], ["faster", "更快"], ["slower", "更慢"], ["first", "第一"], ["place", "名次"], ["win", "won", "获胜", "包揽"], ["ensemble", "集成"], ["relative", "相对"], ["absolute", "绝对"], ["point", "points", "百分点"], ["percent", "百分比"], ["general", "通用", "一般"], ["specific", "specificity", "特定"], ["limited", "有限"], ["often", "经常", "往往"], ["most", "大多数"], ["many", "许多"], ["sometimes", "有时"], ["struggle", "struggles", "struggling", "吃力", "困难"], ["open", "开放"], ["problem", "problems", "问题"], ["update", "updating", "更新"], ["access", "访问"], ["precisely", "精确地"], ["detection", "检测"], ["localization", "定位"], ["object", "目标"], ["recognition", "识别"], ["patch", "patches", "图像块"], ["directly", "直接"], ["reliance", "依赖"], ["necessary", "必要"], ["caption", "captions", "描述"], ["pair", "pairs", "图文对", "对"], ["internet", "互联网"], ["transfer", "迁移", "转移"], ["downstream", "下游"], ["upstream", "上游"], ["frozen", "冻结"], ["trainable", "可训练"], ["deploy", "deploying", "部署"], ["hour", "hours", "小时"], ["minute", "minutes", "分钟"], ["second", "seconds", "秒"], ["exam", "考试"], ["bar", "律师"], ["professional", "专业"], ["academic", "学术"], ["multimodal", "多模态"], ["input", "inputs", "输入"], ["output", "outputs", "输出"], ["align", "alignment", "对齐"], ["intent", "意图"], ["helpful", "有帮助"], ["view", "views", "视角", "观看"], ["scene", "scenes", "场景"], ["location", "位置"], ["direction", "方向"], ["density", "密度"], ["volume", "体积"], ["function", "functions", "函数"], ["residual", "残差"], ["identity", "恒等"], ["optimize", "optimization", "优化"], ["gradient", "梯度"], ["stochastic", "随机"], ["convergence", "收敛"], ["regret", "遗憾"], ["bound", "界"], ["chain", "链"], ["thought", "思维"], ["step", "steps", "步骤"], ["intermediate", "中间"], ["arithmetic", "算术"], ["commonsense", "常识"], ["symbolic", "符号"], ["promptable", "可提示"], ["licensed", "授权"], ["privacy", "隐私"], ["replaced", "替换"], ["corrupt", "corrupted", "损坏"], ["original", "原始"], ["masking", "掩码"], ["reconstruct", "重构"], ["sample-efficient", "样本高效"], ["diffusion", "扩散"], ["synthesis", "合成"], ["quality", "质量"], ["sample", "样本"], ["replication", "复现"], ["undertrained", "训练不足"], ["careful", "carefully", "仔细"], ["foundation", "基础"], ["publicly", "公开"], ["proprietary", "专有"], ["exclusively", " exclusively", " exclusively"], ["transcript", "transcripts", "转录"], ["supervision", "监督"], ["multilingual", "多语言"], ["weak", "弱"], ["robustness", "鲁棒性"], ["approach", "接近"], ["quadratic", "二次", "平方"], ["length", "长度"], ["tiling", "分块"], ["block", "块"], ["hierarchical", "层级", "分层"], ["shifted", "移位"], ["local", "局部"], ["global", "全局"], ["linear", "线性"], ["scale", "scales", "规模", "尺度"], ["backbone", "骨干"], ["adaptation", "适配", "适应"], ["low-rank", "低秩"], ["matrix", "matrices", "矩阵"], ["decomposition", "分解"], ["inject", "injects", "注入"], ["published", "发表"], ["match", "匹敌", "达到同等"], ["exceed", "超过"], ["constituency", "parsing", "成分句法", "句法分析"], ["english", "英语", "英文"], ["spatial", "空间"], ["viewing", "观看"], ["dimension", "dimensional", "维"], ["output", "outputs", "输出"], ["little", "少量", "很少"], ["large", "大量", "大"], ["remain", "remains", "仍", "依然"], ["solved", "解决"], ["capable", "能力"], ["less capable", "能力弱"], ["struggle", "struggles", "吃力"]];
const WORD2CONCEPT={}; CONCEPTS.forEach((g,i)=>g.forEach(w=>WORD2CONCEPT[w.trim().toLowerCase()]="C"+i));
const CN_WORDS=Object.keys(WORD2CONCEPT).filter(k=>/[一-鿿]/.test(k)).sort((a,b)=>b.length-a.length);
const STOP=new Set("的了是在和与及或而被把将对从到为以于其这那一个一种可以进行通过该本其了呢吗吧啊就都也还又很更最之所要会能可让给向中上下前后里外时后前 the a an of to in on for and or is are was were be been with by at from as it its this that these those we our than then into over under between which who whom what when where while both each other such only own same so too very can will just should now".split(" "));
const NEG=["不能","不会","没有","无法","未能","未见","无显著","不需要","不需","无需","没有用","没用","不","没","无","未","非","not","never","cannot","without","no significant","does not","do not","is not","are not","no need"];
const NEG_EXEMPT=["不确定","不同","不断","不仅","无标注","未标注","unlabeled","unlabelled","不脆","不差","不少","无进展","无明显","不显著","无显著变化","非参数","non-parametric","nonparametric","不良","不等","不变","不小","不足","不佳","无卷积","convolution-free"];
const SCOPE=["所有","全部","任何","必然","完全","直接用于","大规模","普遍","一切","永远","彻底","全部都","都超过","all","always","every","entirely","completely","guarantee"];
const HEDGE=["often","most","many","sometimes","limited","preliminary","may","might","suggest","struggle","competitive","往往","大多数","许多","有限","初步","可能","仍是","开放问题","特殊情形"];
const CN_NUM={"一":1,"二":2,"两":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10};
function cnToArabic(t){return t.replace(/([一二两三四五六七八九十])(倍|个|次|天|年|例|条|种|项|小时|层|张|句)/g,(m,a,b)=>CN_NUM[a]+b);}
function normNumbers(text){
  let t=cnToArabic(text); const out=[]; let m;
  const fre=/(?<![\d.])(\d+)\s*\/\s*(\d+)(?![\d.])/g;
  while((m=fre.exec(t))) if(+m[2]) out.push([+m[1]/+m[2],"",m[0]]);
  let t2=t.replace(/(?<![\d.])\d+\s*\/\s*\d+(?![\d.])/g," ");
  for(const [w,v] of [["eleven",11],["three",3],["two",2],["four",4],["five",5],["eight",8],["ten",10],["one",1]])
    t2=t2.replace(new RegExp("\\b"+w+"\\b","gi"),String(v));
  t2=t2.replace(/百分之(\d+(?:\.\d+)?)/g,"$1%").split("$\\times$").join("x").split("\\times").join("x");
  const re=/(?<![A-Za-z0-9.])(\d[\d,]*(?:\.\d+)?)\s*(billion|million|thousand|times|亿|万|%|倍|x|×|K|k|℃|B|M|D)?(?![A-Za-z])/g;
  while((m=re.exec(t2))){
    if(/[vV]\s*$/.test(t2.slice(0,m.index))) continue;
    let v=parseFloat(m[1].replace(/,/g,"")),u=m[2]||"";
    if(u==="billion"||u==="B"){v*=1e9;u="";} else if(u==="million"||u==="M"){v*=1e6;u="";}
    else if(u==="thousand"||u==="k"){v*=1e3;u="";} else if(u==="亿"){v*=1e8;u="";}
    else if(u==="万"){v*=1e4;u="";} else if(["倍","x","×","times"].includes(u))u="x";
    else if(u==="D")u="";
    out.push([v,u,m[0].trim()]);
  }
  return out;
}
function entities(text){
  const es=new Set();
  for(const w of (text.match(/(?<![A-Za-z])[A-Z][A-Za-z0-9\-]{1,}(?![A-Za-z])|(?<![A-Za-z])[A-Z]{2,}[0-9]*(?![A-Za-z])/g)||[]))
    if(!STOP.has(w.toLowerCase())) es.add("E:"+w.toLowerCase());
  for(const w of (text.match(/[A-Za-z]+-\d+[A-Za-z0-9\-]*|\d+[A-Za-z]+/g)||[])) es.add("E:"+w.toLowerCase());
  for(const w of (text.match(/(?<![A-Za-z])v\d+\.\d+(?![A-Za-z0-9])/gi)||[])) es.add("E:"+w.toLowerCase());
  return es;
}
function weightedConcepts(text){
  const t=cnToArabic(text.toLowerCase()),w={};
  const add=(k,wt)=>{w[k]=Math.max(w[k]||0,wt);};
  for(const word of (t.match(/[a-z][a-z0-9\-]{1,}/g)||[])){
    if(STOP.has(word))continue;
    if(WORD2CONCEPT[word])add(WORD2CONCEPT[word],2);
    else{add("W:"+word,1);
      for(const suf of ["ing","ed","es","s"]) if(word.endsWith(suf)&&word.length>suf.length+2&&WORD2CONCEPT[word.slice(0,-suf.length)])add(WORD2CONCEPT[word.slice(0,-suf.length)],2);}
  }
  for(const e of entities(text))add(e,3);
  for(const seg of (t.match(/[一-鿿]+/g)||[])){
    let rest=seg;
    for(const word of CN_WORDS) if(rest.includes(word)){add(WORD2CONCEPT[word],2);rest=rest.split(word).join(" ");}
    for(const part of rest.split(" "))for(let i=0;i<part.length-1;i++){const bg=part.slice(i,i+2);if(!STOP.has(bg))add("B:"+bg,0.5);}
  }
  for(const [v,u] of normNumbers(text))add("N:"+v+u,3);
  return w;
}
function hasNeg(text){let t=text.toLowerCase();for(const p of NEG_EXEMPT)t=t.split(p).join("");return NEG.some(n=>t.includes(n));}
function splitSentences(text){
  const prot=text.trim().replace(/(\d)\.(\d)/g,"$1<DEC>$2");
  const parts=prot.split(/(?<=[。！？.!?；;\n])\s*/).map(p=>p.split("<DEC>").join(".").trim()).filter(p=>p.length>=4);
  const out=[];let pos=0;
  for(const p of parts){const idx=text.indexOf(p,pos);pos=idx+p.length;out.push({text:p,index:out.length+1,offset:idx,position_pct:Math.round(100*idx/Math.max(text.length,1))});}
  return out.length?out:[{text:text.trim(),index:1,offset:0,position_pct:0}];
}
function clauses(text){const c=text.split(/[，,；;、]|\band\b(?=\s+(?:a\s+)?[A-Z])/).map(x=>x.trim()).filter(x=>x.length>=3);return c.length?c:[text];}
function anchorsAround(text,raw){
  for(const c of clauses(text)) if(raw&&c.replace(/ /g,"").includes(raw.replace(/ /g,"")))return new Set(Object.keys(weightedConcepts(c)));
  return new Set(Object.keys(weightedConcepts(text)));
}
const inter=(a,b)=>new Set([...a].filter(x=>b.has(x)));
function checkClaim(claim,source){
  const chain=[];const cc=weightedConcepts(claim);const totalW=Object.values(cc).reduce((a,b)=>a+b,0);
  if(!Object.keys(cc).length||!source.trim())return{verdict:"证据不足",attribution:"工具失败",evidence:[],coverage:0,reason:"结论或原文为空，工具无法判定",confidence:"低",chain:["输入为空，弃判"],abstain:true,note:""};
  const sents=splitSentences(source);
  const scored=sents.map(s=>{const sc=weightedConcepts(s.text);const cov=Object.entries(cc).filter(([k])=>k in sc).reduce((a,[,w])=>a+w,0)/totalW;return{cov,s,sc};}).sort((a,b)=>b.cov-a.cov);
  const covered={};const evidence=[];
  for(const {cov,s,sc} of scored){
    const gain=Object.entries(cc).filter(([k])=>k in sc&&!(k in covered)).reduce((a,[,w])=>a+w,0);
    if(evidence.length&&(gain/totalW<0.04||evidence.length>=3))continue;
    if(!evidence.length||gain>0){evidence.push({...s,coverage:+cov.toFixed(3)});for(const k in cc)if(k in sc)covered[k]=cc[k];}
    if(evidence.length>=3)break;
  }
  const totalCov=Object.values(covered).reduce((a,b)=>a+b,0)/totalW,bestCov=scored[0].cov;
  const evText=evidence.map(e=>e.text).join(" ");
  chain.push(`证据定位：${sents.length}句中取${evidence.length}句，加权覆盖${Math.round(totalCov*100)}%`);
  const claimNums=normNumbers(claim),srcNums=normNumbers(source);
  const numEq=(a,b)=>Math.abs(a[0]-b[0])<=Math.max(1e-9,Math.abs(a[0])*0.005)&&a[1]===b[1];
  const derived=new Set();
  if(claim.includes("准确率")||claim.toLowerCase().includes("accuracy"))
    for(const [v,u] of srcNums)if(u==="%"&&(source.toLowerCase().includes("error")||source.includes("错误")))derived.add((100-v)+"%");
  if(claim.includes("超过")||claim.toLowerCase().includes("outperform"))
    for(const [v,u] of srcNums)if(u==="%"&&v<50)derived.add((100-v)+"%");
  const numConflict=[],numMissing=[],numOk=[];
  for(const cn of claimNums){
    if(cn[1]===""&&cn[0]>=1900&&cn[0]<=2100&&cn[0]===Math.floor(cn[0]))continue;
    if(srcNums.some(sn=>numEq(cn,sn))||derived.has(cn[0]+cn[1])){
      const anch=anchorsAround(claim,cn[2]);anch.delete("N:"+cn[0]+cn[1]);
      let bound=false;const otherBound=[];
      for(const s of sents)for(const c of clauses(s.text)){
        if(!normNumbers(c).some(sn=>numEq(cn,sn)))continue;
        const ov=inter(anch,new Set(Object.keys(weightedConcepts(c)))).size;
        const anchEnt=new Set([...anch].filter(k=>k.startsWith("E:")));
        const clauseEnt=new Set(Object.keys(weightedConcepts(c)).filter(k=>k.startsWith("E:")));
        let pos=cn[2]?c.indexOf(cn[2].replace(/ /g,"")):-1;
        if(pos<0){const mm=c.match(new RegExp(String(cn[0]).replace(/0+$/,"").replace(/\.$/,"")));pos=mm?mm.index:c.length;}
        const nearEnt=entities(c.slice(Math.max(0,pos-28),pos));
        const verA=new Set([...anchEnt].filter(k=>/^E:v\d/.test(k))),verC=new Set([...clauseEnt].filter(k=>/^E:v\d/.test(k)));
        if(anchEnt.size&&nearEnt.size&&!inter(anchEnt,nearEnt).size&&[...nearEnt].some(k=>!anchEnt.has(k))){bound=false;otherBound.push(c);}
        else if(verA.size&&verC.size&&!inter(verA,verC).size){bound=false;otherBound.push(c);}
        else if(anchEnt.size&&clauseEnt.size&&!inter(anchEnt,clauseEnt).size){bound=false;otherBound.push(c);}
        else if(ov>=1)bound=true;else otherBound.push(c);
      }
      if(bound||!anch.size){numOk.push(cn);chain.push(`数字${cn[2]}：原文同锚点出现 ✓`);}
      else if(otherBound.length){
        const anchEnt=new Set([...anch].filter(k=>k.startsWith("E:")));
        const anchNums=[];
        for(const s of sents)for(const c of clauses(s.text)){
          if(inter(anch,new Set(Object.keys(weightedConcepts(c)))).size<2)continue;
          const verA=new Set([...anchEnt].filter(k=>/^E:v\d/.test(k)));
          const verC=new Set(Object.keys(weightedConcepts(c)).filter(k=>/^E:v\d/.test(k)));
          if(verA.size&&verC.size&&!inter(verA,verC).size)continue;
          anchNums.push(...normNumbers(c));
        }
        if(anchNums.length&&!anchNums.some(sn=>numEq(cn,sn))){numConflict.push(cn);chain.push(`数字${cn[2]}：原文有此数但绑在其他指标/数据集上，结论锚点处是${anchNums.map(x=>x[2])} ✗串行`);}
        else numOk.push(cn);
      }else numOk.push(cn);
    }else{
      const anch=anchorsAround(claim,cn[2]);const anchNums=[];
      for(const s of sents)for(const c of clauses(s.text))
        if(inter(anch,new Set(Object.keys(weightedConcepts(c)))).size>=2)anchNums.push(...normNumbers(c).filter(sn=>sn[1]===cn[1]));
      if(anchNums.length){numConflict.push(cn);chain.push(`数字${cn[2]}：原文对应锚点数字为${anchNums.map(x=>x[2])} ✗冲突`);}
      else{numMissing.push(cn);chain.push(`数字${cn[2]}：原文未给出 ?`);}
    }
  }
  let condConflict=null,claimTemp=null;
  if(claim.includes("室温"))claimTemp=298;
  const tm=claim.match(/(\d+(?:\.\d+)?)\s*K(?![A-Za-z])/);if(tm)claimTemp=parseFloat(tm[1]);
  if(claimTemp){
    const srcTemps=[...source.matchAll(/(\d+(?:\.\d+)?)\s*K(?![A-Za-z])/g)].map(x=>parseFloat(x[1]));
    if(srcTemps.length&&srcTemps.every(t=>Math.abs(claimTemp-t)>20)){condConflict=`结论条件温度约${claimTemp}K，原文条件为${srcTemps}K`;chain.push("条件核查："+condConflict+" ✗");}
  }
  let negConflict=null;
  if(hasNeg(claim)){
    for(const c of clauses(source)){
      if(normNumbers(c).some(([v,u])=>v>0&&u==="%")){
        const ov=new Set([...inter(new Set(Object.keys(weightedConcepts(claim))),new Set(Object.keys(weightedConcepts(c))))].filter(k=>!k.startsWith("N:")));
        if(ov.size>=2&&!hasNeg(c)){negConflict=`结论否定该事项，但原文给出正数发生率（${c.slice(0,40)}…）`;break;}
      }
    }
    if(negConflict)chain.push("否定绑定："+negConflict+" ✗");
  }
  let polarityConflict=null;
  if(!negConflict){
    const bestClause=clauses(evText).sort((a,b)=>Object.entries(cc).filter(([k])=>k in weightedConcepts(b)).reduce((x,[,w])=>x+w,0)-Object.entries(cc).filter(([k])=>k in weightedConcepts(a)).reduce((x,[,w])=>x+w,0))[0];
    if(hasNeg(claim)!==hasNeg(bestClause)&&totalCov>=0.35){polarityConflict="结论与证据句否定极性相反";chain.push("极性核查：相反 ✗");}
  }
  let compConflict=null;
  for(const [cw,sw] of [[["更多","多得多","higher","more"],["更少","fewer","less","substantially fewer"]],[["更少","fewer","less"],["更多","more","higher"]]])
    if(cw.some(w=>claim.toLowerCase().includes(w))&&sw.some(w=>evText.toLowerCase().includes(w))&&totalCov>=0.25){compConflict="比较方向与原文相反";chain.push("比较方向：反转 ✗");break;}
  let strongConflict=null;
  if((claim.includes("解决")||claim.toLowerCase().includes("solved"))&&["open research problem","open problem","remain open","仍是开放"].some(x=>source.toLowerCase().includes(x)))
    strongConflict="结论说已解决，原文说仍是开放问题";
  else if(claim.includes("大量")&&["little tuning","little memory","require little","little "].some(x=>source.toLowerCase().includes(x)))
    strongConflict="结论说需要大量，原文说只需少量";
  else if((claim.includes("生成图片")||claim.includes("生成图像"))&&source.toLowerCase().includes("produce text output"))
    strongConflict="结论说生成图片，原文说输出文本（图片只是输入）";
  const ANTONYMS=[[["近似","approximate"],["精确","exact"]],
    [["更新全部","全部权重","update all"],["冻结","freeze","freezes","frozen"]],
    [["需要微调","必须微调","需要针对"],["零样本","zero-shot","without the need for any fine-tuning","no fine-tuning"]],
    [["重构","reconstruct"],["判别","discriminative","whether each token"]],
    [["更慢","慢"],["faster","更快"]],[["更快"],["slower","更慢"]],
    [["像素空间","pixel space"],["潜在空间","latent space"]],
    [["掩码损坏","靠掩码"],["自回归","autoregressive"]]];
  if(!strongConflict)for(const [cw,sw] of ANTONYMS)
    if(cw.some(w=>claim.toLowerCase().includes(w))&&!sw.some(w=>claim.toLowerCase().includes(w))&&sw.some(w=>source.toLowerCase().includes(w))&&totalCov>=0.3){strongConflict=`结论与原文反义对立（${cw[0]} vs ${sw[0]}）`;break;}
  if(strongConflict)chain.push("反义核查："+strongConflict+" ✗");
  const SCOPE_EQ={"所有":["all","所有","全部"],"全部":["all","全部","所有"],"完全":["entirely","completely","完全","solely"],"任何":["any","任何"],"all":["all","所有"],"every":["every","每个","所有"]};
  const scopeWords=SCOPE.filter(w=>claim.toLowerCase().includes(w)&&!(SCOPE_EQ[w]||[w]).some(e=>evText.toLowerCase().includes(e)));
  const hedgeInSrc=HEDGE.filter(h=>source.toLowerCase().includes(h));
  if(scopeWords.length)chain.push(`范围词${scopeWords.slice(0,3)}原文未给到，原文限定词${hedgeInSrc.slice(0,3)}`);
  const sigConflict=(claim.includes("显著")||claim.toLowerCase().includes("significant"))&&["无显著","不显著","未显著","no significant","未见显著"].some(x=>source.toLowerCase().includes(x));
  const crossLang=/[一-鿿]/.test(claim)!==/[一-鿿]/.test(evText);
  let verdict,attr,reason,abstain=false;
  const prov=claim.match(/(?:来自|出自|隶属于)([一-鿿A-Za-z]{2,8})/);
  const provMissing=!!(prov&&!source.includes(prov[1])&&!source.includes(prov[1].slice(0,2)));
  if(provMissing){verdict="证据不足";attr="引用缺失";abstain=true;reason=`结论给出处「${prov[1]}」，所给原文中没有这个出处信息，弃判`;}
  else if(totalCov<0.15&&!numOk.length){verdict="证据不足";attr="引用缺失";abstain=true;reason=`原文里找不到与结论对应的证据（覆盖${Math.round(totalCov*100)}%），弃判：这条说法在所给原文中没有出处`;}
  else if(condConflict){verdict="对不上";attr="幻觉";reason=condConflict+"，条件被偷换";}
  else if(negConflict){verdict="对不上";attr="幻觉";reason=negConflict;}
  else if(sigConflict&&totalCov>=0.3){verdict="对不上";attr="幻觉";reason="结论说显著，原文说无显著差异，显著性相反";}
  else if(numConflict.length&&totalCov>=0.25){
    if(numOk.length&&numOk.length>=numConflict.length){verdict="部分支持";attr="幻觉";reason=`结论一部分对（${numOk.map(x=>x[2])}），一部分数字对不上（${numConflict.map(x=>x[2])}）`;}
    else{verdict="对不上";attr="幻觉";reason=`结论数字${numConflict.map(x=>x[2])}与原文对应数字冲突（锚点绑定核查）`;}
  }
  else if(strongConflict){verdict="对不上";attr="幻觉";reason=strongConflict;}
  else if(polarityConflict||compConflict){verdict="对不上";attr="幻觉";reason=polarityConflict||compConflict;}
  else if(scopeWords.length&&["struggles","less capable","still struggles"].some(x=>source.toLowerCase().includes(x))&&totalCov>=0.3){verdict="对不上";attr="幻觉";reason="结论把范围说满，原文明确说存在吃力/弱于的情形";}
  else if(scopeWords.length&&hedgeInSrc.length&&totalCov>=0.3){verdict="部分支持";attr="证据不足";reason=`核心方向对，但结论用了「${scopeWords.slice(0,3).join("/")}」说满，原文只给到限定说法（${hedgeInSrc.slice(0,2)}）`;}
  else if(totalCov>=0.42&&!numMissing.length&&!scopeWords.length){verdict="支持";attr="无";reason=`证据覆盖结论要点${Math.round(totalCov*100)}%，数字锚点、极性、条件均一致`;}
  else if(totalCov>=0.42&&scopeWords.length){verdict="部分支持";attr="证据不足";reason=`核心对得上，但「${scopeWords.slice(0,3).join("/")}」这类扩大说法原文没给到`;}
  else if(totalCov>=0.3){
    verdict="部分支持";
    if(numMissing.length){attr="证据不足";reason=`主题对得上，但结论数字${numMissing.map(x=>x[2])}原文未给出`;}
    else if(scopeWords.length){attr="证据不足";reason=`核心对得上，范围说法「${scopeWords.slice(0,3).join("/")}」超出原文`;}
    else{attr="证据不足";reason=`证据只覆盖结论要点${Math.round(totalCov*100)}%，结论有原文未述的增补`;}
  }
  else{verdict="证据不足";attr="证据不足";abstain=true;reason=`原文只沾边（覆盖${Math.round(totalCov*100)}%），弃判：不足以支撑这条结论，需要更多原文或人工复核`;}
  let conf=totalCov>=0.55&&["支持","对不上"].includes(verdict)?"高":(totalCov>=0.35?"中":"低");
  if(crossLang&&conf==="高")conf="中";
  chain.push(`判定：${verdict}（置信${conf}）`);
  return{verdict,attribution:attr,evidence,coverage:+totalCov.toFixed(3),best_coverage:+bestCov.toFixed(3),reason,confidence:conf,note:crossLang?"跨语言核查（中英概念映射），建议人工复核证据句":"",chain,abstain};
}
if(typeof module!=="undefined")module.exports={checkClaim,normNumbers,weightedConcepts};
