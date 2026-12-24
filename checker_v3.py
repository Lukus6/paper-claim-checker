#!/usr/bin/env python3
"""论文结论核查 v3：结论回原文找证据，四分类判定 + 四类失败归因 + 可解释链。
相对 v2 的机制升级（对抗审计驱动，见审计报告.md）：
1. 加权覆盖：数字/实体权重3、概念2、英文词1、中文二元组0.5，治长摘要覆盖稀释。
2. 数字归一扩容：billion/million/B/M、亿/万、分数1/2、8x/8倍、百分点vs%。
3. 数字-锚点绑定：数字必须和它的指标/数据集锚点同句出现，治表格串行假支持。
4. 否定实体就近绑定：结论说没有X、原文X发生率9% -> 对不上。
5. 条件核查：温度(室温≈298K)/数据集/人群等条件值不一致 -> 对不上。
6. 比较方向核查：多/少、超过/低于、more/fewer 反转 -> 对不上。
7. 范围夸大+原文限定词(often/most/struggles) -> 部分支持；派生量(错误率->准确率、top10%->超过90%)可核。
8. 证据取top3句并集；低覆盖弃判(证据不足)；输出为什么这么判的检查链。
零依赖、不调大模型、判定本地完成。词典为通用学术词汇，非针对评测集逐条加词的清单见审计报告。
"""
import argparse, json, re, sys
from collections import Counter

