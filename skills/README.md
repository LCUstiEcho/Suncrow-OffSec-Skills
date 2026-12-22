# Skills

每个子目录是一个独立 skill，目录名与 `SKILL.md` 的 `name` 保持一致，使用小写 kebab-case。

```text
skills/
└─ <skill-name>/
   ├─ SKILL.md        # 必需：YAML frontmatter（name、description）+ 操作说明
   ├─ references/     # 可选
   ├─ scripts/        # 可选
   └─ assets/         # 可选
```

新建 skill 时从 `templates/SKILL.md` 复制模板，具体规范见仓库根目录的 `README.md`。
