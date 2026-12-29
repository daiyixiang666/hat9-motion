#!/usr/bin/env python3
"""Pack the whole skill into ONE portable file (and a zip), so it can be handed to any assistant.

  python3 scripts/pack.py            -> dist/hat9-motion.skill.md  +  dist/hat9-motion.zip

The .skill.md is plain Markdown: a short guide on top, then every text file of the skill as a fenced block
headed by a `hat9-file` comment. A chat-only assistant (豆包 / DeepSeek web) can read it and write HTML by hand;
an assistant that can run commands unpacks it with the one-liner printed at the top.
Binary files (SFX) are not embedded: `python3 scripts/sfx.py` regenerates them byte-for-byte.

Only files git would publish are packed: the tracked ones, and new ones that .gitignore does not exclude (those are
listed when packing). Whatever .gitignore excludes stays out, and the finished archive is checked for it again.
Python files that the oldest supported version (3.9) could not read stop the packing.
"""
import ast
import fnmatch
import io
import subprocess
import sys
import tempfile
import tokenize
import zipfile
from pathlib import Path
import h9  # noqa: E402,F401  (UTF-8 on Windows too)

SKILL = Path(__file__).resolve().parent.parent
DIST = SKILL / "dist"
TEXT = {".md", ".py", ".json", ".geojson", ".css", ".js", ".mjs", ".cjs", ".html", ".txt"}
SKIP = {"dist", "build", "renders", "previews", "research", "__pycache__", ".hyperframes"}
NEEDED = "examples/atlas/assets/map/"       # the map data and the paper the `atlas` style itself draws with
# the single file is read from the top by assistants that cannot run commands: what teaches them comes first
FIRST = ("references/craft.md", "references/motion-rules.md", "references/sentence-to-visual.md", "references/video-json.md",
         "references/styles.md", "references/", "styles/", "scenes/", "docs/", "scripts/hat9.py", "scripts/build.py", "scripts/", "runtime/")

MARK = "<!-- hat9" + "-file: "      # split so this source file never contains the marker itself
UNPACK = r'''python3 - <<'PY'
import re, pathlib, sys
src = pathlib.Path("hat9-motion.skill.md").read_text(encoding="utf-8")
M = "<!-- hat9" + "-file: "
for path, body in re.findall(re.escape(M) + r"(\S+) -->\n````[a-z]*\n(.*?)\n```` *\n", src, re.S):
    p = pathlib.Path("hat9-motion") / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(body + "\n", encoding="utf-8")
pathlib.Path("hat9-motion/SKILL.md").write_text(src.split("\n---\n\n# 单文件包说明")[0] + "\n", encoding="utf-8")
print("unpacked -> hat9-motion/ ; then: python3 hat9-motion/scripts/sfx.py")
PY'''


# never in a package, whatever git says: caches measured from a recording, and scripts tied to one machine
NEVER = ("*.sync.json", "*.sync-words.json", "tts_job.json", "tts_win.py")


def git(args, folder):
    """the lines git prints for `args` in `folder`; stops the packing when git is missing or fails."""
    command = ["git", "-c", "core.quotePath=false"] + args
    try:
        run = subprocess.run(command, cwd=folder, capture_output=True, text=True, encoding="utf-8", errors="replace")
    except FileNotFoundError:
        raise SystemExit("打包要用 git 判断哪些文件可以公开：先安装 git 再运行")
    if run.returncode:
        raise SystemExit("git 出错，没有打包：" + run.stderr.strip()[-400:])
    return [line for line in run.stdout.split("\n") if line]


def own_repository():
    """True when the skill folder is a git repository itself (not a copy, or a folder inside someone else's project)."""
    run = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=SKILL, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if run.returncode:
        return False
    return Path(run.stdout.strip()).resolve() == SKILL.resolve()


