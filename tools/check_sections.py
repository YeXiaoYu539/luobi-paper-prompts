"""校验章节标注文件（摘要、相关工作、方法、实验、结论）：键是否齐全、取值是否在允许范围内。
用法: python check_sections.py <项目目录> [编号 ...]   （不带编号则检查全部）
"""
import glob, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
SENT = {"背景", "问题", "缺口", "本文", "方法", "实验", "结果", "意义", "开源", "局限", "其他"}
LEVEL = {"多数", "部分", "很少"}
S = {
 "摘要": {"词数": int, "句数": int, "句子功能": list, "第一句切入": {"领域背景", "具体问题", "现有方法的不足", "直接陈述本文"},
        "本文首次出现句": int, "含缺口": bool, "含量化结果": bool, "量化数字个数": int, "结果有比较对象或条件": bool,
        "结尾句": {"结果", "意义或影响", "开源", "局限", "其他"}, "提到开源": bool, "空泛形容词": list},
 "相关工作": {"位置": {"引言之后", "实验之后", "结论之前", "引言内的小节", "融入引言正文", "附录", "无"}, "词数": int,
          "组织方式": {"按方法类别", "按问题或任务", "按时间", "逐篇罗列", "其他"}, "类别数": int, "有小标题": bool,
          "每类末尾说明与本文的关系": {"是", "部分", "否"}, "点名最接近的工作并说明差别": bool,
          "先肯定再指出不足": {"是", "部分", "否"}, "引用条数": int},
 "方法": {"词数": int, "小节数": int, "小节标题": {"描述性", "编号或泛称", "混合"}, "开头先给全貌": bool, "有总览图": bool,
        "总览图在方法开头附近": bool, "先定义问题和符号": bool, "关键设计给出理由": LEVEL, "理由的写法": str,
        "明说假设或适用条件": bool, "有算法框或伪代码": bool, "公式数量": {"无", "少于 10", "10 到 30", "30 以上"},
        "实现细节位置": {"方法内", "实验内", "附录或补充材料", "无"}, "超参数给出": {"完整", "部分", "无"}},
 "实验": {"词数": int, "开头列出要回答的问题或实验目标": bool, "实验设置": dict, "对比基线数量": int, "基线选择有理由": bool,
        "有消融实验": bool, "有真实世界或实物实验": bool, "报告方差或重复次数": {"是", "部分", "否"}, "报告运行时间或计算量": bool,
        "展示失败案例或局限": bool, "结果段先给结论再给数字": LEVEL, "结果有解释原因": LEVEL,
        "每个实验对应一个主张或贡献": {"是", "部分", "否"}, "表格数": int, "图数": int},
 "结论": {"标题": str, "词数": int, "段数": int, "内容": list, "局限": {"具体", "笼统", "无"},
        "局限所在": {"结论内", "独立的局限小节", "讨论内", "无"}, "引入了正文没有的新结果": bool, "与摘要大段重复": bool},
}
CONC = {"复述做了什么", "关键结果数字", "意义或影响", "局限", "未来工作", "其他"}
SETUP = {"数据集或场景", "对比基线", "评价指标", "实现或硬件细节"}


def check(cid):
    path = os.path.join(ROOT, "data", "annotations_sections", cid + ".json")
    if not os.path.exists(path):
        return ["文件不存在"]
    try:
        a = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return ["JSON 解析失败: %s" % e]
    errs = []
    if a.get("编号") != cid: errs.append("编号不符")
    if not isinstance(a.get("章节结构"), list) or not a["章节结构"]: errs.append("章节结构为空")
    nb = a.get("新手易错而本文做对的地方")
    if not isinstance(nb, list) or not nb: errs.append("新手易错而本文做对的地方 应为非空数组")
    for sec, spec in S.items():
        o = a.get(sec)
        if not isinstance(o, dict):
            errs.append("缺少部分 " + sec); continue
        for k in ("值得借鉴", "备注"):
            if k not in o: errs.append("%s 缺少键 %s" % (sec, k))
        absent = o.get("不存在") is True or (sec == "相关工作" and o.get("位置") == "无")
        for k, t in spec.items():
            if k not in o: errs.append("%s 缺少键 %s" % (sec, k)); continue
            v = o[k]
            if v is None:
                if not absent: errs.append("%s.%s 为 null" % (sec, k))
                continue
            if isinstance(t, set):
                if v not in t: errs.append("%s.%s 取值 %r 不在 %s" % (sec, k, v, "/".join(sorted(t))))
            elif t is int:
                if not isinstance(v, int) or isinstance(v, bool): errs.append("%s.%s 应为整数" % (sec, k))
            elif not isinstance(v, t):
                errs.append("%s.%s 类型应为 %s" % (sec, k, t.__name__))
        if absent: continue
        if sec == "摘要" and isinstance(o.get("句子功能"), list):
            bad = [x for x in o["句子功能"] if x not in SENT]
            if bad: errs.append("摘要.句子功能 有非法标签 %s" % bad)
            if isinstance(o.get("句数"), int) and len(o["句子功能"]) != o["句数"]: errs.append("摘要 句子功能条数与句数不一致")
        if sec == "实验" and isinstance(o.get("实验设置"), dict):
            if set(o["实验设置"]) != SETUP: errs.append("实验.实验设置 的键应为 " + "/".join(sorted(SETUP)))
        if sec == "结论" and isinstance(o.get("内容"), list):
            bad = [x for x in o["内容"] if x not in CONC]
            if bad: errs.append("结论.内容 有非法取值 %s" % bad)
    return errs


if __name__ == "__main__":
    ids = sys.argv[2:] or sorted(os.path.basename(p)[:-4] for p in glob.glob(os.path.join(ROOT, "corpus", "text", "*.txt")))
    bad = 0
    for cid in ids:
        e = check(cid)
        if e:
            bad += 1; print(cid, "；".join(e))
    print("通过 %d / %d" % (len(ids) - bad, len(ids)))
