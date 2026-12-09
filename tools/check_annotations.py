"""校验引言标注文件：键是否齐全、取值是否在允许范围内、行号是否落在来源文件内。
用法: python check_annotations.py <项目目录> [编号 ...]   （不带编号则检查全部）
"""
import glob, json, os, sys

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
LABELS = {"背景", "问题", "现状", "缺口", "思路", "方法要点", "结果预告", "贡献", "结构", "其他"}
ENUM = {
    "论文类型": {"方法", "系统", "数据集或基准", "科学发现"},
    "行号来源": {"intro", "text"},
    "相关工作位置": {"引言之后", "实验之后", "引言内的小节", "融入引言正文", "附录", "无"},
    "第一句切入": {"应用需求", "任务定义", "现有方法现状", "具体难题", "直接陈述本文", "其他"},
    "缺口表述方式": {"直接指出局限", "通过对比引出", "以设问提出", "不明确"},
    "缺口具体程度": {"具体", "笼统", "无"},
    "贡献呈现形式": {"列表", "段内叙述", "无显式表述"},
    "贡献与缺口对应": {"是", "部分", "否", "不适用"},
    "首图类型": {"无", "效果展示", "方法概览", "对比图", "其他"},
    "量化结果类型": {"性能数字", "仅规模或设定数字", "无"},
}
BOOL = ["独立相关工作章节", "与最接近工作的明确区分", "预告量化结果", "提到开源", "首图在前两页", "文章结构段"]
KEYS = ["编号", "引言内小节", "段落", "缺口段", "本文首次出现段", "贡献条数", "贡献类型", "引言引用条数",
        "值得借鉴的结构", "新手易错而本文做对的地方", "备注"] + list(ENUM) + BOOL
CTYPES = {"方法", "系统", "理论", "实验结论", "开源", "数据集"}


def check(cid):
    errs = []
    path = os.path.join(ROOT, "data", "annotations", cid + ".json")
    if not os.path.exists(path):
        return ["文件不存在"]
    try:
        a = json.load(open(path, encoding="utf-8"))
    except Exception as e:
        return ["JSON 解析失败: %s" % e]
    for k in KEYS:
        if k not in a:
            errs.append("缺少键 " + k)
    if errs:
        return errs
    if a["编号"] != cid:
        errs.append("编号与文件名不一致")
    for k, allowed in ENUM.items():
        if a[k] not in allowed:
            errs.append("%s 取值不在范围内: %r" % (k, a[k]))
    for k in BOOL:
        if not isinstance(a[k], bool):
            errs.append("%s 应为 true/false" % k)
    if not set(a["贡献类型"]) <= CTYPES:
        errs.append("贡献类型取值不在范围内: %r" % a["贡献类型"])
    src = os.path.join(ROOT, "corpus", a["行号来源"], cid + ".txt")
    n = len(open(src, encoding="utf-8").read().split("\n"))
    paras = a["段落"]
    if not paras:
        errs.append("段落为空")
    for i, p in enumerate(paras, 1):
        if p.get("段") != i:
            errs.append("段号不连续: 第 %d 个" % i)
        if p.get("主") not in LABELS or (p.get("次") is not None and p.get("次") not in LABELS):
            errs.append("第 %d 段功能标签不在范围内" % i)
        if not p.get("概括"):
            errs.append("第 %d 段缺概括" % i)
        for r in p.get("行") or [[0, 0]]:
            if not (isinstance(r, list) and len(r) == 2 and 1 <= r[0] <= r[1] <= n):
                errs.append("第 %d 段行号越界: %r（文件共 %d 行）" % (i, r, n))
    for k in ["缺口段", "本文首次出现段"]:
        if a[k] is not None and not (isinstance(a[k], int) and 1 <= a[k] <= len(paras)):
            errs.append("%s 超出段落数" % k)
    return errs


if __name__ == "__main__":
    ids = sys.argv[2:] or sorted(os.path.basename(p)[:-5] for p in glob.glob(os.path.join(ROOT, "data", "annotations", "*.json")))
    bad = 0
    for cid in ids:
        e = check(cid)
        bad += bool(e)
        print(cid, "通过" if not e else "有问题: " + "; ".join(e))
    print("共 %d 篇，%d 篇有问题" % (len(ids), bad))
    sys.exit(1 if bad else 0)