def known():
    """→ (tracked, new): the paths git would publish. A copy without its own repository is read with the same .gitignore
    through an empty repository in a temporary folder; there every file counts as part of the copy."""
    listing = ["ls-files", "--others", "--exclude-standard"]
    git(["--version"], SKILL)
    if own_repository():
        excluded = set(git(["ls-files", "--cached", "--ignored", "--exclude-standard"], SKILL))     # tracked once, ignored since
        tracked = set(git(["ls-files", "--cached"], SKILL)) - excluded
        return tracked, set(git(listing, SKILL))
    with tempfile.TemporaryDirectory() as folder:
        git(["init", "--quiet", folder], folder)
        here = ["--git-dir", str(Path(folder) / ".git"), "--work-tree", str(SKILL)]
        return set(git(here + listing, SKILL)), set()


def files():
    """→ (path, path inside the skill, is it new to git?) for everything that belongs in the package."""
    tracked, new = known()
    for name in sorted(tracked | new):
        rel = Path(name)
        p = SKILL / rel
        if not p.is_file():
            continue
        if any(part in SKIP for part in rel.parts) or rel.parts[0].startswith("."):
            continue
        if rel.parts[0] == "examples" and not name.startswith(NEEDED):
            if p.suffix not in {".json", ".md"}:
                continue
            if any(part in {"studio", "alpha"} for part in rel.parts[2:]):      # markers, saved versions, exported clips
                continue
        if any(fnmatch.fnmatch(rel.name, pattern) for pattern in NEVER):
            continue
        yield p, rel, name in new


def too_new(source):
    """→ the lines of a Python file that Python 3.9 cannot read. Newer syntax is found by ast. F-strings need their own
    look: before 3.12 a field { } could not contain the quote of its own string, a backslash, a comment or (in a
    one-line string) a line break, and ast's feature_version does not notice those."""
    try:
        ast.parse(source, feature_version=(3, 9))
    except SyntaxError as error:
        return [error.lineno or 0]
    if sys.version_info < (3, 12):
        return []                                   # this Python has just read the f-strings under the old rule itself
    bad = set()
    quotes = []                                     # the closing quote of every f-string we are inside, outermost first
    fields = []                                     # how many { are open in each of them
    for token in tokenize.generate_tokens(io.StringIO(source).readline):
        around = [q for q, n in zip(quotes, fields) if n > 0]       # the f-strings whose field holds this token
        if around and token.type != tokenize.FSTRING_END:
            if "\\" in token.string or token.type == tokenize.COMMENT:
                bad.add(token.start[0])
            for quote in around:
                if quote in token.string or (len(quote) == 1 and token.type == tokenize.NL):
                    bad.add(token.start[0])
        if token.type == tokenize.FSTRING_START:
            quotes.append(token.string.lstrip("rRfFbBuU"))
            fields.append(0)
        elif token.type == tokenize.FSTRING_END:
            quotes.pop()
            fields.pop()
        elif quotes and token.type == tokenize.OP and token.string == "{":
            fields[-1] += 1
        elif quotes and token.type == tokenize.OP and token.string == "}":
            fields[-1] -= 1
    return sorted(bad)


def check_archive(names):
    """the names inside the finished archive that must not be there."""
    tracked, new = known()
    allowed = tracked | new
    bad = []
    for name in sorted(set(names)):
        file = name.rsplit("/", 1)[-1]
        if name not in allowed:
            bad.append(f"{name}（.gitignore 排除的，或 git 不认识）")
        elif any(fnmatch.fnmatch(file, pattern) for pattern in NEVER):
            bad.append(f"{name}（录音缓存或本机脚本）")
    return bad


def no_encoding(text):
    """→ the lines that read or write text without naming the encoding. Python then takes the one of the system, which is
    GBK on Chinese Windows; every file here is UTF-8."""
    lines = []
    for node in ast.walk(ast.parse(text)):
        if not isinstance(node, ast.Call):
            continue
        name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
        keys = {}
        for word in node.keywords:
            keys[word.arg] = word.value
        if "encoding" in keys:
            continue
        if name == "read_text" and not node.args or name == "write_text" and len(node.args) < 2:
            lines.append(node.lineno)
        elif name == "open" and isinstance(node.func, ast.Name) and len(node.args) < 4:
            mode = keys.get("mode") or (node.args[1] if len(node.args) > 1 else None)
            if not (isinstance(mode, ast.Constant) and "b" in str(mode.value)):
                lines.append(node.lineno)
        elif name in ("run", "check_output", "Popen") and ("text" in keys or "universal_newlines" in keys):
            lines.append(node.lineno)
    return lines