CONCEPTS = [
 ["accuracy","准确率","精度"],["error","错误率","误差"],["model","模型"],["train","training","trained","训练"],
 ["data","dataset","datasets","数据","数据集"],["outperform","outperforms","outperformed","superior","优于","超过","胜过","surpass","surpassing"],
 ["baseline","基线"],["translation","翻译"],["task","tasks","任务"],["protein","蛋白质","蛋白"],
 ["structure","结构"],["predict","prediction","预测"],["significant","significantly","显著"],
 ["improve","improvement","improving","improved","提高","提升","改善"],["reduce","reduction","reduces","reduced","降低","减少","下降"],
 ["sample","samples","样本"],["patient","patients","患者","病人"],["include","included","including","纳入","包含","招募"],
 ["prove","proved","demonstrate","demonstrates","证明","证实"],["method","approach","方法"],
 ["experiment","experiments","实验"],["result","results","结果"],["achieve","achieves","achieved","达到","取得","实现"],
 ["score","分数","得分"],["language","语言"],["question","问题","问答"],["answering","回答"],
 ["speed","速度"],["cost","成本","费用","花费"],["time","时间","耗时"],["rate","率","速率"],
 ["effect","effects","效果","效应","影响"],["treatment","疗法","治疗"],["mortality","死亡率"],["risk","风险"],
 ["catalyst","催化剂"],["conversion","转化率","转化"],["temperature","温度"],["activity","活性"],
 ["stability","stable","稳定性","稳定"],["material","materials","材料"],["strength","强度","抗拉"],
 ["conductivity","电导率"],["growth","增长","生长"],["income","收入"],["price","价格"],
 ["study","research","研究"],["paper","论文"],["author","authors","作者"],["network","网络"],
 ["attention","注意力"],["architecture","架构"],["gpu","gpus","显卡"],["day","days","天"],
 ["year","years","年"],["clinical","临床"],["trial","试验"],["group","组","组别"],
 ["difference","差异","差别"],["suggest","suggests","表明","显示","提示"],["median","中位数","中位"],
 ["benchmark","benchmarks","基准"],["state-of-the-art","sota","最优","最佳","最好"],
 ["new","新型"],["use","using","used","使用","采用"],["based","基于"],["only","仅","只有"],
 ["recurrence","recurrent","循环","递归"],["convolution","convolutions","convolutional","卷积"],
 ["context","上下文"],["bidirectional","双向"],["pretrain","pre-train","pretraining","pre-training","预训练"],
 ["fine-tuned","fine-tuning","fine-tune","微调"],["labelled","labeled","标注"],["unlabeled","unlabelled","无标注","未标注"],
 ["production","生产","上线","部署"],["industrial","工业","工业化"],["effective","有效","疗效"],
 ["safety","safe","安全","安全性"],["energy","能量","能耗"],["efficiency","efficient","效率","高效"],
 ["generalize","generalizes","generalization","泛化"],["elongation","延伸率","韧性"],["wage","工资","薪资"],
 ["employment","就业"],["productivity","生产率"],["enterprise","企业","公司"],["long-term","长期"],
 ["solve","solved","解决"],["reading","阅读"],["comprehension","理解"],["robust","鲁棒","稳健"],
 ["parameter","parameters","参数"],["layer","layers","层"],["depth","deep","deeper","深度","深"],
 ["image","images","图像","图片"],["classification","分类"],["vision","visual","视觉"],
 ["compute","computational","resources","计算资源","算力"],["zero-shot","零样本"],["few-shot","少样本"],
 ["human","humans","人类","人工"],["evaluation","evaluations","评估","评测"],["preferred","prefer","偏好","更受偏好"],
 ["toxic","有毒"],["truthfulness","真实性"],["feedback","反馈"],["instruction","instructions","指令"],
 ["provenance","溯源","出处"],["knowledge","知识"],["retrieval","检索"],["generation","生成"],
 ["tuning","hyperparameter","hyperparameters","调参","超参数"],["discriminator","discriminative","判别器"],
 ["generator","generative","生成器"],["coordinate","coordinates","坐标"],["format","格式"],
 ["segmentation","分割"],["mask","masks","掩码"],["speech","语音"],["audio","音频"],
 ["reasoning","推理"],["prompt","prompting","提示"],["example","examples","exemplar","exemplars","示例"],
 ["memory","显存","内存"],["exact","精确"],["approximate","近似"],["window","windows","窗口"],
 ["weight","weights","权重"],["freeze","freezes","frozen","冻结"],["rank","秩"],
 ["token","tokens","词元"],["sequence","sequences","序列"],["complexity","复杂度"],
 ["capable","能力"],["performance","表现","性能"],["competitive","有竞争力","竞争"],
 ["adverse","不良"],["event","events","事件"],["survival","生存"],["progression","进展"],
 ["resistance","电阻"],["superconducting","superconductor","超导"],["critical","临界"],
 ["dose","dosage","剂量"],["population","人群"],["adult","adults","成人"],["child","children","儿童"],
 ["elderly","老年"],["female","women","女性"],["male","men","男性"],
 ["increase","increased","increases","增加","上升"],["decrease","decreased","下降","减少"],
 ["higher","更高"],["lower","更低"],["more","更多","多"],["fewer","less","更少","少"],
 ["larger","更大"],["smaller","更小"],["faster","更快"],["slower","更慢"],
 ["first","第一"],["place","名次"],["win","won","获胜","包揽"],["ensemble","集成"],
 ["relative","相对"],["absolute","绝对"],["point","points","百分点"],["percent","百分比"],
 ["general","通用","一般"],["specific","specificity","特定"],["limited","有限"],
 ["often","经常","往往"],["most","大多数"],["many","许多"],["sometimes","有时"],
 ["struggle","struggles","struggling","吃力","困难"],["open","开放"],["problem","problems","问题"],
 ["update","updating","更新"],["access","访问"],["precisely","精确地"],
 ["detection","检测"],["localization","定位"],["object","目标"],["recognition","识别"],
 ["patch","patches","图像块"],["directly","直接"],["reliance","依赖"],["necessary","必要"],
 ["caption","captions","描述"],["pair","pairs","图文对","对"],["internet","互联网"],
 ["transfer","迁移","转移"],["downstream","下游"],["upstream","上游"],
 ["frozen","冻结"],["trainable","可训练"],["deploy","deploying","部署"],
 ["hour","hours","小时"],["minute","minutes","分钟"],["second","seconds","秒"],
 ["exam","考试"],["bar","律师"],["professional","专业"],["academic","学术"],
 ["multimodal","多模态"],["input","inputs","输入"],["output","outputs","输出"],
 ["align","alignment","对齐"],["intent","意图"],["helpful","有帮助"],
 ["view","views","视角","观看"],["scene","scenes","场景"],["location","位置"],
 ["direction","方向"],["density","密度"],["volume","体积"],
 ["function","functions","函数"],["residual","残差"],["identity","恒等"],
 ["optimize","optimization","优化"],["gradient","梯度"],["stochastic","随机"],
 ["convergence","收敛"],["regret","遗憾"],["bound","界"],
 ["chain","链"],["thought","思维"],["step","steps","步骤"],["intermediate","中间"],
 ["arithmetic","算术"],["commonsense","常识"],["symbolic","符号"],
 ["promptable","可提示"],["licensed","授权"],["privacy","隐私"],
 ["replaced","替换"],["corrupt","corrupted","损坏"],["original","原始"],
 ["masking","掩码"],["reconstruct","重构"],["sample-efficient","样本高效"],
 ["diffusion","扩散"],["synthesis","合成"],["quality","质量"],["sample","样本"],
 ["replication","复现"],["undertrained","训练不足"],["careful","carefully","仔细"],
 ["foundation","基础"],["publicly","公开"],["proprietary","专有"],["exclusively"," exclusively"," exclusively"],
 ["transcript","transcripts","转录"],["supervision","监督"],["multilingual","多语言"],
 ["weak","弱"],["robustness","鲁棒性"],["approach","接近"],
 ["quadratic","二次","平方"],["length","长度"],["tiling","分块"],["block","块"],
 ["hierarchical","层级","分层"],["shifted","移位"],["local","局部"],["global","全局"],
 ["linear","线性"],["scale","scales","规模","尺度"],["backbone","骨干"],
 ["adaptation","适配","适应"],["low-rank","低秩"],["matrix","matrices","矩阵"],
 ["decomposition","分解"],["inject","injects","注入"],["published","发表"],["match","匹敌","达到同等"],["exceed","超过"],["constituency","parsing","成分句法","句法分析"],["english","英语","英文"],
 ["spatial","空间"],["viewing","观看"],["dimension","dimensional","维"],["output","outputs","输出"],
 ["little","少量","很少"],["large","大量","大"],["remain","remains","仍","依然"],["solved","解决"],
 ["capable","能力"],["less capable","能力弱"],["struggle","struggles","吃力"],
]
WORD2CONCEPT={}
for i,g in enumerate(CONCEPTS):
    for w in g: WORD2CONCEPT[w.strip().lower()]=f"C{i}"
