import json, re, shutil
from pathlib import Path
from openpyxl import Workbook

def safe(s):
    s=re.sub(r'[<>:"/\\|?*\x00-\x1f]','_',str(s)).strip().rstrip('. ')
    return s[:100] or "未命名"

def render(video, segments, data):
    raw="\n\n".join(f"[{int(x['start']//60):02d}:{int(x['start']%60):02d}] {x['text']}" for x in segments)
    points="\n".join(f"{i}. {x}" for i,x in enumerate(data.get("knowledge_points",[]),1)) or "- 暂无"
    quotes="\n".join(f"> {x}" for x in data.get("quotes",[])) or "> 暂无"
    ai_tags=data.get("tags") if isinstance(data.get("tags"),list) else []
    tags=list(dict.fromkeys(video.tags+ai_tags))
    return f"""---
title: "{video.title.replace(chr(34), chr(39))}"
author: "{video.author}"
source: "{video.url}"
publish_time: "{video.publish_time}"
category: "{data.get('category','其他')}"
tags: {json.dumps(tags,ensure_ascii=False)}
aweme_id: "{video.aweme_id}"
---

# {video.title}

## 视频基础信息

- 作者：{video.author}
- 原视频：{video.url}
- 发布时间：{video.publish_time or '未知'}
- 收藏时间：{video.collect_time or '平台未提供'}
- 标签：{'、'.join(tags) or '无'}

## 完整原始口播全文

{raw}

## 分段整理正文

{data.get('clean_text','')}

## 核心知识点

{points}

## 金句 / 高能摘录

{quotes}

## 适用场景 / 价值总结

{data.get('scenarios','')}
"""

def write_note(out: Path, video, segments, data):
    cat=safe(data.get("category","其他")); folder=out/"notes"/cat; folder.mkdir(parents=True,exist_ok=True)
    path=folder/f"【{cat}】{safe(video.title)}.md"; path.write_text(render(video,segments,data),"utf-8"); return path

def export_all(out: Path, store):
    rows=[]
    for raw,path in store.rows():
        d=json.loads(raw); rows.append((d,path))
    wb=Workbook(); ws=wb.active; ws.title="知识库"; ws.append(["ID","标题","作者","分类","链接","发布时间","笔记路径"])
    text=[]
    for d,path in rows:
        v=d["video"]; a=d["analysis"]
        ws.append([v["aweme_id"],v["title"],v["author"],a.get("category","其他"),v["url"],v["publish_time"],path])
        p=Path(path)
        if p.exists(): text.append(p.read_text("utf-8"))
    ws.freeze_panes="A2"; ws.auto_filter.ref=ws.dimensions
    for col,w in zip("ABCDEFG",[20,45,18,12,45,22,55]): ws.column_dimensions[col].width=w
    wb.save(out/"知识库总表.xlsx"); (out/"知识库汇总.txt").write_text("\n\n"+("\n\n"+"="*72+"\n\n").join(text),"utf-8")
    archive=out/"全部MD笔记"; shutil.make_archive(str(archive),"zip",out/"notes")