def place(item):
    """where a file stands in the single file: by FIRST, then the rest, big data tables at the very end"""
    name = item[1].as_posix()
    if name.endswith((".topo.json", ".geojson", ".min.js")):
        return len(FIRST) + 1, name
    for number, start in enumerate(FIRST):
        if name.startswith(start):
            return number, name
    return len(FIRST), name


def main():
    DIST.mkdir(exist_ok=True)
    lang = {".py": "python", ".json": "json", ".md": "markdown", ".css": "css", ".js": "js", ".mjs": "js", ".cjs": "js", ".html": "html"}
    head = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    parts = [head, "\n---\n\n# 单文件包说明\n\n这是九帽动效的完整单文件版。能执行命令的助手：把本文件存为 `hat9-motion.skill.md`，运行：\n\n```bash\n" + UNPACK + "\n```\n\n"
             "不能执行命令的助手：直接阅读下面的 references、styles、scenes，按同样的结构手写一个 HyperFrames `index.html`。\n\n# 文件\n"]
    n = 0
    picked = list(files())
    old = []
    unnamed = []
    for p, rel, is_new in picked:
        if p.suffix == ".py":
            for line in no_encoding(p.read_text(encoding="utf-8")):
                unnamed.append(f"{rel.as_posix()}:{line}")
            for line in too_new(p.read_text(encoding="utf-8")):
                old.append(f"{rel.as_posix()}:{line}")
    if old:
        raise SystemExit("Python 3.9 读不了这些行（f 字符串的花括号里不要再用同一种引号或反斜杠）：\n  " + "\n  ".join(old))
    if unnamed:
        raise SystemExit("这些行读写文字没写编码（中文 Windows 会按 GBK 读，直接报错），加上 encoding=\"utf-8\"：\n  " + "\n  ".join(unnamed))
    fresh = [rel.as_posix() for p, rel, is_new in picked if is_new]
    if fresh:
        print(f"还没提交、但会进包的新文件（{len(fresh)} 个）：")
        for name in fresh:
            print("  +", name)
    for p, rel, is_new in sorted(picked, key=place):
        licence = p.name.startswith("LICENSE")
        if (p.suffix not in TEXT and not licence) or rel.as_posix() == "SKILL.md": continue
        body = p.read_text(encoding="utf-8").rstrip()
        parts.append(f"\n{MARK}{rel.as_posix()} -->\n````{lang.get(p.suffix, '')}\n{body}\n````\n")
        n += 1
    out = DIST / "hat9-motion.skill.md"
    out.write_text("".join(parts), encoding="utf-8")
    with zipfile.ZipFile(DIST / "hat9-motion.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for p, rel, is_new in picked:
            z.write(p, f"hat9-motion/{rel.as_posix()}")
    with zipfile.ZipFile(DIST / "hat9-motion.zip") as z:
        inside = [name.removeprefix("hat9-motion/") for name in z.namelist()]
    for line in out.read_text(encoding="utf-8").split("\n"):
        if line.startswith(MARK):
            inside.append(line[len(MARK):].removesuffix(" -->"))
    bad = check_archive(inside)
    if bad:
        out.unlink()
        (DIST / "hat9-motion.zip").unlink()
        raise SystemExit("包里有不该公开的文件，已删除这次的包：\n  " + "\n  ".join(bad))
    print(f"{out}  ({n} files, {out.stat().st_size // 1024} KB)  +  {DIST / 'hat9-motion.zip'}")


if __name__ == "__main__":
    main()