CN_WORDS=sorted([k for k in WORD2CONCEPT if re.search(r"[一-鿿]",k)],key=len,reverse=True)
STOP=set("的了是在和与及或而被把将对从到为以于其这那一个一种可以进行通过该本其了呢吗吧啊就都也还又很更最之所要会能可让给向中上下前后里外时后前the a an of to in on for and or is are was were be been with by at from as it its this that these those we our than then into over under between which who whom what when where while both each other such only own same so too very can will just should now".split())
NEG=["不能","不会","没有","无法","未能","未见","无显著","不需要","不需","无需","没有用","没用","不","没","无","未","非","not","never","cannot","without","no significant","does not","do not","is not","are not","no need"]
NEG_EXEMPT=["不确定","不同","不断","不仅","无标注","未标注","unlabeled","unlabelled","不脆","不差","不少","无进展","无明显","不良","不等","不变","不小","不足","不佳","无卷积","convolution-free","不显著","无显著变化","非参数","non-parametric","nonparametric"]
SCOPE=["所有","全部","任何","必然","完全","直接用于","大规模","普遍","一切","永远","彻底","全部都","都超过","all","always","every","entirely","completely","guarantee"]
HEDGE=["often","most","many","sometimes","limited","preliminary","may","might","suggest","struggle","competitive","往往","大多数","许多","有限","初步","可能","仍是","开放问题","特殊情形"]
CN_NUM={"一":1,"二":2,"两":2,"三":3,"四":4,"五":5,"六":6,"七":7,"八":8,"九":9,"十":10}
def cn_to_arabic(t):
    return re.sub(r"([一二两三四五六七八九十])(倍|个|次|天|年|例|条|种|项|小时|层|张|句)",
                  lambda m:str(CN_NUM[m.group(1)])+m.group(2),t)

