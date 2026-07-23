import argparse, json, traceback
from pathlib import Path
from rich.console import Console
from rich.progress import track
from .config import load
from .collector import run_collect
from .storage import Store
from .media import download_audio
from .transcribe import transcribe
from .organizer import organize
from .exporter import write_note, export_all
from .login import run_login

console=Console()

def run(base: Path, cfg_path: Path):
    cfg=load(cfg_path); out=(base/cfg["output_dir"]).resolve(); out.mkdir(parents=True,exist_ok=True)
    store=Store(out/"state.db")
    videos=run_collect(cfg,base,lambda x:console.print(f"[cyan]{x}[/cyan]"))
    new=[v for v in videos if not store.done(v.aweme_id)]
    console.print(f"共 {len(videos)} 条，新增 {len(new)} 条。")
    for index,v in enumerate(new,1):
        audio=None
        try:
            console.print(f"\n[bold cyan][{index}/{len(new)}] {v.title}[/bold cyan]")
            console.print("  1/4 下载原声音频…")
            audio=download_audio(v,out/"audio"/f"{v.aweme_id}.m4a",base/cfg["cookie_file"])
            console.print("  2/4 本地 Whisper 转写…（首次会加载约 3GB 模型）")
            segs=transcribe(audio,cfg)
            console.print("  3/4 本地 AI 整理…")
            analysis=organize(v,segs,cfg)
            path=write_note(out,v,segs,analysis)
            console.print("  4/4 写入笔记和增量状态…")
            store.save(v.aweme_id,"done",{"video":v.as_dict(),"segments":segs,"analysis":analysis},str(path))
            if not cfg["keep_audio"]: audio.unlink(missing_ok=True)
            console.print(f"  [green]完成：{path.name}[/green]")
        except Exception as e:
            store.save(v.aweme_id,"error",{"video":v.as_dict()},error=f"{type(e).__name__}: {e}")
            console.print(f"[red]{v.title}: {e}[/red]")
    export_all(out,store); console.print(f"[green]完成：{out}[/green]")

def main():
    ap=argparse.ArgumentParser(description="全自动抖音收藏夹知识库")
    ap.add_argument("command",nargs="?",default="run",choices=["run","login"]); ap.add_argument("--config",default="config.yaml")
    args=ap.parse_args(); base=Path.cwd(); cfg_path=(base/args.config).resolve()
    if args.command == "login":
        cfg=load(cfg_path)
        run_login(base/cfg["cookie_file"],cfg["collection_url"],lambda x:console.print(f"[cyan]{x}[/cyan]"))
    else:
        run(base,cfg_path)
