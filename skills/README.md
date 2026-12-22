# Skills

每个子目录是一个独立 skill，目录名与 `SKILL.md` 的 `name` 一致，使用小写 kebab-case。
目录保持扁平（与 Suncrow 原生 skill 和通用客户端的发现方式一致）；类别在根 `README.md` 的「Skill 目录」分节维护。

```text
skills/
└─ <skill-name>/
   ├─ SKILL.md        # 必需：frontmatter（name、description）+ 指令正文
   ├─ references/     # 可选：按需加载的字段表、检查表、排错树
   ├─ scripts/        # 可选：验证过的可执行脚本
   └─ assets/         # 可选：模板等产出物
```

一个 skill 只解决一类任务。长资料放 `references/` 并在 `SKILL.md` 中用相对链接引用；不建空目录。
新增 / 删除 skill 后同步根 `README.md` 的「Skill 目录」，并运行 `python scripts/validate_skills.py`。