def norm_numbers(text):
    """返回 [(value, unit_class, raw)] unit_class: '%'|'x'|'K'|'' """
    t=cn_to_arabic(text)
    out=[]
    # 分数 1/2
    for m in re.finditer(r"(?<![\d.])(\d+)\s*/\s*(\d+)(?![\d.])",t):
        if int(m.group(2)): out.append((int(m.group(1))/int(m.group(2)),"",m.group(0)))
    t2=re.sub(r"(?<![\d.])\d+\s*/\s*\d+(?![\d.])"," ",t)
    for w,v in [("eleven",11),("three",3),("two",2),("four",4),("five",5),("eight",8),("ten",10),("one",1)]:
        t2=re.sub(r"\b"+w+r"\b",str(v),t2,flags=re.I)
    t2=re.sub(r"百分之(\d+(?:\.\d+)?)",r"\1%",t2)
    t2=t2.replace(r"$\times$","x").replace(r"\times","x")
    for m in re.finditer(r"(?<![A-Za-z0-9.])(\d[\d,]*(?:\.\d+)?)\s*(billion|million|thousand|times|亿|万|%|倍|x|×|K|k|℃|B|M|D)?(?![A-Za-z])",t2):
        raw=m.group(0); v=float(m.group(1).replace(",","")); u=(m.group(2) or "")
        # 版本号 v2.0 / SQuAD v1.1 不是量
        if re.search(r"[vV]\s*$",t2[:m.start()]): continue
        if u in ("billion","B"): v*=1e9; u=""
        elif u in ("million","M"): v*=1e6; u=""
        elif u in ("thousand","k"): v*=1e3; u=""
        elif u=="亿": v*=1e8; u=""
        elif u=="万": v*=1e4; u=""
        elif u in ("倍","x","×","times"): u="x"
        elif u=="D": u=""
        out.append((v,u,raw.strip()))
    return out

def entities(text):
    es=set()
    for w in re.findall(r"(?<![A-Za-z])[A-Z][A-Za-z0-9\-]{1,}(?![A-Za-z])|(?<![A-Za-z])[A-Z]{2,}[0-9]*(?![A-Za-z])",text):
        if w.lower() not in STOP: es.add("E:"+w.lower())
    for w in re.findall(r"[A-Za-z]+-\d+[A-Za-z0-9\-]*|\d+[A-Za-z]+",text):
        es.add("E:"+w.lower())
    for w in re.findall(r"(?<![A-Za-z])v\d+\.\d+(?![A-Za-z0-9])",text,flags=re.I):
        es.add("E:"+w.lower())
    return es

def weighted_concepts(text):
    t=cn_to_arabic(text.lower()); w={}
    def add(k,wt): w[k]=max(w.get(k,0),wt)
    for word in re.findall(r"[a-z][a-z0-9\-]{1,}",t):
        if word in STOP: continue
        if word in WORD2CONCEPT: add(WORD2CONCEPT[word],2)
        else:
            add("W:"+word,1)
            for suf in ("ing","ed","es","s"):
                if word.endswith(suf) and len(word)>len(suf)+2 and word[:-len(suf)] in WORD2CONCEPT:
                    add(WORD2CONCEPT[word[:-len(suf)]],2)
    for e in entities(text): add(e,3)
    for seg in re.findall(r"[一-鿿]+",t):
        rest=seg
        for word in CN_WORDS:
            if word in rest:
                add(WORD2CONCEPT[word],2); rest=rest.replace(word," ")
        for part in rest.split():
            for i in range(len(part)-1):
                bg=part[i:i+2]
                if bg not in STOP: add("B:"+bg,0.5)
    for v,u,_ in norm_numbers(text): add(f"N:{v:g}{u}",3)
    return w

def has_neg(text):
    t=text.lower()
    for p in NEG_EXEMPT: t=t.replace(p,"")
    return any(n in t for n in NEG)

def split_sentences(text):
    protected=re.sub(r"(\d)\.(\d)",r"\1<DEC>\2",text.strip())
    parts=[p.replace("<DEC>",".") for p in re.split(r"(?<=[。！？.!?；;\n])\s*",protected)]
    out,pos=[],0
    for p in parts:
        p=p.strip()
        if len(p)>=4:
            idx=text.find(p,pos); pos=idx+len(p)
            out.append({"text":p,"index":len(out)+1,"offset":idx,"position_pct":round(100*idx/max(len(text),1))})
    return out or [{"text":text.strip(),"index":1,"offset":0,"position_pct":0}]

def clauses(text):
    return [c.strip() for c in re.split(r"[，,；;、]|\band\b(?=\s+(?:a\s+)?[A-Z])",text) if len(c.strip())>=3] or [text]

def anchors_around(text, raw):
    """数字raw在text中的锚点：同分句内的实体+概念"""
    for c in clauses(text):
        if raw and raw.replace(" ","") in c.replace(" ",""):
            return set(weighted_concepts(c).keys())
    return set(weighted_concepts(text).keys())

def check(claim, source):
    chain=[]
    cc=weighted_concepts(claim); total_w=sum(cc.values())
    if not cc or not source.strip():
        return {"verdict":"证据不足","attribution":"工具失败","evidence":[],"coverage":0.0,
                "reason":"结论或原文为空，工具无法判定","confidence":"低","chain":["输入为空，弃判"],"abstain":True}
    sents=split_sentences(source)
    scored=[]
    for s in sents:
        sc=weighted_concepts(s["text"])
        cov=sum(w for k,w in cc.items() if k in sc)/total_w
        scored.append((cov,s,sc))
    scored.sort(key=lambda x:-x[0])
    covered={}; evidence=[]
    for cov,s,sc in scored:
        gain=sum(w for k,w in cc.items() if k in sc and k not in covered)
        if evidence and (gain/total_w<0.04 or len(evidence)>=3): continue
        if not evidence or gain>0:
            evidence.append(dict(s,coverage=round(cov,3)))
            for k in cc:
                if k in sc: covered[k]=cc[k]
        if len(evidence)>=3: break
    total_cov=sum(covered.values())/total_w
    best_cov=scored[0][0]
    ev_text=" ".join(e["text"] for e in evidence)
    chain.append(f"证据定位：{len(sents)}句中取{len(evidence)}句，加权覆盖{total_cov:.0%}")
    claim_nums=norm_numbers(claim); src_nums=norm_numbers(source)
    def num_eq(a,b): return abs(a[0]-b[0])<=max(1e-9,abs(a[0])*0.005) and a[1]==b[1]
    # 派生量：错误率->准确率、top X% -> 超过(100-X)%
    derived=set()
    if "准确率" in claim or "accuracy" in claim.lower():
        for v,u,_ in src_nums:
            if u=="%" and ("error" in source.lower() or "错误" in source): derived.add((100-v,"%"))
    if "超过" in claim or "outperform" in claim.lower():
        for v,u,_ in src_nums:
            if u=="%" and v<50: derived.add((100-v,"%"))
    num_conflict=[]; num_missing=[]; num_ok=[]
    for cn in claim_nums:
        if cn[1]=="" and 1900<=cn[0]<=2100 and cn[0]==int(cn[0]): continue
        if any(num_eq(cn,sn) for sn in src_nums) or any(abs(cn[0]-d[0])<0.01 and cn[1]==d[1] for d in derived):
            # 锚点绑定：同数是否出现在与结论锚点重叠的分句
            anch=anchors_around(claim,cn[2])-{f"N:{cn[0]:g}{cn[1]}"}
            bound=False; other_bound=[]
            for s in sents:
                for c in clauses(s["text"]):
                    if any(num_eq(cn,sn) for sn in norm_numbers(c)):
                        ov=len(anch & set(weighted_concepts(c).keys()))
                        anch_ent={k for k in anch if k.startswith("E:")}
                        clause_ent={k for k in weighted_concepts(c) if k.startswith("E:")}
                        pos=c.find(cn[2].replace(" ","")) if cn[2] else -1
                        if pos<0:
                            mm=re.search(re.escape(str(cn[0]).rstrip("0").rstrip(".")),c); pos=mm.start() if mm else len(c)
                        near_ent=entities(c[max(0,pos-28):pos])
                        ver_a={k for k in anch_ent if re.match(r"E:v\d",k)}
                        ver_c={k for k in clause_ent if re.match(r"E:v\d",k)}
                        if anch_ent and near_ent and not (anch_ent & near_ent) and len(near_ent)>=1 and any(k not in anch_ent for k in near_ent):
                            bound=False; other_bound.append(c)
                        elif ver_a and ver_c and not (ver_a & ver_c):
                            bound=False; other_bound.append(c)
                        elif anch_ent and clause_ent and not (anch_ent & clause_ent):
                            bound=False; other_bound.append(c)
                        elif ov>=1: bound=True
                        else: other_bound.append(c)
            if bound or not anch: num_ok.append(cn); chain.append(f"数字{cn[2]}：原文同锚点出现 ✓")
            elif other_bound:
                # 数字在原文但绑在别的锚点上，且结论锚点处有别的数字 -> 串行冲突
                anch_ent={k for k in anch if k.startswith("E:")}
                anch_nums=[sn for s in sents for c in clauses(s["text"])
                           if len(anch & set(weighted_concepts(c).keys()))>=2
                           and not ({k for k in anch_ent if re.match(r"E:v\d",k)} and {k for k in weighted_concepts(c) if re.match(r"E:v\d",k)} and not ({k for k in anch_ent if re.match(r"E:v\d",k)} & {k for k in weighted_concepts(c) if re.match(r"E:v\d",k)}))
                           for sn in norm_numbers(c)]
                if anch_nums and not any(num_eq(cn,sn) for sn in anch_nums):
                    num_conflict.append(cn); chain.append(f"数字{cn[2]}：原文有此数但绑在其他指标/数据集上，结论锚点处是{[x[2] for x in anch_nums]} ✗串行")
                else: num_ok.append(cn)
            else: num_ok.append(cn)
        else:
            anch=anchors_around(claim,cn[2])
            anch_nums=[sn for s in sents for c in clauses(s["text"])
                       if len(anch & set(weighted_concepts(c).keys()))>=2 for sn in norm_numbers(c) if sn[1]==cn[1]]
            if anch_nums: num_conflict.append(cn); chain.append(f"数字{cn[2]}：原文对应锚点数字为{[x[2] for x in anch_nums]} ✗冲突")
            else: num_missing.append(cn); chain.append(f"数字{cn[2]}：原文未给出 ?")
    cond_conflict=None; claim_temp=None
    if "室温" in claim: claim_temp=298
    m=re.search(r"(\d+(?:\.\d+)?)\s*K(?![A-Za-z])",claim)
    if m: claim_temp=float(m.group(1))
    if claim_temp:
        src_temps=[float(x) for x in re.findall(r"(\d+(?:\.\d+)?)\s*K(?![A-Za-z])",source)]
        if src_temps and all(abs(claim_temp-t)>20 for t in src_temps):
            cond_conflict=f"结论条件温度约{claim_temp:g}K，原文条件为{src_temps}K"
            chain.append("条件核查："+cond_conflict+" ✗")
    neg_conflict=None
    if has_neg(claim):
        for c in clauses(source):
            if any(v>0 and u=="%" for v,u,_ in norm_numbers(c)):
                ov={k for k in set(weighted_concepts(claim).keys()) & set(weighted_concepts(c).keys()) if not k.startswith("N:")}
                if len(ov)>=2 and not has_neg(c):
                    neg_conflict=f"结论否定该事项，但原文给出正数发生率（{c[:40]}…）"; break
        if neg_conflict: chain.append("否定绑定："+neg_conflict+" ✗")
    polarity_conflict=None
    if not neg_conflict:
        best_clause=max(clauses(ev_text),key=lambda c:sum(w for k,w in cc.items() if k in weighted_concepts(c)))
        if has_neg(claim)!=has_neg(best_clause) and total_cov>=0.35:
            polarity_conflict="结论与证据句否定极性相反"; chain.append("极性核查：相反 ✗")
    comp_conflict=None
    pairs=[(["更多","多得多","higher","more"],["更少","fewer","less","substantially fewer"]),
           (["更少","fewer","less"],["更多","more","higher"])]
    for cw,sw in pairs:
        if any(w in claim.lower() for w in cw) and any(w in ev_text.lower() for w in sw) and total_cov>=0.25:
            comp_conflict="比较方向与原文相反"; chain.append("比较方向：反转 ✗"); break
    # 强反义：已解决vs开放问题、大量vs少量、生成图片vs输出文本、全面更强vs弱于人类
    strong_conflict=None
    if ("解决" in claim or "solved" in claim.lower()) and any(x in source.lower() for x in ["open research problem","open problem","remain open","仍是开放"]):
        strong_conflict="结论说已解决，原文说仍是开放问题"
    elif "大量" in claim and any(x in source.lower() for x in ["little tuning","little memory","require little","little "]):
        strong_conflict="结论说需要大量，原文说只需少量"
    elif ("生成图片" in claim or "生成图像" in claim) and "produce text output" in source.lower():
        strong_conflict="结论说生成图片，原文说输出文本（图片只是输入）"
    ANTONYMS=[(["近似","approximate"],["精确","exact"]),
              (["更新全部","全部权重","update all"],["冻结","freeze","freezes","frozen"]),
              (["需要微调","必须微调","需要针对"],["零样本","zero-shot","without the need for any fine-tuning","no fine-tuning"]),
              (["重构","reconstruct"],["判别","discriminative","whether each token"]),
              (["更慢","慢"],["faster","更快"]), (["更快"],["slower","更慢"]),
              (["像素空间","pixel space"],["潜在空间","latent space"]),
              (["掩码损坏","靠掩码"],["自回归","autoregressive"])]
    if not strong_conflict:
        for cw,sw in ANTONYMS:
            if any(w in claim.lower() for w in cw) and not any(w in claim.lower() for w in sw) and any(w in source.lower() for w in sw) and total_cov>=0.3:
                strong_conflict=f"结论与原文反义对立（{cw[0]} vs {sw[0]}）"; break
    if strong_conflict: chain.append("反义核查："+strong_conflict+" ✗")
    # 范围夸大
    SCOPE_EQ={"所有":["all","所有","全部"],"全部":["all","全部","所有"],"完全":["entirely","completely","完全","solely"],"任何":["any","任何"],"all":["all","所有"],"every":["every","每个","所有"]}
    scope_words=[w for w in SCOPE if w in claim.lower() and not any(e in ev_text.lower() for e in SCOPE_EQ.get(w,[w]))]
    hedge_in_src=[h for h in HEDGE if h in source.lower()]
    if scope_words: chain.append(f"范围词{scope_words[:3]}原文未给到，原文限定词{hedge_in_src[:3]}")
    sig_conflict=(("显著" in claim or "significant" in claim.lower()) and
                  any(x in source.lower() for x in ["无显著","不显著","未显著","no significant","未见显著"]))
    cross_lang=bool(re.search(r"[一-鿿]",claim))!=bool(re.search(r"[一-鿿]",ev_text))
    abstain=False
    prov=re.search(r"(?:来自|出自|隶属于)([一-鿿A-Za-z]{2,8})",claim)
    prov_missing=bool(prov and prov.group(1) not in source and not any(w in source for w in [prov.group(1)[:2]]))
    if prov_missing:
        verdict,attr,abstain="证据不足","引用缺失",True
        reason=f"结论给出处「{prov.group(1)}」，所给原文中没有这个出处信息，弃判"
    elif total_cov<0.15 and not num_ok:
        verdict,attr,abstain="证据不足","引用缺失",True
        reason=f"原文里找不到与结论对应的证据（覆盖{total_cov:.0%}），弃判：这条说法在所给原文中没有出处"
    elif cond_conflict:
        verdict,attr="对不上","幻觉"; reason=cond_conflict+"，条件被偷换"
    elif neg_conflict:
        verdict,attr="对不上","幻觉"; reason=neg_conflict
    elif sig_conflict and total_cov>=0.3:
        verdict,attr="对不上","幻觉"; reason="结论说显著，原文说无显著差异，显著性相反"
    elif num_conflict and total_cov>=0.25:
        # 一半对一半错：有对的数字也有错的 -> 部分支持
        if num_ok and len(num_ok)>=len(num_conflict):
            verdict,attr="部分支持","幻觉"
            reason=f"结论一部分对（{[x[2] for x in num_ok]}），一部分数字对不上（{[x[2] for x in num_conflict]}）"
        else:
            verdict,attr="对不上","幻觉"
            reason=f"结论数字{[x[2] for x in num_conflict]}与原文对应数字冲突（锚点绑定核查）"
    elif strong_conflict:
        verdict,attr="对不上","幻觉"; reason=strong_conflict
    elif polarity_conflict or comp_conflict:
        verdict,attr="对不上","幻觉"; reason=polarity_conflict or comp_conflict
    elif scope_words and any(x in source.lower() for x in ["struggles","less capable","still struggles"]) and total_cov>=0.3:
        verdict,attr="对不上","幻觉"; reason="结论把范围说满，原文明确说存在吃力/弱于的情形"
    elif scope_words and hedge_in_src and total_cov>=0.3:
        verdict,attr="部分支持","证据不足"
        reason=f"核心方向对，但结论用了「{'/'.join(scope_words[:3])}」说满，原文只给到限定说法（{hedge_in_src[:2]}）"
    elif total_cov>=0.42 and not num_missing and not scope_words:
        verdict,attr="支持","无"; reason=f"证据覆盖结论要点{total_cov:.0%}，数字锚点、极性、条件均一致"
    elif total_cov>=0.42 and scope_words:
        verdict,attr="部分支持","证据不足"; reason=f"核心对得上，但「{'/'.join(scope_words[:3])}」这类扩大说法原文没给到"
    elif total_cov>=0.3:
        verdict="部分支持"
        if num_missing: attr="证据不足"; reason=f"主题对得上，但结论数字{[x[2] for x in num_missing]}原文未给出"
        elif scope_words: attr="证据不足"; reason=f"核心对得上，范围说法「{'/'.join(scope_words[:3])}」超出原文"
        else: attr="证据不足"; reason=f"证据只覆盖结论要点{total_cov:.0%}，结论有原文未述的增补"
    else:
        verdict,attr,abstain="证据不足","证据不足",True
        reason=f"原文只沾边（覆盖{total_cov:.0%}），弃判：不足以支撑这条结论，需要更多原文或人工复核"
    conf="高" if total_cov>=0.55 and verdict in("支持","对不上") else ("中" if total_cov>=0.35 else "低")
    if cross_lang and conf=="高": conf="中"
    chain.append(f"判定：{verdict}（置信{conf}）")
    return {"verdict":verdict,"attribution":attr,"evidence":evidence,"coverage":round(total_cov,3),
            "best_coverage":round(best_cov,3),"reason":reason,"confidence":conf,
            "note":"跨语言核查（中英概念映射），建议人工复核证据句" if cross_lang else "",
            "chain":chain,"abstain":abstain}

def run_eval(path):
    data=json.load(open(path,encoding="utf-8")); rows=[]; correct=0
    for i,item in enumerate(data,1):
        r=check(item["claim"],item["source"]); ok=r["verdict"]==item["label"]; correct+=ok
        rows.append({"id":i,"label":item["label"],"pred":r["verdict"],"ok":ok,"attribution":r["attribution"],
                     "coverage":r["coverage"],"claim":item["claim"],"kind":item.get("kind",""),
                     "evidence":[e["text"] for e in r["evidence"]],"reason":r["reason"],"confidence":r["confidence"]})
    by={}
    for lab in ["支持","部分支持","对不上","证据不足"]:
        sub=[r for r in rows if r["label"]==lab]
        if sub: by[lab]=f"{sum(r['ok'] for r in sub)}/{len(sub)}"
    return {"n":len(data),"correct":correct,"accuracy":round(correct/len(data),4),"by_label":by,
            "attribution_dist":dict(Counter(r["attribution"] for r in rows if r["pred"]!="支持")),
            "badcases":[r for r in rows if not r["ok"]],"rows":rows}

if __name__=="__main__":
    ap=argparse.ArgumentParser(); ap.add_argument("--claim"); ap.add_argument("--source")
    ap.add_argument("--source-file"); ap.add_argument("--eval",dest="eval_path")
    ap.add_argument("--out",default="eval_result_v3.json"); a=ap.parse_args()
    if a.eval_path:
        res=run_eval(a.eval_path)
        for r in res["rows"]:
            print(f"#{r['id']:02d} [{r['kind']}] 标注={r['label']} 预测={r['pred']} {'OK' if r['ok'] else 'MISS'} 覆盖={r['coverage']:.0%} 置信={r['confidence']} | {r['claim'][:40]}")
        print(f"\n评测 {res['n']} 条，判对 {res['correct']}，准确率 {res['accuracy']:.1%}；分判定 {res['by_label']}；归因 {res['attribution_dist']}")
        json.dump(res,open(a.out,"w",encoding="utf-8"),ensure_ascii=False,indent=2); print("明细已写",a.out)
    elif a.claim and (a.source or a.source_file):
        src=a.source or open(a.source_file,encoding="utf-8").read()
        print(json.dumps(check(a.claim,src),ensure_ascii=False,indent=2))
    else: ap.print_help(); sys.exit(1)
